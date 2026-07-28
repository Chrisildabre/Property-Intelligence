import pandas as pd
import geopandas as gpd

SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"
BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

POP_COLUMN_NAMES = [
    "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
    "SA3 code", "SA3 name", "SA2 code", "SA2 name",
    "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
    "Natural increase", "Net internal migration", "Net overseas migration",
    "Area km2", "Population density 2025"
]
import re

def build_sa2_to_bocsar_matches(sa2_names, bocsar_suburb_names):
    """
    For each SA2 name, try to find matching BOCSAR suburb(s):
    1. Exact match first
    2. If SA2 name is compound ("X - Y - Z"), try matching each part
    Returns: dict of {sa2_name: [matched_bocsar_suburb_names]}
    """
    bocsar_lower_map = {name.lower(): name for name in bocsar_suburb_names}
    matches = {}

    for sa2_name in sa2_names:
        clean_name = re.sub(r"\s*\(NSW\)\s*", "", sa2_name).strip()

        # Try exact match first
        if clean_name.lower() in bocsar_lower_map:
            matches[sa2_name] = [bocsar_lower_map[clean_name.lower()]]
            continue

        # Try splitting on " - " and matching each part
        parts = [p.strip() for p in clean_name.split(" - ")]
        found = [bocsar_lower_map[p.lower()] for p in parts if p.lower() in bocsar_lower_map]
        if found:
            matches[sa2_name] = found

    return matches

# def main():
#     print("Loading SA2 boundaries...")
#     gdf = gpd.read_file(SHP_PATH)
#     print("GCC_NAME21 values available:", gdf["GCC_NAME21"].unique())

#     sydney_sa2s = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
#     print(f"\nGreater Sydney SA2 count: {len(sydney_sa2s)}")

#     print("\nLoading ABS population data...")
#     pop_df = pd.read_excel(POP_XLSX_PATH, sheet_name="Table 1", skiprows=6, header=None, names=POP_COLUMN_NAMES)
#     pop_df = pop_df.dropna(subset=["SA2 name"])

#     sydney_pop = pop_df[pop_df["GCCSA name"] == "Greater Sydney"]
#     total_population = sydney_pop["ERP 2025"].sum()
#     print(f"Total Greater Sydney population (2025): {total_population:,.0f}")

#     print("\nLoading BOCSAR crime data...")
#     crime_df = pd.read_csv(BOCSAR_CSV_PATH)
#     recent_months = [c for c in crime_df.columns if c not in ["Suburb", "Offence category", "Subcategory"]][-12:]
#     crime_df["total_12mo"] = crime_df[recent_months].sum(axis=1)

#     # Match BOCSAR suburb names against Greater Sydney SA2 names (exact match only, documented approximation)
#     sydney_sa2_names = set(sydney_sa2s["SA2_NAME21"])
#     matched_crime = crime_df[crime_df["Suburb"].isin(sydney_sa2_names)]

#     matched_suburb_names = set(matched_crime["Suburb"].unique())
#     print(f"\nBOCSAR suburbs matched to Greater Sydney SA2 names: {len(matched_suburb_names)} out of {len(sydney_sa2_names)} SA2s")

#     total_crime = matched_crime["total_12mo"].sum()

#     # Use population of only the MATCHED SA2s for a consistent rate
#     matched_pop = sydney_pop[sydney_pop["SA2 name"].isin(matched_suburb_names)]["ERP 2025"].sum()

#     print(f"Total crime incidents (matched suburbs, 12mo): {total_crime:,.0f}")
#     print(f"Population of matched suburbs: {matched_pop:,.0f}")

#     sydney_crime_rate_per_1000 = (total_crime / matched_pop) * 1000
#     print(f"\nSydney reference crime rate per 1000: {sydney_crime_rate_per_1000:.2f}")




def main():
    print("Loading SA2 boundaries...")
    gdf = gpd.read_file(SHP_PATH)
    sydney_sa2s = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    print(f"Greater Sydney SA2 count: {len(sydney_sa2s)}")

    print("\nLoading ABS population data...")
    pop_df = pd.read_excel(POP_XLSX_PATH, sheet_name="Table 1", skiprows=6, header=None, names=POP_COLUMN_NAMES)
    pop_df = pop_df.dropna(subset=["SA2 name"])
    sydney_pop = pop_df[pop_df["GCCSA name"] == "Greater Sydney"]
    total_population = sydney_pop["ERP 2025"].sum()
    print(f"Total Greater Sydney population (2025): {total_population:,.0f}")

    print("\nLoading BOCSAR crime data...")
    crime_df = pd.read_csv(BOCSAR_CSV_PATH)
    recent_months = [c for c in crime_df.columns if c not in ["Suburb", "Offence category", "Subcategory"]][-12:]
    crime_df["total_12mo"] = crime_df[recent_months].sum(axis=1)
    crime_by_suburb = crime_df.groupby("Suburb")["total_12mo"].sum()

    sydney_sa2_names = list(sydney_sa2s["SA2_NAME21"])
    bocsar_suburb_names = list(crime_df["Suburb"].unique())

    sa2_matches = build_sa2_to_bocsar_matches(sydney_sa2_names, bocsar_suburb_names)
    print(f"\nSA2s with at least one BOCSAR match: {len(sa2_matches)} out of {len(sydney_sa2_names)}")

    # Sum crime across ALL matched suburb parts (avoiding double counting via set)
    all_matched_bocsar_suburbs = set()
    for matched_list in sa2_matches.values():
        all_matched_bocsar_suburbs.update(matched_list)

    total_crime = crime_by_suburb[crime_by_suburb.index.isin(all_matched_bocsar_suburbs)].sum()

    matched_sa2_names = set(sa2_matches.keys())
    matched_pop = sydney_pop[sydney_pop["SA2 name"].isin(matched_sa2_names)]["ERP 2025"].sum()
    coverage_pct = (matched_pop / total_population) * 100

    print(f"Total crime incidents (matched, 12mo): {total_crime:,.0f}")
    print(f"Population covered by matched SA2s: {matched_pop:,.0f} ({coverage_pct:.1f}% of Greater Sydney)")

    sydney_crime_rate_per_1000 = (total_crime / matched_pop) * 1000
    print(f"\nSydney reference crime rate per 1000: {sydney_crime_rate_per_1000:.2f}")

if __name__ == "__main__":
    main()

