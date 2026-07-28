import geopandas as gpd
import requests
import time

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)"}

SCORED_CATEGORIES = {
    "cafes": ("amenity", "cafe"),
    "restaurants": ("amenity", "restaurant"),
    "parks": ("leisure", "park"),
    "gyms": ("leisure", "fitness_centre"),
    "supermarkets": ("shop", "supermarket"),
    "pharmacies": ("amenity", "pharmacy"),
}

def build_batched_query(bbox, categories, timeout=180):
    south, west, north, east = bbox
    blocks = []
    for label, (tag_key, tag_value) in categories.items():
        blocks.append(f'node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
    return f"""
    [out:json][timeout:{timeout}];
    (
      {' '.join(blocks)}
    );
    out center tags;
    """

def fetch_all_categories(bbox, categories, retries=5):
    query = build_batched_query(bbox, categories)
    for attempt in range(retries):
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=240)
        if response.status_code in (429, 504):
            wait = 30 * (attempt + 1)
            print(f"  Got {response.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        if response.status_code != 200:
            print(f"  Error {response.status_code}: {response.text[:500]}")
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")

def classify_counts(elements, categories):
    counts = {label: 0 for label in categories}
    for el in elements:
        tags = el.get("tags", {})
        for label, (tag_key, tag_value) in categories.items():
            if tags.get(tag_key) == tag_value:
                counts[label] += 1
    return counts

def main():
    print("Loading SA2 boundaries...")
    gdf = gpd.read_file(SHP_PATH)
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]

    # Bounding box covering all of Greater Sydney (ocean to the east is fine, empty POIs)
    west, south, east, north = sydney.total_bounds
    bbox = (south, west, north, east)
    print(f"Greater Sydney bounding box: {bbox}")

    print("\nFetching OSM data for all of Greater Sydney (this may take a while)...")
    elements = fetch_all_categories(bbox, SCORED_CATEGORIES)
    print(f"Total raw elements returned: {len(elements)}")

    counts = classify_counts(elements, SCORED_CATEGORIES)
    print("\n=== Greater Sydney OSM counts ===")
    for label, count in counts.items():
        print(f"{label}: {count}")

if __name__ == "__main__":
    main()