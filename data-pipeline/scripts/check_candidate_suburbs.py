import geopandas as gpd

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"

CANDIDATES = [
    "Surry Hills", "Newtown (NSW)", "Bondi Beach - North Bondi",
    "Parramatta", "Chatswood", "Manly", "Marrickville", "Glebe - Forest Lodge",
    "Redfern - Chippendale", "Paddington - Moore Park", "Mosman",
    "Bankstown", "Liverpool", "Penrith", "Cronulla",
]

def main():
    gdf = gpd.read_file(SHP_PATH)
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    all_names = set(sydney["SA2_NAME21"])

    for candidate in CANDIDATES:
        if candidate in all_names:
            print(f"OK   - {candidate}")
        else:
            # look for close matches
            close = [n for n in all_names if candidate.split(" ")[0].lower() in n.lower()]
            print(f"MISS - {candidate}  (similar: {close})")

if __name__ == "__main__":
    main()