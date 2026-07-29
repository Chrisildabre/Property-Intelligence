import requests
import time
from shapely.geometry import Point
from pipeline.config import OVERPASS_URL, HEADERS, SCORED_CATEGORIES, DISPLAY_CATEGORIES

def build_batched_query(bbox, categories, timeout=60):
    south, west, north, east = bbox
    blocks = []
    for label, (tag_key, tag_value) in categories.items():
        blocks.append(f'node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
        blocks.append(f'relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});')
    return f"[out:json][timeout:{timeout}]; ( {' '.join(blocks)} ); out center tags;"

def fetch_all_categories(bbox, categories, retries=5):
    query = build_batched_query(bbox, categories)
    for attempt in range(retries):
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=90)
        if response.status_code in (429, 504):
            wait = 20 * (attempt + 1)
            print(f"    Got {response.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")

def classify_and_filter(elements, categories, polygon, with_details=False):
    """
    Sort raw OSM elements back into categories, keeping only those
    genuinely inside the polygon. If with_details=True, returns
    name/lat/lon per element (for display data); otherwise just counts.
    """
    if with_details:
        results = {label: [] for label in categories}
    else:
        results = {label: 0 for label in categories}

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
                if with_details:
                    results[label].append({
                        "name": tags.get("name", "Unnamed"),
                        "lat": lat,
                        "lon": lon,
                    })
                else:
                    results[label] += 1
    return results

def get_osm_data(geometry):
    """
    Fetch both scored counts and display-only details for a suburb's
    geometry, in a single Overpass request (all categories batched).
    """
    west, south, east, north = geometry.bounds
    bbox = (south, west, north, east)

    all_categories = {**SCORED_CATEGORIES, **DISPLAY_CATEGORIES}
    raw_elements = fetch_all_categories(bbox, all_categories)

    scored_counts = classify_and_filter(raw_elements, SCORED_CATEGORIES, geometry, with_details=False)
    display_details = classify_and_filter(raw_elements, DISPLAY_CATEGORIES, geometry, with_details=True)

    return scored_counts, display_details