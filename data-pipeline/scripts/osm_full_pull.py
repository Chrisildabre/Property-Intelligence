import geopandas as gpd
import requests
import time
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {
    "User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)"
}

TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

# Categories that feed the composite score
SCORED_CATEGORIES = {
    "cafes": ("amenity", "cafe"),
    "restaurants": ("amenity", "restaurant"),
    "parks": ("leisure", "park"),
    "gyms": ("leisure", "fitness_centre"),
    "supermarkets": ("shop", "supermarket"),
    "pharmacies": ("amenity", "pharmacy"),
}

# Categories that are display-only (map pins, nearest-3-with-distance)
DISPLAY_CATEGORIES = {
    "schools": ("amenity", "school"),
    "hospitals": ("amenity", "hospital"),
    "fire_stations": ("amenity", "fire_station"),
    "police_stations": ("amenity", "police"),
    "libraries": ("amenity", "library"),
}

ALL_CATEGORIES = {**SCORED_CATEGORIES, **DISPLAY_CATEGORIES}


def build_batched_query(bbox, categories, timeout=60):
    """Build ONE Overpass query that fetches all categories in a single request."""
    south, west, north, east = bbox
    blocks = []
    for label, (tag_key, tag_value) in categories.items():
        blocks.append(f'node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')

    query = f"""
    [out:json][timeout:{timeout}];
    (
      {' '.join(blocks)}
    );
    out center tags;
    """
    return query


def fetch_all_categories(bbox, categories, retries=5):
    query = build_batched_query(bbox, categories)
    for attempt in range(retries):
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=90)
        if response.status_code in (429, 504):
            wait = 20 * (attempt + 1)
            print(f"  Got {response.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        if response.status_code != 200:
            print(f"  Error {response.status_code}: {response.text[:500]}")
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")


def classify_and_filter(elements, categories, polygon):
    """Sort raw elements back into their category (by tag) and keep only those inside the polygon."""
    results = {label: [] for label in categories}

    for el in elements:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue
        if not polygon.contains(Point(lon, lat)):
            continue

        tags = el.get("tags", {})
        for label, (tag_key, tag_value) in categories.items():
            if tags.get(tag_key) == tag_value:
                results[label].append({
                    "name": tags.get("name", "Unnamed"),
                    "lat": lat,
                    "lon": lon,
                })
    return results


if __name__ == "__main__":
    print("Loading SA2 boundaries...")
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

    all_results = {}

    for _, row in matches.iterrows():
        suburb_name = row["SA2_NAME21"]
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)

        west, south, east, north = geometry.bounds
        bbox = (south, west, north, east)

        print(f"\n--- {suburb_name} ---")
        print("  Fetching all categories in one request...")
        raw_elements = fetch_all_categories(bbox, ALL_CATEGORIES)
        classified = classify_and_filter(raw_elements, ALL_CATEGORIES, geometry)

        all_results[suburb_name] = classified

        print("  Scored categories:")
        for label in SCORED_CATEGORIES:
            print(f"    {label}: {len(classified[label])}")

        print("  Display categories:")
        for label in DISPLAY_CATEGORIES:
            print(f"    {label}: {len(classified[label])}")

        time.sleep(15)  # be polite between suburbs