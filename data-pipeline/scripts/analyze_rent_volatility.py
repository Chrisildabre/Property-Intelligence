import pandas as pd
import numpy as np

APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"

# Candidate forecast horizons, in quarters (1yr, 2yr, 3yr, 5yr)
CANDIDATE_HORIZONS_QUARTERS = [4, 8, 12, 20]


def main():
    rent = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="Postcode Rent")
    rent["Date"] = pd.to_datetime(rent["Date"])
    rent = rent[(rent["Dwelling Type"] == "Total") & (rent["Aggregated Dwelling Type"] == "Total")]

    print(f"Full date range: {rent['Date'].min().strftime('%Y-%m')} to {rent['Date'].max().strftime('%Y-%m')}")
    print(f"Postcodes: {rent['Postcode'].nunique()}")

    # Build a wide postcode x quarter matrix of median weekly rent
    pivot = rent.pivot_table(index="Postcode", columns="Date", values="Median weekly rent")
    pivot = pivot.sort_index(axis=1)  # ensure chronological column order

    print(f"\nTotal quarters available: {pivot.shape[1]}")

    for horizon in CANDIDATE_HORIZONS_QUARTERS:
        years = horizon / 4
        changes = []

        for postcode, row in pivot.iterrows():
            values = row.values
            n = len(values)
            for start in range(n - horizon):
                v_start = values[start]
                v_end = values[start + horizon]
                if pd.notna(v_start) and pd.notna(v_end) and v_start > 0:
                    pct_change = (v_end - v_start) / v_start
                    changes.append(pct_change)

        changes = np.array(changes)
        print(f"\n--- Horizon: {horizon} quarters ({years:.1f} years) ---")
        print(f"  Overlapping windows available: {len(changes)}")
        if len(changes) > 0:
            print(f"  1st percentile change: {np.percentile(changes, 1):+.1%}")
            print(f"  5th percentile change: {np.percentile(changes, 5):+.1%}")
            print(f"  50th percentile (median) change: {np.percentile(changes, 50):+.1%}")
            print(f"  95th percentile change: {np.percentile(changes, 95):+.1%}")
            print(f"  99th percentile change: {np.percentile(changes, 99):+.1%}")
            print(f"  Min / Max: {changes.min():+.1%} / {changes.max():+.1%}")

    # Also check: recent-quarter volatility (for the "Stable" case margin,
    # same role as recent.std() in the crime forecast fix)
    print("\n--- Recent (last 8 quarters, 2022-04 onward) volatility per postcode ---")
    recent_cols = [c for c in pivot.columns if c >= pd.Timestamp("2022-04-01")]
    recent = pivot[recent_cols]
    recent_std_per_postcode = recent.std(axis=1, skipna=True)
    print(recent_std_per_postcode.describe())


if __name__ == "__main__":
    main()