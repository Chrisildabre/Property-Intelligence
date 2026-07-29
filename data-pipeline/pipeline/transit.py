import os
import pandas as pd
from shapely.geometry import Point
from pipeline.config import MODE_FOLDERS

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
    """Return total stop count and total weekday trips across ALL 6 modes for one suburb."""
    total_stops = 0
    total_trips = 0
    for mode_name, folder in MODE_FOLDERS.items():
        stop_ids = get_stop_ids_for_mode(folder, geometry)
        total_trips += get_weekday_trip_count(folder, stop_ids)
        total_stops += len(stop_ids)
    return total_stops, total_trips