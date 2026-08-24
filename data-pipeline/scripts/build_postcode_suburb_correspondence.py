# import pandas as pd
# import json

# MB_COUNTS_PATH = "raw/abs/correspondence/mesh_block_counts_2021.xlsx"
# MB_TO_SA2_PATH = "raw/abs/correspondence/MB_2021_AUST.xlsx"
# MB_TO_POA_PATH = "raw/abs/correspondence/POA_2021_AUST.xlsx"
# SUBURB_GROUPS_PATH = "processed/suburb_groups.json"
# OUTPUT_PATH = "processed/postcode_suburb_correspondence.csv"


# def load_nsw_mesh_block_counts():
#     """
#     NSW is split across two worksheets ('Table 1' and 'Table 1.1') in the
#     ABS mesh block counts file. Header row is at index 6 (0-indexed) in
#     each sheet: MB_CODE_2021, MB_CATEGORY_NAME_2021, AREA_ALBERS_SQKM,
#     Dwelling, Person, State.
#     """
#     part1 = pd.read_excel(MB_COUNTS_PATH, sheet_name="Table 1", header=6)
#     part2 = pd.read_excel(MB_COUNTS_PATH, sheet_name="Table 1.1", header=6)
#     combined = pd.concat([part1, part2], ignore_index=True)

#     # Sanity check: this file should only contain NSW rows (State == 1)
#     unexpected_states = combined[combined["State"] != 1]
#     if len(unexpected_states) > 0:
#         print(f"WARNING: {len(unexpected_states)} rows with unexpected State value found — inspect before trusting.")

#     return combined[["MB_CODE_2021", "Person"]]


# def main():
#     print("Loading NSW mesh block population counts...")
#     mb_counts = load_nsw_mesh_block_counts()
#     print(f"  {len(mb_counts)} mesh blocks, {mb_counts['Person'].sum():,} total persons")

#     print("Loading Mesh Block -> SA2 mapping...")
#     mb_to_sa2 = pd.read_excel(MB_TO_SA2_PATH, usecols=["MB_CODE_2021", "SA2_CODE_2021", "SA2_NAME_2021"])

#     print("Loading Mesh Block -> Postcode (POA) mapping...")
#     mb_to_poa = pd.read_excel(MB_TO_POA_PATH, usecols=["MB_CODE_2021", "POA_CODE_2021", "POA_NAME_2021"])

#     print("Joining on MB_CODE_2021...")
#     joined = mb_counts.merge(mb_to_sa2, on="MB_CODE_2021", how="inner")
#     joined = joined.merge(mb_to_poa, on="MB_CODE_2021", how="inner")
#     print(f"  {len(joined)} mesh blocks matched across all three files")

#     # Aggregate: population living in the overlap of each (postcode, SA2) pair
#     overlap = joined.groupby(["POA_CODE_2021", "SA2_CODE_2021", "SA2_NAME_2021"])["Person"].sum().reset_index()
#     overlap = overlap.rename(columns={"Person": "population_in_overlap"})

#     print(f"\n{len(overlap)} distinct (postcode, SA2) overlap pairs with nonzero population")

#     with open(SUBURB_GROUPS_PATH) as f:
#         suburb_groups = json.load(f)

#     # Build SA2 name -> suburb lookup (a suburb may span multiple SA2 names)
#     sa2_to_suburb = {}
#     for suburb, sa2_names in suburb_groups.items():
#         for sa2_name in sa2_names:
#             sa2_to_suburb[sa2_name] = suburb

#     overlap["suburb"] = overlap["SA2_NAME_2021"].map(sa2_to_suburb)
#     matched = overlap[overlap["suburb"].notna()].copy()
#     print(f"{len(matched)} overlap pairs matched to a known suburb ({matched['suburb'].nunique()} unique suburbs)")

#     # For each suburb, compute what share of its total (matched) population
#     # each postcode represents -> population-weighted ratio per postcode.
#     suburb_totals = matched.groupby("suburb")["population_in_overlap"].sum().rename("suburb_total_population")
#     matched = matched.merge(suburb_totals, on="suburb")
#     matched["weight"] = matched["population_in_overlap"] / matched["suburb_total_population"]

