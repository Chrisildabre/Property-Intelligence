import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
STOPS_PATH = "raw/gtfs/buses/stops.txt"
STOP_TIMES_PATH = "raw/gtfs/buses/stop_times.txt"
TRIPS_PATH = "raw/gtfs/buses/trips.txt"
CALENDAR_PATH = "raw/gtfs/buses/calendar.txt"

TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

def get_stop_ids_by_suburb():
    stops = pd.read_csv(STOPS_PATH)
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

    suburb_stop_ids = {}
    for _, row in matches.iterrows():
        suburb_name = row["SA2_NAME21"]
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)
        inside = stops[stops.apply(
            lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1
        )]
        suburb_stop_ids[suburb_name] = set(inside["stop_id"].astype(str))
    return suburb_stop_ids

def get_weekday_service_ids():
    calendar = pd.read_csv(CALENDAR_PATH)
    # Keep only services that run Monday (typical weekday)
    weekday_services = calendar[calendar["monday"] == 1]
    return set(weekday_services["service_id"].astype(str))

def filter_stop_times_by_stops(all_stop_ids):
    """Read stop_times.txt in chunks, keep only rows matching our target stop IDs."""
    matches = []
    chunk_size = 500_000
    reader = pd.read_csv(STOP_TIMES_PATH, chunksize=chunk_size, dtype=str)

    for i, chunk in enumerate(reader):
        filtered = chunk[chunk["stop_id"].isin(all_stop_ids)]
        if len(filtered) > 0:
            matches.append(filtered)
        print(f"  Processed chunk {i+1}, matches so far: {sum(len(m) for m in matches)}")

    return pd.concat(matches) if matches else pd.DataFrame()

def main():
    print("Finding stops per suburb...")
    suburb_stop_ids = get_stop_ids_by_suburb()
    all_stop_ids = set().union(*suburb_stop_ids.values())
    print(f"Total unique target stop IDs across all suburbs: {len(all_stop_ids)}")

    print("\nLoading weekday service IDs...")
    weekday_service_ids = get_weekday_service_ids()

    print("\nFiltering stop_times.txt (this will take a bit)...")
    relevant_stop_times = filter_stop_times_by_stops(all_stop_ids)
    print(f"Total relevant stop_time rows: {len(relevant_stop_times)}")

    print("\nLoading trips.txt...")
    trips = pd.read_csv(TRIPS_PATH, dtype=str)

    # Join stop_times -> trips to get service_id, then filter to weekday services
    merged = relevant_stop_times.merge(trips[["trip_id", "service_id"]], on="trip_id", how="left")
    weekday_stop_times = merged[merged["service_id"].isin(weekday_service_ids)]

    print(f"Weekday-only stop_time rows: {len(weekday_stop_times)}")

    print("\n=== Weekday trips per suburb ===")
    for suburb, stop_ids in suburb_stop_ids.items():
        suburb_trips = weekday_stop_times[weekday_stop_times["stop_id"].isin(stop_ids)]
        num_stops = len(stop_ids)
        num_trips = len(suburb_trips)
        avg_trips_per_stop = num_trips / num_stops if num_stops else 0
        print(f"{suburb}: {num_stops} stops, {num_trips} total weekday trips, {avg_trips_per_stop:.1f} trips/stop")

if __name__ == "__main__":
    main()