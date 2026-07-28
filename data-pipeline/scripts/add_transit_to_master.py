import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
STOPS_PATH = "raw/gtfs/buses/stops.txt"
STOP_TIMES_PATH = "raw/gtfs/buses/stop_times.txt"
TRIPS_PATH = "raw/gtfs/buses/trips.txt"
CALENDAR_PATH = "raw/gtfs/buses/calendar.txt"
MASTER_TABLE_PATH = "processed/master_suburb_table.csv"

SUBURB_TO_SA2 = {
    "Surry Hills": "Surry Hills",
    "Newtown": "Newtown (NSW)",
    "Bondi": "Bondi Beach - North Bondi",
}

def get_stop_ids_by_sa2():
    stops = pd.read_csv(STOPS_PATH)
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(SUBURB_TO_SA2.values())]

    sa2_stop_ids = {}
    for _, row in matches.iterrows():
        sa2_name = row["SA2_NAME21"]
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)
        inside = stops[stops.apply(
            lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1
        )]
        sa2_stop_ids[sa2_name] = set(inside["stop_id"].astype(str))
    return sa2_stop_ids

def get_weekday_service_ids():
    calendar = pd.read_csv(CALENDAR_PATH)
    return set(calendar[calendar["monday"] == 1]["service_id"].astype(str))

def filter_stop_times_by_stops(all_stop_ids):
    matches = []
    reader = pd.read_csv(STOP_TIMES_PATH, chunksize=500_000, dtype=str)
    for chunk in reader:
        filtered = chunk[chunk["stop_id"].isin(all_stop_ids)]
        if len(filtered) > 0:
            matches.append(filtered)
    return pd.concat(matches) if matches else pd.DataFrame()

def main():
    print("Computing transit metrics...")
    sa2_stop_ids = get_stop_ids_by_sa2()
    all_stop_ids = set().union(*sa2_stop_ids.values())

    weekday_service_ids = get_weekday_service_ids()
    relevant_stop_times = filter_stop_times_by_stops(all_stop_ids)

    trips = pd.read_csv(TRIPS_PATH, dtype=str)
    merged = relevant_stop_times.merge(trips[["trip_id", "service_id"]], on="trip_id", how="left")
    weekday_stop_times = merged[merged["service_id"].isin(weekday_service_ids)]

    transit_metrics = {}
    for label, sa2_name in SUBURB_TO_SA2.items():
        stop_ids = sa2_stop_ids[sa2_name]
        suburb_trips = weekday_stop_times[weekday_stop_times["stop_id"].isin(stop_ids)]
        transit_metrics[label] = {
            "bus_stops": len(stop_ids),
            "weekday_bus_trips": len(suburb_trips),
        }

    print("\nLoading master table...")
    master = pd.read_csv(MASTER_TABLE_PATH)

    master["bus_stops"] = master["suburb"].map(lambda s: transit_metrics[s]["bus_stops"])
    master["weekday_bus_trips"] = master["suburb"].map(lambda s: transit_metrics[s]["weekday_bus_trips"])
    master["bus_trips_per_stop"] = (master["weekday_bus_trips"] / master["bus_stops"]).round(1)

    print("\n=== UPDATED MASTER TABLE ===")
    print(master.to_string(index=False))

    master.to_csv(MASTER_TABLE_PATH, index=False)
    print(f"\nSaved updated table to {MASTER_TABLE_PATH}")

if __name__ == "__main__":
    main()