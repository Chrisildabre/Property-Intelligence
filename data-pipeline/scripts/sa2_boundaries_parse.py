import geopandas as gpd

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"

TARGET_SA2_NAMES = ["Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi"]

def load_boundaries():
    gdf = gpd.read_file(SHP_PATH)

    print("Columns:", list(gdf.columns))
    print("Total SA2s in file:", len(gdf))

    matches = gdf[gdf["SA2_NAME21"].isin(TARGET_SA2_NAMES)]
    print("\nMatched SA2s:")
    print(matches[["SA2_NAME21", "SA2_CODE21", "geometry"]])

if __name__ == "__main__":
    load_boundaries()