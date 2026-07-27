import pandas as pd
import geopandas as gpd
import requests
import time
from shapely.geometry import Point

# ---- Config ----
SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"
BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "CitySoulScore/0.1 (learning project; contact: your_email@example.com)"}

# Maps our project's suburb label -> (SA2 name, BOCSAR suburb name)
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

# ---- OSM helpers ----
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
            print(f"  Got {response.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()["elements"]
    raise Exception(f"Failed after {retries} retries")

def filter_points_in_polygon(elements, polygon):
    kept = []
    for el in elements:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue
        if polygon.contains(Point(lon, lat)):
            kept.append(el)
    return kept

def get_osm_counts(geometry):
    if geometry.geom_type == "MultiPolygon":
        geometry = max(geometry.geoms, key=lambda g: g.area)
    west, south, east, north = geometry.bounds
    bbox = (south, west, north, east)

    counts = {}
    for label, tag_key, tag_value in [
        ("cafes", "amenity", "cafe"),
        ("parks", "leisure", "park"),
        ("hospitals", "amenity", "hospital"),
    ]:
        raw = fetch_pois_by_bbox(bbox, tag_key, tag_value)
        filtered = filter_points_in_polygon(raw, geometry)
        counts[label] = len(filtered)
        time.sleep(15)
    return counts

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

    rows = []
    for label, mapping in SUBURBS.items():
        print(f"\nProcessing {label}...")

        # SA2 geometry + population
        sa2_row = sa2_gdf[sa2_gdf["SA2_NAME21"] == mapping["sa2"]].iloc[0]
        pop_row = pop_df[pop_df["SA2 name"] == mapping["sa2"]].iloc[0]

        # OSM counts (live query)
        print("  Fetching OSM data...")
        osm_counts = get_osm_counts(sa2_row["geometry"])

        # BOCSAR crime (12-month total)
        crime_rows = crime_df[crime_df["Suburb"] == mapping["bocsar"]].copy()
        crime_rows["total_recent_12mo"] = crime_rows[recent_months].sum(axis=1)
        total_crime = crime_rows["total_recent_12mo"].sum()

        population = pop_row["ERP 2025"]
        crime_rate_per_1000 = (total_crime / population) * 1000 if population else None

        rows.append({
            "suburb": label,
            "sa2_name": mapping["sa2"],
            "population_2025": population,
            "area_km2": pop_row["Area km2"],
            "density_2025": pop_row["Population density 2025"],
            "cafes": osm_counts["cafes"],
            "parks": osm_counts["parks"],
            "hospitals": osm_counts["hospitals"],
            "crime_incidents_12mo": total_crime,
            "crime_rate_per_1000": round(crime_rate_per_1000, 1),
        })

    result = pd.DataFrame(rows)
    print("\n=== MASTER TABLE ===")
    print(result.to_string(index=False))

    result.to_csv("processed/master_suburb_table.csv", index=False)
    print("\nSaved to processed/master_suburb_table.csv")

if __name__ == "__main__":
    main()