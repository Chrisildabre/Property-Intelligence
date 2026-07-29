import re
import geopandas as gpd
from collections import defaultdict

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"

DIRECTIONAL_SUFFIXES = [
    "North", "South", "East", "West",
    "Central", "Inner", "Outer", "Upper", "Lower"
]

def strip_directional(name):
    """
    Try to extract a 'base' suburb name by stripping trailing directional
    qualifiers, e.g. 'Mosman - South' -> 'Mosman', 'Chatswood - East' -> 'Chatswood'.
    Leaves compound multi-suburb names (with ' - ' joining two DIFFERENT
    suburb names, not a direction) alone, since those need manual review.
    """
    clean = re.sub(r"\s*\(NSW\)\s*", "", name).strip()

    if " - " not in clean:
        return clean  # no splitting needed

    parts = [p.strip() for p in clean.split(" - ")]
    # If the last part is just a directional word, strip it
    if parts[-1] in DIRECTIONAL_SUFFIXES:
        return " - ".join(parts[:-1])
    # If the FIRST part before a bracketed direction, e.g. "Chatswood (West)"
    match = re.match(r"^(.+?)\s*\((North|South|East|West|Central)\)$", parts[0])
    if match:
        return match.group(1).strip()

    return clean  # leave compound names (genuinely different suburbs) as-is


def main():
    gdf = gpd.read_file(SHP_PATH)
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    all_names = list(sydney["SA2_NAME21"])

    groups = defaultdict(list)
    for name in all_names:
        base = strip_directional(name)
        groups[base].append(name)

    multi_groups = {base: members for base, members in groups.items() if len(members) > 1}
    single_groups = {base: members for base, members in groups.items() if len(members) == 1}

    print(f"Total SA2s: {len(all_names)}")
    print(f"Grouped into {len(groups)} suburb groups")
    print(f"  - {len(multi_groups)} groups with multiple SA2 parts")
    print(f"  - {len(single_groups)} groups with a single SA2 (no splitting needed)")

    print("\n=== Sample of MULTI-part groups (spot-check these) ===")
    for base, members in list(multi_groups.items())[:30]:
        print(f"  {base}: {members}")

if __name__ == "__main__":
    main()