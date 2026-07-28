import pandas as pd
import geopandas as gpd
import requests
import time
import re
import os
from shapely.geometry import Point

# ---- Config ----
SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"
BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "CitySoulScore/0.1 (learning project; contact: your_email@example.com)"}

TARGET_SA2_NAMES = [
    "Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi",
    "Parramatta - South", "Chatswood - East", "Manly - Fairlight",
    "Marrickville - South", "Glebe - Forest Lodge", "Redfern",
    "Paddington - Moore Park", "Mosman - South", "Bankstown - South",
    "Liverpool - West", "Penrith", "Cronulla - Kurnell - Bundeena",
]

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

MODE_FOLDERS = {
    "trains": "raw/gtfs/sydneytrains",
    "buses": "raw/gtfs/buses",
    "lightrail": "raw/gtfs/lightrail",
    "metro": "raw/gtfs/metro",
    "ferries": "raw/gtfs/ferries",
    "ferries_mff": "raw/gtfs/ferries_mff",
}


# ---- Crime matching (reused robust logic) ----
def build_sa2_to_bocsar_matches(sa2_names, bocsar_suburb_names):
    bocsar_lower_map = {name.lower(): name for name in bocsar_suburb_names}
    matches = {}
    for sa2_name in sa2_names:
        clean_name = re.sub(r"\s*\(NSW\)\s*", "", sa2_name).strip()
        if clean_name.lower() in bocsar_lower_map:
            matches[sa2_name] = [bocsar_lower_map[clean_name.lower()]]
            continue
        parts = [p.strip() for p in clean_name.split(" - ")]
        found = [bocsar_lower_map[p.lower()] for p in parts if p.lower() in bocsar_lower_map]
        if found:
            matches[sa2_name] = found
    return matches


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


def classify_and_count(elements, categories, polygon):
    counts = {label: 0 for label in categories}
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
                counts[label] += 1
    return counts


def get_osm_counts(geometry):
    if geometry.geom_type == "MultiPolygon":
        geometry = max(geometry.geoms, key=lambda g: g.area)
    west, south, east, north = geometry.bounds
    bbox = (south, west, north, east)
    raw_elements = fetch_all_categories(bbox, SCORED_CATEGORIES)
    return classify_and_count(raw_elements, SCORED_CATEGORIES, geometry)


# ---- Transit helpers ----
def get_stop_ids_for_mode(folder, geometry):
    stops = pd.read_csv(os.path.join(folder, "stops.txt"))
    if "location_type" in stops.columns:
        stops["location_type"] = pd.to_numeric(stops["location_type"], errors="coerce").fillna(0).astype(int)
        stops = stops[stops["location_type"].isin([0, 1])]
    inside = stops[stops.apply(lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1)]
    return set(inside["stop_id"].astype(str))


def get_weekday_trip_count(folder, stop_ids):
    if not stop_ids:
        return 0
    calendar = pd.read_csv(os.path.join(folder, "calendar.txt"))
    weekday_service_ids = set(calendar[calendar["monday"] == 1]["service_id"].astype(str))

    matches = []
    reader = pd.read_csv(os.path.join(folder, "stop_times.txt"), chunksize=500_000, dtype=str)
    for chunk in reader:
        filtered = chunk[chunk["stop_id"].isin(stop_ids)]
        if len(filtered) > 0:
            matches.append(filtered)
    relevant = pd.concat(matches) if matches else pd.DataFrame(columns=["trip_id", "stop_id"])

    trips = pd.read_csv(os.path.join(folder, "trips.txt"), dtype=str)
    merged = relevant.merge(trips[["trip_id", "service_id"]], on="trip_id", how="left")
    weekday_stop_times = merged[merged["service_id"].isin(weekday_service_ids)]
    return len(weekday_stop_times)


def get_transit_data(geometry):
    total_stops = 0
    total_trips = 0
    for mode_name, folder in MODE_FOLDERS.items():
        stop_ids = get_stop_ids_for_mode(folder, geometry)
        trip_count = get_weekday_trip_count(folder, stop_ids)
        total_stops += len(stop_ids)
        total_trips += trip_count
    return total_stops, total_trips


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
    crime_df["total_12mo"] = crime_df[recent_months].sum(axis=1)
    crime_by_suburb = crime_df.groupby("Suburb")["total_12mo"].sum()

    bocsar_suburb_names = list(crime_df["Suburb"].unique())
    sa2_bocsar_matches = build_sa2_to_bocsar_matches(TARGET_SA2_NAMES, bocsar_suburb_names)

    rows = []

    for i, sa2_name in enumerate(TARGET_SA2_NAMES, start=1):
        print(f"\n[{i}/{len(TARGET_SA2_NAMES)}] Processing {sa2_name}...")

        sa2_row = sa2_gdf[sa2_gdf["SA2_NAME21"] == sa2_name].iloc[0]
        pop_row = pop_df[pop_df["SA2 name"] == sa2_name].iloc[0]
        geometry = sa2_row["geometry"]

        print("  Fetching OSM data...")
        osm_counts = get_osm_counts(geometry)
        time.sleep(10)

        matched_suburbs = sa2_bocsar_matches.get(sa2_name, [])
        total_crime = crime_by_suburb[crime_by_suburb.index.isin(matched_suburbs)].sum()

        print("  Fetching transit data...")
        total_stops, total_trips = get_transit_data(geometry)

        population = pop_row["ERP 2025"]
        crime_rate_per_1000 = (total_crime / population) * 1000 if population else None

        row = {
            "sa2_name": sa2_name,
            "matched_bocsar_suburbs": ", ".join(matched_suburbs),
            "population_2025": population,
            "area_km2": pop_row["Area km2"],
            "density_2025": pop_row["Population density 2025"],
            "crime_incidents_12mo": total_crime,
            "crime_rate_per_1000": round(crime_rate_per_1000, 1) if crime_rate_per_1000 else None,
            "total_transit_stops": total_stops,
            "total_weekday_transit_trips": total_trips,
        }
        row.update(osm_counts)
        rows.append(row)

        print(f"  Done: {row}")

    result = pd.DataFrame(rows)
    result.to_csv("processed/master_suburb_table_v2.csv", index=False)
    print(f"\nSaved {len(result)} suburbs to processed/master_suburb_table_v2.csv")


if __name__ == "__main__":
    main()