



# import geopandas as gpd
# import requests
# import time

# SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
# OVERPASS_URL = "https://overpass-api.de/api/interpreter"
# HEADERS = {
#     "User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)"
# }

# TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

# def get_polygon_string(geometry):
#     if geometry.geom_type == "MultiPolygon":
#         geometry = max(geometry.geoms, key=lambda g: g.area)
#     simplified = geometry.simplify(0.0005, preserve_topology=True)
#     coords = list(simplified.exterior.coords)
#     poly_str = " ".join(f"{lat} {lon}" for lon, lat in coords)
#     return poly_str

# def fetch_pois(poly_str, tag_key, tag_value, retries=3):
#     query = f"""
#     [out:json][timeout:60];
#     (
#       node["{tag_key}"="{tag_value}"](poly:"{poly_str}");
#       way["{tag_key}"="{tag_value}"](poly:"{poly_str}");
#       relation["{tag_key}"="{tag_value}"](poly:"{poly_str}");
#     );
#     out center;
#     """
#     for attempt in range(retries):
#         response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=90)

#         if response.status_code in (429, 504):
#             wait = 15 * (attempt + 1)
#             print(f"Got {response.status_code}, waiting {wait}s before retry...")
#             time.sleep(wait)
#             continue

#         if response.status_code != 200:
#             print(f"Error {response.status_code}: {response.text[:500]}")

#         response.raise_for_status()
#         return response.json()["elements"]

#     raise Exception(f"Failed after {retries} retries")

# if __name__ == "__main__":
#     gdf = gpd.read_file(SHP_PATH)
#     matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

#     for _, row in matches.iterrows():
#         suburb_name = row["SA2_NAME21"]
#         poly_str = get_polygon_string(row["geometry"])
#         print(f"\n--- {suburb_name} ---")

#         cafes = fetch_pois(poly_str, "amenity", "cafe")
#         print(f"Cafes: {len(cafes)}")
#         time.sleep(8)

#         parks = fetch_pois(poly_str, "leisure", "park")
#         print(f"Parks: {len(parks)}")
#         time.sleep(8)

#         hospitals = fetch_pois(poly_str, "amenity", "hospital")
#         print(f"Hospitals: {len(hospitals)}")
#         time.sleep(8)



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

def fetch_pois_by_bbox(bbox, tag_key, tag_value, retries=5):
    south, west, north, east = bbox
    query = f"""
    [out:json][timeout:25];
    (
      node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
    );
    out center;
    """
    for attempt in range(retries):
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=30)
        if response.status_code in (429, 504):
            wait = 20 * (attempt + 1)
            print(f"Got {response.status_code}, waiting {wait}s before retry...")
            time.sleep(wait)
            continue
        if response.status_code != 200:
            print(f"Error {response.status_code}: {response.text[:500]}")
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")

def filter_points_in_polygon(elements, polygon):
    """Keep only elements whose point falls inside the real SA2 polygon."""
    kept = []
    for el in elements:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue
        if polygon.contains(Point(lon, lat)):
            kept.append(el)
    return kept

if __name__ == "__main__":
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

    for _, row in matches.iterrows():
        suburb_name = row["SA2_NAME21"]
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)

        # Use the polygon's bounding box for the fast Overpass query
        west, south, east, north = geometry.bounds
        bbox = (south, west, north, east)

        print(f"\n--- {suburb_name} ---")

        for label, tag_key, tag_value in [
            ("Cafes", "amenity", "cafe"),
            ("Parks", "leisure", "park"),
            ("Hospitals", "amenity", "hospital"),
        ]:
            raw_elements = fetch_pois_by_bbox(bbox, tag_key, tag_value)
            filtered = filter_points_in_polygon(raw_elements, geometry)
            print(f"{label}: {len(filtered)} (raw bbox count: {len(raw_elements)})")
            time.sleep(15)