#     # Collapse to one row per (suburb, postcode) — a suburb spanning multiple
#     # SA2s may have the same postcode appear more than once before this step.
#     result = (
#         matched.groupby(["suburb", "POA_CODE_2021"])
#         .agg(population_in_overlap=("population_in_overlap", "sum"))
#         .reset_index()
#     )
#     result = result.merge(suburb_totals, on="suburb")
#     result["weight"] = result["population_in_overlap"] / result["suburb_total_population"]
#     result = result.rename(columns={"POA_CODE_2021": "postcode"})
#     result = result.sort_values(["suburb", "weight"], ascending=[True, False])

#     result.to_csv(OUTPUT_PATH, index=False)
#     print(f"\nSaved correspondence table to {OUTPUT_PATH}")
#     print(f"{result['suburb'].nunique()} suburbs covered, {len(result)} suburb-postcode weighted pairs")

#     # Validation prints — inspect before trusting
#     print("\n--- Suburbs with the most postcodes (check these aren't garbage) ---")
#     postcode_counts = result.groupby("suburb")["postcode"].count().sort_values(ascending=False)
#     print(postcode_counts.head(10))

#     print("\n--- Sample: weight breakdown for a few known suburbs ---")
#     for suburb in ["Parramatta", "Bondi", "Wolli Creek"]:
#         sub = result[result["suburb"] == suburb]
#         if len(sub) > 0:
#             print(f"\n{suburb}:")
#             print(sub[["postcode", "population_in_overlap", "weight"]].to_string(index=False))
#         else:
#             print(f"\n{suburb}: NOT FOUND in correspondence table")


# if __name__ == "__main__":
#     main()




import pandas as pd
import json
import sqlite3

MB_COUNTS_PATH = "raw/abs/correspondence/mesh_block_counts_2021.xlsx"
MB_TO_SA2_PATH = "raw/abs/correspondence/MB_2021_AUST.xlsx"
MB_TO_POA_PATH = "raw/abs/correspondence/POA_2021_AUST.xlsx"
SUBURB_GROUPS_PATH = "processed/suburb_groups.json"
DB_PATH = "processed/city_soul_score.db"
OUTPUT_PATH = "processed/postcode_suburb_correspondence.csv"


def load_nsw_mesh_block_counts():
    """
    NSW is split across two worksheets ('Table 1' and 'Table 1.1') in the
    ABS mesh block counts file. Header row is at index 6 (0-indexed) in
    each sheet: MB_CODE_2021, MB_CATEGORY_NAME_2021, AREA_ALBERS_SQKM,
    Dwelling, Person, State.

    Each sheet has a few trailing footer rows (data source notes, copyright)
    that pandas reads as extra rows with NaN MB_CODE_2021 -- these can't
    match on MB_CODE_2021 in later joins so they're harmless, but dropped
    explicitly here to keep row counts honest.
    """
    part1 = pd.read_excel(MB_COUNTS_PATH, sheet_name="Table 1", header=6)
    part2 = pd.read_excel(MB_COUNTS_PATH, sheet_name="Table 1.1", header=6)
    combined = pd.concat([part1, part2], ignore_index=True)
    combined = combined.dropna(subset=["MB_CODE_2021"])

    unexpected_states = combined[combined["State"] != 1]
    if len(unexpected_states) > 0:
        print(f"WARNING: {len(unexpected_states)} rows with unexpected State value found — inspect before trusting.")

    return combined[["MB_CODE_2021", "Person"]]


