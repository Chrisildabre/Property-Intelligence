import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

MODE_PATHS = {
    "trains": "raw/gtfs/sydneytrains/stops.txt",
    "buses": "raw/gtfs/buses/stops.txt",
    "lightrail": "raw/gtfs/lightrail/stops.txt",
    "metro": "raw/gtfs/metro/stops.txt",
    "ferries": "raw/gtfs/ferries/stops.txt",
    "ferries_mff": "raw/gtfs/ferries_mff/stops.txt",
}

def main():
    gdf = gpd.read_file(SHP_PATH)
    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]

    results = {name: {} for name in TARGET_SA2_NAMES}

    # for mode_name, path in MODE_PATHS.items():
    #     stops = pd.read_csv(path)
    #     # Only keep actual stops/stations, not child platforms, if that column exists
    #     if "location_type" in stops.columns:
    #         stops = stops[stops["location_type"].fillna(0).astype(str).isin(["0", "1"])]
    for mode_name, path in MODE_PATHS.items():
        stops = pd.read_csv(path)
        # Only keep actual stops/stations, not child platforms, if that column exists
        if "location_type" in stops.columns:
            stops["location_type"] = pd.to_numeric(stops["location_type"], errors="coerce").fillna(0).astype(int)
            stops = stops[stops["location_type"].isin([0, 1])]

        for _, row in matches.iterrows():
            sa2_name = row["SA2_NAME21"]
            geometry = row["geometry"]
            if geometry.geom_type == "MultiPolygon":
                geometry = max(geometry.geoms, key=lambda g: g.area)

            inside = stops[stops.apply(
                lambda r: geometry.contains(Point(r["stop_lon"], r["stop_lat"])), axis=1
            )]
            results[sa2_name][mode_name] = len(inside)

    print("\n=== Stop counts by mode and suburb ===")
    df = pd.DataFrame(results).T
    print(df)

if __name__ == "__main__":
    main()
