import pandas as pd
import geopandas as gpd
import os

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"

MODE_FOLDERS = {
    "trains": "raw/gtfs/sydneytrains",
    "buses": "raw/gtfs/buses",
    "lightrail": "raw/gtfs/lightrail",
    "metro": "raw/gtfs/metro",
    "ferries": "raw/gtfs/ferries",
    "ferries_mff": "raw/gtfs/ferries_mff",
}

POP_COLUMN_NAMES = [
    "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
    "SA3 code", "SA3 name", "SA2 code", "SA2 name",
    "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
    "Natural increase", "Net internal migration", "Net overseas migration",
    "Area km2", "Population density 2025"
]

def get_stop_ids_in_bbox(folder, bbox):
    south, west, north, east = bbox
    stops_path = os.path.join(folder, "stops.txt")
    stops = pd.read_csv(stops_path)

    if "location_type" in stops.columns:
        stops["location_type"] = pd.to_numeric(stops["location_type"], errors="coerce").fillna(0).astype(int)
        stops = stops[stops["location_type"].isin([0, 1])]

    inside = stops[
        (stops["stop_lat"] >= south) & (stops["stop_lat"] <= north) &
        (stops["stop_lon"] >= west) & (stops["stop_lon"] <= east)
    ]
    return set(inside["stop_id"].astype(str))

def get_weekday_trip_count(folder, stop_ids):
    if not stop_ids:
        return 0
    stop_times_path = os.path.join(folder, "stop_times.txt")
    trips_path = os.path.join(folder, "trips.txt")
    calendar_path = os.path.join(folder, "calendar.txt")

    calendar = pd.read_csv(calendar_path)
    weekday_service_ids = set(calendar[calendar["monday"] == 1]["service_id"].astype(str))

    matches = []
    reader = pd.read_csv(stop_times_path, chunksize=500_000, dtype=str)
    for chunk in reader:
        filtered = chunk[chunk["stop_id"].isin(stop_ids)]
        if len(filtered) > 0:
            matches.append(filtered)
    relevant = pd.concat(matches) if matches else pd.DataFrame(columns=["trip_id", "stop_id"])

    trips = pd.read_csv(trips_path, dtype=str)
    merged = relevant.merge(trips[["trip_id", "service_id"]], on="trip_id", how="left")
    weekday_stop_times = merged[merged["service_id"].isin(weekday_service_ids)]
    return len(weekday_stop_times)

def main():
    print("Loading SA2 boundaries...")
    gdf = gpd.read_file(SHP_PATH)
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    west, south, east, north = sydney.total_bounds
    bbox = (south, west, north, east)
    print(f"Greater Sydney bounding box: {bbox}")

    print("\nLoading Sydney population...")
    pop_df = pd.read_excel(POP_XLSX_PATH, sheet_name="Table 1", skiprows=6, header=None, names=POP_COLUMN_NAMES)
    pop_df = pop_df.dropna(subset=["SA2 name"])
    total_population = pop_df[pop_df["GCCSA name"] == "Greater Sydney"]["ERP 2025"].sum()
    print(f"Total Greater Sydney population: {total_population:,.0f}")

    total_stops = 0
    total_trips = 0

    for mode_name, folder in MODE_FOLDERS.items():
        print(f"\nProcessing {mode_name}...")
        stop_ids = get_stop_ids_in_bbox(folder, bbox)
        print(f"  Stops in bbox: {len(stop_ids)}")

        trip_count = get_weekday_trip_count(folder, stop_ids)
        print(f"  Weekday trips: {trip_count}")

        total_stops += len(stop_ids)
        total_trips += trip_count

    print(f"\n=== TOTALS ===")
    print(f"Total stops (all modes): {total_stops}")
    print(f"Total weekday trips (all modes): {total_trips}")

    trips_per_1000 = (total_trips / total_population) * 1000
    print(f"\nSydney reference transit trips per 1000 residents: {trips_per_1000:.2f}")

if __name__ == "__main__":
    main()