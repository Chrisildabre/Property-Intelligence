import re
import json
import geopandas as gpd
from collections import defaultdict

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
OUTPUT_PATH = "processed/suburb_groups.json"

DIRECTIONAL_SUFFIXES = ["North", "South", "East", "West", "Central", "Inner", "Outer", "Upper", "Lower"]

def strip_directional(name):
    clean = re.sub(r"\s*\(NSW\)\s*", "", name).strip()
    if " - " not in clean:
        return clean
    parts = [p.strip() for p in clean.split(" - ")]
    if parts[-1] in DIRECTIONAL_SUFFIXES:
        return " - ".join(parts[:-1])
    match = re.match(r"^(.+?)\s*\((North|South|East|West|Central)\)$", parts[0])
    if match:
        return match.group(1).strip()
    return clean

def has_suspicious_extra_suburb(members):
    """
    Flag groups where a member's name looks like it tacked on a genuinely
    DIFFERENT suburb name (not just a direction), e.g.
    'Chatswood (West) - Lane Cove North' includes 'Lane Cove North'.
    """
    for member in members:
        clean = re.sub(r"\s*\(NSW\)\s*", "", member).strip()
        parts = [p.strip() for p in clean.split(" - ")]
        if len(parts) > 1:
            last_part_words = parts[-1].split()
            # If the last part is MORE than just a single directional word,
            # it's likely a real second suburb name tacked on.
            if not (len(last_part_words) == 1 and last_part_words[0] in DIRECTIONAL_SUFFIXES):
                return True
    return False

def main():
    gdf = gpd.read_file(SHP_PATH)
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    all_names = list(sydney["SA2_NAME21"])

    groups = defaultdict(list)
    for name in all_names:
        groups[strip_directional(name)].append(name)

    suspicious = {base: members for base, members in groups.items()
                  if len(members) > 1 and has_suspicious_extra_suburb(members)}

    print(f"Total suburb groups: {len(groups)}")
    print(f"\nFlagged for manual review ({len(suspicious)} groups) — these merge in what looks like a genuinely different suburb name:")
    for base, members in suspicious.items():
        print(f"  {base}: {members}")

    with open(OUTPUT_PATH, "w") as f:
        json.dump(groups, f, indent=2)
    print(f"\nSaved full suburb group mapping ({len(groups)} suburbs) to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()