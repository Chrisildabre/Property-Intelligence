import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
STOPS_PATH = "raw/gtfs/buses/stops.txt"

TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

def main():
    print("Loading bus stops...")
    stops = pd.read_csv(STOPS_PATH)
    print(f"Total bus stops in NSW: {len(stops)}")
    print("Columns:", list(stops.columns))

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
        print(f"\n{suburb_name}: {len(inside)} bus stop(s)")
        suburb_stop_ids[suburb_name] = set(inside["stop_id"].astype(str))

    return suburb_stop_ids

if __name__ == "__main__":
    main()