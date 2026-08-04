import pandas as pd
import sqlite3
import numpy as np

BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"
DB_PATH = "processed/city_soul_score.db"

def build_monthly_series(matched_names, crime_df, month_columns):
    subset = crime_df[crime_df["Suburb"].isin(matched_names)]
    monthly_totals = subset[month_columns].sum(axis=0)
    monthly_totals.index = pd.to_datetime(monthly_totals.index, format="%b %Y")
    return monthly_totals.sort_index()

def main():
    conn = sqlite3.connect(DB_PATH)
    suburbs = pd.read_sql("SELECT suburb, matched_bocsar_suburbs FROM suburbs", conn)
    conn.close()

    crime_df = pd.read_csv(BOCSAR_CSV_PATH)
    month_columns = [c for c in crime_df.columns if c not in ["Suburb", "Offence category", "Subcategory"]]

    all_5yr_changes = []

    for _, row in suburbs.iterrows():
        if not row["matched_bocsar_suburbs"]:
            continue
        matched_names = [n.strip() for n in row["matched_bocsar_suburbs"].split(",")]
        series = build_monthly_series(matched_names, crime_df, month_columns)
        rolling_annual = series.rolling(window=12).sum().dropna()

        if len(rolling_annual) < 61:
            continue

        # For every possible starting point, compare value now vs. exactly 5 years (60 months) later
        values = rolling_annual.values
        for i in range(len(values) - 60):
            start_val = values[i]
            end_val = values[i + 60]
            if start_val > 20:  # ignore suburbs/periods with near-zero counts (ratios become meaningless noise)
                pct_change = (end_val - start_val) / start_val
                all_5yr_changes.append(pct_change)

    changes = pd.Series(all_5yr_changes)
    print(f"Total 5-year change observations: {len(changes)}")
    print(f"\nPercentiles of REAL historical 5-year % change:")
    for p in [1, 2.5, 5, 10, 25, 50, 75, 90, 95, 97.5, 99]:
        print(f"  {p}th percentile: {changes.quantile(p/100)*100:.1f}%")

if __name__ == "__main__":
    main()