def main():
    print("Loading NSW mesh block population counts...")
    mb_counts = load_nsw_mesh_block_counts()
    print(f"  {len(mb_counts)} mesh blocks, {mb_counts['Person'].sum():,.0f} total persons")

    print("Loading Mesh Block -> SA2 mapping...")
    mb_to_sa2 = pd.read_excel(MB_TO_SA2_PATH, usecols=["MB_CODE_2021", "SA2_CODE_2021", "SA2_NAME_2021"])

    print("Loading Mesh Block -> Postcode (POA) mapping...")
    mb_to_poa = pd.read_excel(MB_TO_POA_PATH, usecols=["MB_CODE_2021", "POA_CODE_2021", "POA_NAME_2021"])

    print("Joining on MB_CODE_2021...")
    joined = mb_counts.merge(mb_to_sa2, on="MB_CODE_2021", how="inner")
    joined = joined.merge(mb_to_poa, on="MB_CODE_2021", how="inner")
    print(f"  {len(joined)} mesh blocks matched across all three files")

    overlap = joined.groupby(["POA_CODE_2021", "SA2_CODE_2021", "SA2_NAME_2021"])["Person"].sum().reset_index()
    overlap = overlap.rename(columns={"Person": "population_in_overlap"})
    print(f"\n{len(overlap)} distinct (postcode, SA2) overlap pairs")

    # Drop zero-population overlaps (e.g. industrial/non-residential mesh
    # blocks) -- these carry no real weighting signal and just clutter the
    # per-suburb postcode counts.
    before = len(overlap)
    overlap = overlap[overlap["population_in_overlap"] > 0]
    print(f"Dropped {before - len(overlap)} zero-population overlap rows")

    with open(SUBURB_GROUPS_PATH) as f:
        suburb_groups = json.load(f)

    # Restrict to the 321 suburbs actually scored in the app (suburb_groups.json
    # has 334 entries -- 13 are non-residential SA2s excluded from scoring,
    # see docs/data_notes.md).
    conn = sqlite3.connect(DB_PATH)
    valid_suburbs = set(r[0] for r in conn.execute("SELECT suburb FROM suburbs").fetchall())
    conn.close()
    print(f"Restricting to {len(valid_suburbs)} scored suburbs (excludes 13 non-residential SA2 groups)")

    sa2_to_suburb = {}
    for suburb, sa2_names in suburb_groups.items():
        if suburb not in valid_suburbs:
            continue
        for sa2_name in sa2_names:
            sa2_to_suburb[sa2_name] = suburb

    overlap["suburb"] = overlap["SA2_NAME_2021"].map(sa2_to_suburb)
    matched = overlap[overlap["suburb"].notna()].copy()
    print(f"{len(matched)} overlap pairs matched to a scored suburb ({matched['suburb'].nunique()} unique suburbs)")

    suburb_totals = matched.groupby("suburb")["population_in_overlap"].sum().rename("suburb_total_population")
    matched = matched.merge(suburb_totals, on="suburb")

    result = (
        matched.groupby(["suburb", "POA_CODE_2021"])
        .agg(population_in_overlap=("population_in_overlap", "sum"))
        .reset_index()
    )
    result = result.merge(suburb_totals, on="suburb")
    result["weight"] = result["population_in_overlap"] / result["suburb_total_population"]
    result = result.rename(columns={"POA_CODE_2021": "postcode"})
    result = result.sort_values(["suburb", "weight"], ascending=[True, False])

    result.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved correspondence table to {OUTPUT_PATH}")
    print(f"{result['suburb'].nunique()} suburbs covered, {len(result)} suburb-postcode weighted pairs")

    missing_suburbs = valid_suburbs - set(result["suburb"].unique())
    print(f"\nScored suburbs with NO postcode correspondence at all: {len(missing_suburbs)}")
    if missing_suburbs:
        print(sorted(missing_suburbs))

    print("\n--- Suburbs with the most postcodes (cleaned, zero-weight rows removed) ---")
    postcode_counts = result.groupby("suburb")["postcode"].count().sort_values(ascending=False)
    print(postcode_counts.head(10))

    print("\n--- Sample: weight breakdown for a few known suburbs ---")
    for suburb in ["Parramatta", "Bondi Beach - North Bondi", "Wolli Creek"]:
        sub = result[result["suburb"] == suburb]
        if len(sub) > 0:
            print(f"\n{suburb}:")
            print(sub[["postcode", "population_in_overlap", "weight"]].to_string(index=False))
        else:
            print(f"\n{suburb}: NOT FOUND in correspondence table")


if __name__ == "__main__":
    main()