import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
STOPS_PATH = "raw/gtfs/sydneytrains/stops.txt"

TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

def load_stops():
    df = pd.read_csv(STOPS_PATH)
    # Keep only actual stations, not individual platforms
    stations = df[df["location_type"] == 1]
    return stations

def main():
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

    stations = load_stops()
    print(f"Total train stations in NSW: {len(stations)}")

    for _, row in matches.iterrows():
        suburb_name = row["SA2_NAME21"]
        geometry = row["geometry"]
        if geometry.geom_type == "MultiPolygon":
            geometry = max(geometry.geoms, key=lambda g: g.area)

        inside = stations[stations.apply(
            lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1
        )]
        print(f"\n{suburb_name}: {len(inside)} train station(s)")
        if len(inside) > 0:
            print(inside[["stop_name", "stop_lat", "stop_lon"]])

if __name__ == "__main__":
    main()