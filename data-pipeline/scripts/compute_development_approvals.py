import pandas as pd
import geopandas as gpd
import sqlite3
import json

APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"
SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
DB_PATH = "processed/city_soul_score.db"
SUBURB_GROUPS_PATH = "processed/suburb_groups.json"

# "New supply" building types — excludes modifications to existing dwellings
NEW_SUPPLY_TYPES = [
    "Houses", "Townhouses 1 storey", "Townhouses 2+ storeys",
    "Apartments 1-2 storeys", "Apartments 3 storeys", "Apartments 4+ storeys",
    "Apartments 4-8 storeys", "Apartments 9+ storeys", "Other Dwellings",
]

DENSITY_BUCKETS = {
    "Houses": "Low",
    "Townhouses 1 storey": "Low",
    "Townhouses 2+ storeys": "Medium",
    "Apartments 1-2 storeys": "Medium",
    "Apartments 3 storeys": "Medium",
    "Apartments 4+ storeys": "High",
    "Apartments 4-8 storeys": "High",
    "Apartments 9+ storeys": "High",
    "Other Dwellings": "Other",
}


def main():
    print("Loading SA2 Approvals sheet...")
    approvals = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="SA2 Approvals")
    approvals["Date"] = pd.to_datetime(approvals["Date"])

    latest_date = approvals["Date"].max()
    window_start = latest_date - pd.DateOffset(months=11)
    print(f"Using window: {window_start.strftime('%Y-%m')} to {latest_date.strftime('%Y-%m')}")

    recent = approvals[
        (approvals["Date"] >= window_start) & (approvals["Type of Building"].isin(NEW_SUPPLY_TYPES))
    ].copy()
    recent["density_bucket"] = recent["Type of Building"].map(DENSITY_BUCKETS)

    # Aggregate by SA2 code: total dwellings, and dwellings per density bucket
    by_sa2 = recent.groupby("SA2 Code")["Number of Dwellings"].sum()
    by_sa2_density = recent.groupby(["SA2 Code", "density_bucket"])["Number of Dwellings"].sum().unstack(fill_value=0)

    print("Loading SA2 boundaries and suburb groups...")
    gdf = gpd.read_file(SHP_PATH)
    gdf = gdf[gdf["SA2_CODE21"].str.isdigit()]  # drop ABS placeholder code for 'Outside Australia'
    code_lookup = dict(zip(gdf["SA2_NAME21"], gdf["SA2_CODE21"].astype(int)))

    with open(SUBURB_GROUPS_PATH) as f:
        suburb_groups = json.load(f)

    conn = sqlite3.connect(DB_PATH)
    suburb_pop = pd.read_sql("SELECT suburb, population_2025 FROM suburbs", conn)
    pop_lookup = dict(zip(suburb_pop["suburb"], suburb_pop["population_2025"]))
    valid_suburbs = suburb_pop["suburb"].tolist()

    results = []
    no_data = []

    for suburb in valid_suburbs:
        sa2_names = suburb_groups.get(suburb, [])
        sa2_codes = [code_lookup[name] for name in sa2_names if name in code_lookup]

        matched_codes = [c for c in sa2_codes if c in by_sa2.index]

        if not matched_codes:
            no_data.append(suburb)
            continue

        total_dwellings = int(by_sa2[matched_codes].sum())

        density_totals = {"Low": 0, "Medium": 0, "High": 0, "Other": 0}
        for code in matched_codes:
            if code in by_sa2_density.index:
                for bucket in density_totals:
                    if bucket in by_sa2_density.columns:
                        density_totals[bucket] += by_sa2_density.loc[code, bucket]

        population = pop_lookup.get(suburb)

        results.append({
            "suburb": suburb,
            "total_dwellings_approved_12mo": total_dwellings,
            "low_density_count": density_totals["Low"],
            "medium_density_count": density_totals["Medium"],
            "high_density_count": density_totals["High"],
            "population_2025": population,
            "data_window_end": latest_date.strftime("%Y-%m"),
        })

    result_df = pd.DataFrame(results)

    # --- Sydney-wide reference ratio (display-only signal, same ratio-based
    # pattern used for the other categories: rate = dwellings per 1,000 residents) ---
    # Note: this is NOT fed into the composite livability score. Development
    # approvals can read as positive (growth, future amenity) or negative
    # (construction disruption, oversupply risk) — see handoff discussion.
    # Stored purely for display as "X.X times Sydney average approval activity".
    valid_for_ref = result_df.dropna(subset=["population_2025"])
    valid_for_ref = valid_for_ref[valid_for_ref["population_2025"] > 0]

    sydney_total_dwellings = valid_for_ref["total_dwellings_approved_12mo"].sum()
    sydney_total_population = valid_for_ref["population_2025"].sum()
    sydney_avg_rate_per_1000 = (sydney_total_dwellings / sydney_total_population) * 1000

    print(f"\nSydney-wide reference rate: {sydney_avg_rate_per_1000:.3f} dwellings approved per 1,000 residents")

    result_df["dwellings_per_1000_pop"] = result_df.apply(
        lambda r: (r["total_dwellings_approved_12mo"] / r["population_2025"] * 1000)
        if pd.notna(r["population_2025"]) and r["population_2025"] > 0 else None,
        axis=1,
    )
    result_df["approval_ratio_vs_sydney"] = result_df["dwellings_per_1000_pop"].apply(
        lambda rate: round(rate / sydney_avg_rate_per_1000, 3) if pd.notna(rate) else None
    )

    result_df.to_sql("development_approvals", conn, if_exists="replace", index=False)
    conn.close()

    print(f"\nSaved {len(result_df)} suburbs with approval data")
    print(f"No matching approval data for {len(no_data)} suburbs: {no_data[:20]}{'...' if len(no_data) > 20 else ''}")
    print(f"\nTop 10 suburbs by total dwellings approved:")
    print(result_df.sort_values("total_dwellings_approved_12mo", ascending=False)
          .head(10)[["suburb", "total_dwellings_approved_12mo", "approval_ratio_vs_sydney"]])
    print(f"\nTop 10 suburbs by approval_ratio_vs_sydney (rate-adjusted, small suburbs can spike here):")
    print(result_df.sort_values("approval_ratio_vs_sydney", ascending=False)
          .head(10)[["suburb", "total_dwellings_approved_12mo", "population_2025", "approval_ratio_vs_sydney"]])


if __name__ == "__main__":
    main()