import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import os

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
MASTER_TABLE_PATH = "processed/master_suburb_table.csv"

SUBURB_TO_SA2 = {
    "Surry Hills": "Surry Hills",
    "Newtown": "Newtown (NSW)",
    "Bondi": "Bondi Beach - North Bondi",
}

MODE_FOLDERS = {
    "trains": "raw/gtfs/sydneytrains",
    "buses": "raw/gtfs/buses",
    "lightrail": "raw/gtfs/lightrail",
    "metro": "raw/gtfs/metro",
    "ferries": "raw/gtfs/ferries",
    "ferries_mff": "raw/gtfs/ferries_mff",
}


def get_stop_ids_for_mode(folder, sa2_geometries):
    """Return {sa2_name: set(stop_ids)} for a given GTFS mode folder."""
    stops_path = os.path.join(folder, "stops.txt")
    stops = pd.read_csv(stops_path)

    if "location_type" in stops.columns:
        stops["location_type"] = pd.to_numeric(stops["location_type"], errors="coerce").fillna(0).astype(int)
        stops = stops[stops["location_type"].isin([0, 1])]

    result = {}
    for sa2_name, geometry in sa2_geometries.items():
        inside = stops[stops.apply(
            lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1
        )]
        result[sa2_name] = set(inside["stop_id"].astype(str))
    return result


def get_weekday_trip_count(folder, stop_ids_by_sa2):
    """Return {sa2_name: weekday_trip_count} for a given GTFS mode folder."""
    stop_times_path = os.path.join(folder, "stop_times.txt")
    trips_path = os.path.join(folder, "trips.txt")
    calendar_path = os.path.join(folder, "calendar.txt")

    all_stop_ids = set().union(*stop_ids_by_sa2.values())
    if not all_stop_ids:
        return {sa2: 0 for sa2 in stop_ids_by_sa2}

    calendar = pd.read_csv(calendar_path)
    weekday_service_ids = set(calendar[calendar["monday"] == 1]["service_id"].astype(str))

    matches = []
    reader = pd.read_csv(stop_times_path, chunksize=500_000, dtype=str)
    for chunk in reader:
        filtered = chunk[chunk["stop_id"].isin(all_stop_ids)]
        if len(filtered) > 0:
            matches.append(filtered)
    relevant = pd.concat(matches) if matches else pd.DataFrame(columns=["trip_id", "stop_id"])

    trips = pd.read_csv(trips_path, dtype=str)
    merged = relevant.merge(trips[["trip_id", "service_id"]], on="trip_id", how="left")
    weekday_stop_times = merged[merged["service_id"].isin(weekday_service_ids)]

    result = {}
    for sa2_name, stop_ids in stop_ids_by_sa2.items():
        suburb_trips = weekday_stop_times[weekday_stop_times["stop_id"].isin(stop_ids)]
        result[sa2_name] = len(suburb_trips)
    return result


def main():
    print("Loading SA2 boundaries...")
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(SUBURB_TO_SA2.values())]

    sa2_geometries = {}
    for _, row in matches.iterrows():
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)
        sa2_geometries[row["SA2_NAME21"]] = geometry

    stop_counts = {sa2: {} for sa2 in sa2_geometries}
    trip_counts = {sa2: {} for sa2 in sa2_geometries}

    for mode_name, folder in MODE_FOLDERS.items():
        print(f"\nProcessing {mode_name}...")
        stop_ids_by_sa2 = get_stop_ids_for_mode(folder, sa2_geometries)
        for sa2, ids in stop_ids_by_sa2.items():
            stop_counts[sa2][mode_name] = len(ids)

        trips_by_sa2 = get_weekday_trip_count(folder, stop_ids_by_sa2)
        for sa2, count in trips_by_sa2.items():
            trip_counts[sa2][mode_name] = count

    print("\nLoading master table...")
    master = pd.read_csv(MASTER_TABLE_PATH)

    for mode_name in MODE_FOLDERS:
        master[f"{mode_name}_stops"] = master["suburb"].map(
            lambda s: stop_counts[SUBURB_TO_SA2[s]][mode_name]
        )
        master[f"{mode_name}_weekday_trips"] = master["suburb"].map(
            lambda s: trip_counts[SUBURB_TO_SA2[s]][mode_name]
        )

    stop_cols = [f"{m}_stops" for m in MODE_FOLDERS]
    trip_cols = [f"{m}_weekday_trips" for m in MODE_FOLDERS]
    master["total_transit_stops"] = master[stop_cols].sum(axis=1)
    master["total_weekday_transit_trips"] = master[trip_cols].sum(axis=1)

    # Drop the old bus-only columns from the earlier fold, now superseded
    master = master.drop(columns=["bus_stops", "weekday_bus_trips", "bus_trips_per_stop"], errors="ignore")

    print("\n=== FINAL MASTER TABLE ===")
    print(master.to_string(index=False))

    master.to_csv(MASTER_TABLE_PATH, index=False)
    print(f"\nSaved to {MASTER_TABLE_PATH}")


if __name__ == "__main__":
    main()