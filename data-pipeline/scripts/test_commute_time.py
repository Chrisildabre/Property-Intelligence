import pandas as pd

STOPS_PATH = "raw/gtfs/sydneytrains/stops.txt"
STOP_TIMES_PATH = "raw/gtfs/sydneytrains/stop_times.txt"

CENTRAL_PARENT_STOP_ID = "200060"

def get_platform_ids(stops_df, parent_stop_id):
    return set(stops_df[stops_df["parent_station"] == float(parent_stop_id)]["stop_id"].astype(str))

def main():
    stops = pd.read_csv(STOPS_PATH, dtype={"stop_id": str})
    stops["parent_station"] = pd.to_numeric(stops["parent_station"], errors="coerce")

    newtown_station = stops[stops["stop_name"].str.contains("Newtown Station", case=False, na=False)]
    print("Newtown station row(s):")
    print(newtown_station[["stop_id", "stop_name", "location_type", "parent_station"]])

    newtown_parent_id = newtown_station[newtown_station["location_type"] == 1]["stop_id"].iloc[0]
    newtown_platforms = get_platform_ids(stops, newtown_parent_id)
    central_platforms = get_platform_ids(stops, CENTRAL_PARENT_STOP_ID)

    print(f"\nNewtown platforms: {newtown_platforms}")
    print(f"Central platforms (sample): {list(central_platforms)[:5]}")

    print("\nLoading stop_times.txt...")
    stop_times = pd.read_csv(STOP_TIMES_PATH, dtype=str)
    print(f"Total stop_times rows: {len(stop_times)}")

    relevant_stops = newtown_platforms | central_platforms
    relevant = stop_times[stop_times["stop_id"].isin(relevant_stops)].copy()
    print(f"Relevant rows (Newtown or Central platforms): {len(relevant)}")

    relevant["stop_sequence"] = relevant["stop_sequence"].astype(int)

    durations = []
    for trip_id, group in relevant.groupby("trip_id"):
        origin_rows = group[group["stop_id"].isin(newtown_platforms)]
        dest_rows = group[group["stop_id"].isin(central_platforms)]
        if len(origin_rows) == 0 or len(dest_rows) == 0:
            continue
        origin_row = origin_rows.iloc[0]
        dest_row = dest_rows.iloc[0]
        if origin_row["stop_sequence"] >= dest_row["stop_sequence"]:
            continue  # only count trips going TOWARD Central, not away from it

        try:
            dep = pd.to_timedelta(origin_row["departure_time"])
            arr = pd.to_timedelta(dest_row["arrival_time"])
            duration_minutes = (arr - dep).total_seconds() / 60
            if 0 < duration_minutes < 120:  # sanity filter
                durations.append(duration_minutes)
        except Exception:
            continue

    print(f"\nValid direct trips found: {len(durations)}")
    if durations:
        print(f"Median travel time Newtown -> Central: {pd.Series(durations).median():.1f} minutes")

if __name__ == "__main__":
    main()