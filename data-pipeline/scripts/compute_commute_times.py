import pandas as pd
import numpy as np
import sqlite3
from scipy.spatial import cKDTree
from math import radians, sin, cos, sqrt, atan2

DB_PATH = "processed/city_soul_score.db"
STOPS_PATH = "raw/gtfs/sydneytrains/stops.txt"
STOP_TIMES_PATH = "raw/gtfs/sydneytrains/stop_times.txt"
CENTRAL_PARENT_STOP_ID = "200060"
WALKING_SPEED_KMH = 4.5

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))

def get_platform_ids(stops_df, parent_stop_id):
    return set(stops_df[stops_df["parent_station"] == float(parent_stop_id)]["stop_id"].astype(str))

def compute_direct_travel_time(stop_times_df, origin_platforms, dest_platforms):
    relevant = stop_times_df[stop_times_df["stop_id"].isin(origin_platforms | dest_platforms)]
    durations = []
    for trip_id, group in relevant.groupby("trip_id"):
        origin_rows = group[group["stop_id"].isin(origin_platforms)]
        dest_rows = group[group["stop_id"].isin(dest_platforms)]
        if len(origin_rows) == 0 or len(dest_rows) == 0:
            continue
        origin_row, dest_row = origin_rows.iloc[0], dest_rows.iloc[0]
        if origin_row["stop_sequence"] >= dest_row["stop_sequence"]:
            continue
        try:
            dep = pd.to_timedelta(origin_row["departure_time"])
            arr = pd.to_timedelta(dest_row["arrival_time"])
            mins = (arr - dep).total_seconds() / 60
            if 0 < mins < 120:
                durations.append(mins)
        except Exception:
            continue
    return pd.Series(durations).median() if durations else None

def main():
    conn = sqlite3.connect(DB_PATH)
    suburbs = pd.read_sql("SELECT suburb, centroid_lat, centroid_lon FROM suburbs", conn)

    stops = pd.read_csv(STOPS_PATH, dtype={"stop_id": str})
    stops["parent_station"] = pd.to_numeric(stops["parent_station"], errors="coerce")
    stations = stops[stops["location_type"] == 1].reset_index(drop=True)

    # Build a fast spatial index of all station coordinates for nearest-neighbor lookup
    station_coords = stations[["stop_lat", "stop_lon"]].to_numpy()
    tree = cKDTree(station_coords)

    suburb_coords = suburbs[["centroid_lat", "centroid_lon"]].to_numpy()
    _, nearest_indices = tree.query(suburb_coords, k=1)  # one fast batch lookup for ALL suburbs at once

    suburbs["nearest_station_idx"] = nearest_indices

    print("Loading stop_times.txt (this may take a moment)...")
    stop_times = pd.read_csv(STOP_TIMES_PATH, dtype=str)
    stop_times["stop_sequence"] = stop_times["stop_sequence"].astype(int)

    central_platforms = get_platform_ids(stops, CENTRAL_PARENT_STOP_ID)
    station_time_cache = {}
    results = []

    for i, row in suburbs.iterrows():
        nearest = stations.iloc[row["nearest_station_idx"]]
        nearest_stop_id = str(nearest["stop_id"])
        walk_km = haversine_km(row["centroid_lat"], row["centroid_lon"], nearest["stop_lat"], nearest["stop_lon"])
        walk_minutes = (walk_km / WALKING_SPEED_KMH) * 60

        if nearest_stop_id not in station_time_cache:
            origin_platforms = get_platform_ids(stops, nearest_stop_id)
            train_minutes = compute_direct_travel_time(stop_times, origin_platforms, central_platforms)
            station_time_cache[nearest_stop_id] = train_minutes
        else:
            train_minutes = station_time_cache[nearest_stop_id]

        total_minutes = (walk_minutes + train_minutes) if train_minutes is not None else None

        results.append({
            "suburb": row["suburb"],
            "nearest_station": nearest["stop_name"],
            "distance_to_station_km": round(walk_km, 2),
            "walk_minutes": round(walk_minutes, 1),
            "train_minutes_to_central": round(train_minutes, 1) if train_minutes is not None else None,
            "total_commute_minutes": round(total_minutes, 1) if total_minutes is not None else None,
        })

        if (i + 1) % 50 == 0:
            print(f"  Processed {i + 1}/{len(suburbs)} suburbs...")

    result_df = pd.DataFrame(results)
    result_df.to_sql("commute_times", conn, if_exists="replace", index=False)
    conn.close()

    print(f"\nSaved {len(result_df)} rows to 'commute_times' table")
    print("\nMissing/no valid train connection found:", result_df["total_commute_minutes"].isna().sum())
    print("\nSample results:")
    print(result_df.sort_values("total_commute_minutes").head(10))

if __name__ == "__main__":
    main()