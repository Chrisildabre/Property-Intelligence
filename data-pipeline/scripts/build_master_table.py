import pandas as pd
import geopandas as gpd
import requests
import time
import json
from shapely.geometry import Point

# ---- Config ----
SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"
BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "CitySoulScore/0.1 (learning project; contact: your_email@example.com)"}

SUBURBS = {
    "Surry Hills": {"sa2": "Surry Hills", "bocsar": "Surry Hills"},
    "Newtown": {"sa2": "Newtown (NSW)", "bocsar": "Newtown"},
    "Bondi": {"sa2": "Bondi Beach - North Bondi", "bocsar": "Bondi"},
}

POP_COLUMN_NAMES = [
    "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
    "SA3 code", "SA3 name", "SA2 code", "SA2 name",
    "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
    "Natural increase", "Net internal migration", "Net overseas migration",
    "Area km2", "Population density 2025"
]

SCORED_CATEGORIES = {
    "cafes": ("amenity", "cafe"),
    "restaurants": ("amenity", "restaurant"),
    "parks": ("leisure", "park"),
    "gyms": ("leisure", "fitness_centre"),
    "supermarkets": ("shop", "supermarket"),
    "pharmacies": ("amenity", "pharmacy"),
}

DISPLAY_CATEGORIES = {
    "schools": ("amenity", "school"),
    "hospitals": ("amenity", "hospital"),
    "fire_stations": ("amenity", "fire_station"),
    "police_stations": ("amenity", "police"),
    "libraries": ("amenity", "library"),
}

ALL_CATEGORIES = {**SCORED_CATEGORIES, **DISPLAY_CATEGORIES}


# ---- OSM helpers ----
def build_batched_query(bbox, categories, timeout=60):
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
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=90)
        if response.status_code in (429, 504):
            wait = 20 * (attempt + 1)
            print(f"    Got {response.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")


def classify_and_filter(elements, categories, polygon):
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


def get_osm_data(geometry):
    if geometry.geom_type == "MultiPolygon":
        geometry = max(geometry.geoms, key=lambda g: g.area)
    west, south, east, north = geometry.bounds
    bbox = (south, west, north, east)

    raw_elements = fetch_all_categories(bbox, ALL_CATEGORIES)
    return classify_and_filter(raw_elements, ALL_CATEGORIES, geometry)


# ---- Main ----
def main():
    print("Loading SA2 boundaries...")
    sa2_gdf = gpd.read_file(SHP_PATH)

    print("Loading ABS population data...")
    pop_df = pd.read_excel(POP_XLSX_PATH, sheet_name="Table 1", skiprows=6, header=None, names=POP_COLUMN_NAMES)
    pop_df = pop_df.dropna(subset=["SA2 name"])

    print("Loading BOCSAR crime data...")
    crime_df = pd.read_csv(BOCSAR_CSV_PATH)
    recent_months = [c for c in crime_df.columns if c not in ["Suburb", "Offence category", "Subcategory"]][-12:]

    scored_rows = []
    display_data = {}

    for label, mapping in SUBURBS.items():
        print(f"\nProcessing {label}...")

        sa2_row = sa2_gdf[sa2_gdf["SA2_NAME21"] == mapping["sa2"]].iloc[0]
        pop_row = pop_df[pop_df["SA2 name"] == mapping["sa2"]].iloc[0]

        print("  Fetching OSM data (batched)...")
        osm_data = get_osm_data(sa2_row["geometry"])

        crime_rows = crime_df[crime_df["Suburb"] == mapping["bocsar"]].copy()
        crime_rows["total_recent_12mo"] = crime_rows[recent_months].sum(axis=1)
        total_crime = crime_rows["total_recent_12mo"].sum()

        population = pop_row["ERP 2025"]
        crime_rate_per_1000 = (total_crime / population) * 1000 if population else None

        row = {
            "suburb": label,
            "sa2_name": mapping["sa2"],
            "population_2025": population,
            "area_km2": pop_row["Area km2"],
            "density_2025": pop_row["Population density 2025"],
            "crime_incidents_12mo": total_crime,
            "crime_rate_per_1000": round(crime_rate_per_1000, 1),
        }
        for category in SCORED_CATEGORIES:
            row[category] = len(osm_data[category])

        scored_rows.append(row)

        display_data[label] = {
            category: osm_data[category] for category in DISPLAY_CATEGORIES
        }

        time.sleep(15)

    result = pd.DataFrame(scored_rows)
    print("\n=== SCORED MASTER TABLE ===")
    print(result.to_string(index=False))

    result.to_csv("processed/master_suburb_table.csv", index=False)
    print("\nSaved scored table to processed/master_suburb_table.csv")

    with open("processed/display_data.json", "w") as f:
        json.dump(display_data, f, indent=2)
    print("Saved display data to processed/display_data.json")


if __name__ == "__main__":
    main()