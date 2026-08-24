# import pandas as pd
# import numpy as np
# from scipy import stats
# import sqlite3
# import json

# APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"
# CORRESPONDENCE_PATH = "processed/postcode_suburb_correspondence.csv"
# DB_PATH = "processed/city_soul_score.db"

# RECENT_QUARTERS = 8  # 2-year trend window, empirically justified (see analyze_rent_volatility.py)
# SIGNIFICANCE_P = 0.05

# # Empirically derived from analyze_rent_volatility.py, 8-quarter horizon,
# # full 213-postcode history (4,065 overlapping windows). NOT guessed.
# CAP_LOW_PCT = -0.181
# CAP_HIGH_PCT = 0.512

# # Per-quarter damping applied to the naive extrapolated slope, analogous to
# # crime forecasting's annual 0.75 damping factor. This is a starting
# # assumption (not empirically derived like the cap above) -- the empirical
# # cap is the real backstop against unrealistic projections regardless of
# # this value.
# QUARTERLY_DAMPING = 0.90

# # Credibility shrinkage constant for the *uncertainty margin* (not the rent
# # level itself -- rent levels are real, legitimate differences between
# # suburbs, not noise to shrink toward a citywide average, unlike crime
# # rates). Starting assumption, same k as crime's rate-shrinkage but used
# # for a different purpose here; worth revisiting once results are reviewed.
# CREDIBILITY_K = 50


# def load_blended_suburb_series():
#     rent = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="Postcode Rent")
#     rent["Date"] = pd.to_datetime(rent["Date"])
#     rent = rent[(rent["Dwelling Type"] == "Total") & (rent["Aggregated Dwelling Type"] == "Total")]

#     correspondence = pd.read_csv(CORRESPONDENCE_PATH)

#     rent_pivot = rent.pivot_table(index="Date", columns="Postcode", values="Median weekly rent")
#     bonds_pivot = rent.pivot_table(index="Date", columns="Postcode", values="New Bonds Lodged No")
#     quarters = sorted(rent_pivot.index)

#     suburb_series = {}  # suburb -> DataFrame with columns [date, blended_rent, total_bonds]

#     for suburb, group in correspondence.groupby("suburb"):
#         postcodes = group["postcode"].tolist()
#         weights = dict(zip(group["postcode"], group["weight"]))
#         available_postcodes = [p for p in postcodes if p in rent_pivot.columns]

#         if not available_postcodes:
#             continue  # no rent data at all for this suburb (documented coverage gap)

#         rows = []
#         for q in quarters:
#             rent_vals = rent_pivot.loc[q, available_postcodes]
#             present = rent_vals.dropna()
#             if len(present) == 0:
#                 continue
#             # Renormalize weights among postcodes actually present this quarter
#             present_weights = {p: weights[p] for p in present.index}
#             weight_sum = sum(present_weights.values())
#             if weight_sum == 0:
#                 continue
#             blended_rent = sum(present[p] * present_weights[p] for p in present.index) / weight_sum

#             bond_vals = bonds_pivot.loc[q, available_postcodes].dropna()
#             total_bonds = bond_vals.sum() if len(bond_vals) > 0 else 0

#             rows.append({"date": q, "blended_rent": blended_rent, "total_bonds": total_bonds})

#         if rows:
#             suburb_series[suburb] = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)

#     return suburb_series


# def forecast_suburb(series_df):
#     """
#     series_df: DataFrame with columns [date, blended_rent, total_bonds],
#     sorted chronologically. Returns a dict of forecast results, or None if
#     there isn't enough recent data to forecast responsibly.
#     """
#     if len(series_df) < RECENT_QUARTERS:
#         return None  # not enough history for a trend window at all

#     recent = series_df.tail(RECENT_QUARTERS).reset_index(drop=True)
#     current_rent = recent["blended_rent"].iloc[-1]
#     avg_bonds = recent["total_bonds"].mean()

#     x = np.arange(len(recent))
#     y = recent["blended_rent"].values
#     slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

#     credibility = avg_bonds / (avg_bonds + CREDIBILITY_K)

#     if p_value < SIGNIFICANCE_P:
#         trend_direction = "Rising" if slope > 0 else "Falling"

#         # Naive extrapolation to RECENT_QUARTERS beyond the last observed point
#         naive_end_value = intercept + slope * (len(recent) - 1 + RECENT_QUARTERS)
#         naive_pct_change = (naive_end_value - current_rent) / current_rent

#         # Apply per-quarter damping to the slope's forward contribution,
#         # then cap to the empirically observed 1st/99th percentile range
#         # for this horizon -- the cap is the real safety net.
#         damped_pct_change = naive_pct_change * (QUARTERLY_DAMPING ** RECENT_QUARTERS)
#         capped_pct_change = max(CAP_LOW_PCT, min(CAP_HIGH_PCT, damped_pct_change))
#         projected_rent = current_rent * (1 + capped_pct_change)

#         # Margin widens for low-credibility (thin bond count) suburbs
#         base_margin_pct = abs(std_err * RECENT_QUARTERS / current_rent)
#     else:
#         trend_direction = "Stable"
#         capped_pct_change = 0.0
#         projected_rent = current_rent
#         recent_std = recent["blended_rent"].std()
#         base_margin_pct = (recent_std * np.sqrt(RECENT_QUARTERS)) / current_rent

#     # Thin-bond-count suburbs get a wider margin (up to ~2x at credibility -> 0),
#     # well-sampled suburbs (credibility -> 1) keep the base margin.
#     margin_multiplier = 2 - credibility
#     margin_pct = base_margin_pct * margin_multiplier

#     return {
#         "current_rent": round(current_rent, 2),
#         "projected_rent_2yr": round(projected_rent, 2),
#         "projected_change_pct": round(capped_pct_change * 100, 2),
#         "trend_direction": trend_direction,
#         "p_value": round(p_value, 4),
#         "avg_bonds_recent": round(avg_bonds, 1),
#         "credibility": round(credibility, 3),
#         "margin_pct": round(margin_pct * 100, 2),
#         "history": [
#             {"date": row["date"].strftime("%Y-%m"), "rent": round(row["blended_rent"], 2)}
#             for _, row in series_df.iterrows()
#         ],
#     }


# def main():
#     print("Building population-weighted suburb rent series...")
#     suburb_series = load_blended_suburb_series()
#     print(f"  {len(suburb_series)} suburbs have at least some rent data")

#     conn = sqlite3.connect(DB_PATH)
#     valid_suburbs = set(r[0] for r in conn.execute("SELECT suburb FROM suburbs").fetchall())

#     results = []
#     no_data = []
#     for suburb in valid_suburbs:
#         series_df = suburb_series.get(suburb)
#         if series_df is None:
#             no_data.append(suburb)
#             continue
#         forecast = forecast_suburb(series_df)
#         if forecast is None:
#             no_data.append(suburb)
#             continue
#         forecast["suburb"] = suburb
#         results.append(forecast)

#     result_df = pd.DataFrame(results)
#     result_df["history_json"] = result_df["history"].apply(json.dumps)
#     result_df_to_save = result_df.drop(columns=["history"])
#     result_df_to_save.to_sql("rent_forecasts", conn, if_exists="replace", index=False)
#     conn.close()

#     print(f"\nSaved {len(result_df)} suburb rent forecasts")
#     print(f"No forecast possible for {len(no_data)} suburbs: {sorted(no_data)[:20]}{'...' if len(no_data) > 20 else ''}")

#     print(f"\nTrend direction breakdown:")
#     print(result_df["trend_direction"].value_counts())

#     print(f"\nTop 10 suburbs by projected 2-year rent increase:")
#     print(result_df.sort_values("projected_change_pct", ascending=False)
#           .head(10)[["suburb", "current_rent", "projected_rent_2yr", "projected_change_pct", "credibility"]].to_string(index=False))

#     print(f"\nBottom 10 suburbs by projected 2-year change (largest falls / smallest rises):")
#     print(result_df.sort_values("projected_change_pct", ascending=True)
#           .head(10)[["suburb", "current_rent", "projected_rent_2yr", "projected_change_pct", "credibility"]].to_string(index=False))

#     print(f"\nCredibility distribution (thin-bond-count suburbs get wider margins):")
#     print(result_df["credibility"].describe())

#     print(f"\nSuburbs with lowest credibility (widest margins, least trustworthy trend):")
#     print(result_df.sort_values("credibility")
#           .head(10)[["suburb", "avg_bonds_recent", "credibility", "margin_pct"]].to_string(index=False))


# if __name__ == "__main__":
#     main()




import pandas as pd
import numpy as np
from scipy import stats
import sqlite3
import json

APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"
CORRESPONDENCE_PATH = "processed/postcode_suburb_correspondence.csv"
DB_PATH = "processed/city_soul_score.db"

RECENT_QUARTERS = 8  # 2-year trend window, empirically justified (see analyze_rent_volatility.py)
SIGNIFICANCE_P = 0.05

# Empirically derived from analyze_rent_volatility.py, 8-quarter horizon,
# full 213-postcode history (4,065 overlapping windows). NOT guessed.
CAP_LOW_PCT = -0.181
CAP_HIGH_PCT = 0.512

# Per-quarter damping applied to the naive extrapolated slope, analogous to
# crime forecasting's annual 0.75 damping factor. This is a starting
# assumption (not empirically derived like the cap above) -- the empirical
# cap is the real backstop against unrealistic projections regardless of
# this value.
QUARTERLY_DAMPING = 0.90

# Credibility shrinkage constant for the *uncertainty margin* (not the rent
# level itself -- rent levels are real, legitimate differences between
# suburbs, not noise to shrink toward a citywide average, unlike crime
# rates). Starting assumption, same k as crime's rate-shrinkage but used
# for a different purpose here; worth revisiting once results are reviewed.
CREDIBILITY_K = 50


def load_blended_suburb_series():
    rent = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="Postcode Rent")
    rent["Date"] = pd.to_datetime(rent["Date"])
    rent = rent[(rent["Dwelling Type"] == "Total") & (rent["Aggregated Dwelling Type"] == "Total")]

    correspondence = pd.read_csv(CORRESPONDENCE_PATH)

    rent_pivot = rent.pivot_table(index="Date", columns="Postcode", values="Median weekly rent")
    bonds_pivot = rent.pivot_table(index="Date", columns="Postcode", values="New Bonds Lodged No")
    quarters = sorted(rent_pivot.index)

    suburb_series = {}  # suburb -> DataFrame with columns [date, blended_rent, total_bonds]

    for suburb, group in correspondence.groupby("suburb"):
        postcodes = group["postcode"].tolist()
        weights = dict(zip(group["postcode"], group["weight"]))
        available_postcodes = [p for p in postcodes if p in rent_pivot.columns]

        if not available_postcodes:
            continue  # no rent data at all for this suburb (documented coverage gap)

        # Guard against a high-population-weight postcode that rarely reports
        # data dominating the blend on the one quarter it happens to appear
        # (confirmed real case: Belrose postcode 2085 carries 98% of the
        # population weight but data in only 1 of the last 10 quarters,
        # while postcode 2086 carries 1.6% weight but reports every quarter
        # -- without this filter, that one sparse appearance creates a
        # spurious spike that isn't real suburb-level rent volatility).
        # Only postcodes present in at least half the recent quarters are
        # eligible to contribute to the recent-window blend.
        recent_quarters_set = set(quarters[-RECENT_QUARTERS:])
        reliable_postcodes = [
            p for p in available_postcodes
            if rent_pivot[p].reindex(quarters).loc[list(recent_quarters_set)].notna().sum() >= RECENT_QUARTERS / 2
        ]
        # If the reliability filter removes everything (e.g. suburb has very
        # little recent data at all), fall back to whatever's available
        # rather than dropping the suburb entirely here -- the downstream
        # RECENT_QUARTERS history-length check will catch genuinely
        # insufficient data.
        blend_postcodes = reliable_postcodes if reliable_postcodes else available_postcodes

        rows = []
        for q in quarters:
            rent_vals = rent_pivot.loc[q, blend_postcodes]
            present = rent_vals.dropna()
            if len(present) == 0:
                continue
            # Renormalize weights among postcodes actually present this quarter
            present_weights = {p: weights[p] for p in present.index}
            weight_sum = sum(present_weights.values())
            if weight_sum == 0:
                continue
            blended_rent = sum(present[p] * present_weights[p] for p in present.index) / weight_sum

            bond_vals = bonds_pivot.loc[q, blend_postcodes].dropna()
            total_bonds = bond_vals.sum() if len(bond_vals) > 0 else 0

            rows.append({"date": q, "blended_rent": blended_rent, "total_bonds": total_bonds})

        if rows:
            suburb_series[suburb] = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)

    return suburb_series


def forecast_suburb(series_df):
    """
    series_df: DataFrame with columns [date, blended_rent, total_bonds],
    sorted chronologically. Returns a dict of forecast results, or None if
    there isn't enough recent data to forecast responsibly.
    """
    if len(series_df) < RECENT_QUARTERS:
        return None  # not enough history for a trend window at all

    recent = series_df.tail(RECENT_QUARTERS).reset_index(drop=True)
    current_rent = recent["blended_rent"].iloc[-1]
    avg_bonds = recent["total_bonds"].mean()

    x = np.arange(len(recent))
    y = recent["blended_rent"].values
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    credibility = avg_bonds / (avg_bonds + CREDIBILITY_K)

    if p_value < SIGNIFICANCE_P:
        trend_direction = "Rising" if slope > 0 else "Falling"

        # Naive extrapolation to RECENT_QUARTERS beyond the last observed point
        naive_end_value = intercept + slope * (len(recent) - 1 + RECENT_QUARTERS)
        naive_pct_change = (naive_end_value - current_rent) / current_rent

        # Apply per-quarter damping to the slope's forward contribution,
        # then cap to the empirically observed 1st/99th percentile range
        # for this horizon -- the cap is the real safety net.
        damped_pct_change = naive_pct_change * (QUARTERLY_DAMPING ** RECENT_QUARTERS)
        capped_pct_change = max(CAP_LOW_PCT, min(CAP_HIGH_PCT, damped_pct_change))
        projected_rent = current_rent * (1 + capped_pct_change)

        # Margin widens for low-credibility (thin bond count) suburbs
        base_margin_pct = abs(std_err * RECENT_QUARTERS / current_rent)
    else:
        trend_direction = "Stable"
        capped_pct_change = 0.0
        projected_rent = current_rent
        recent_std = recent["blended_rent"].std()
        base_margin_pct = (recent_std * np.sqrt(RECENT_QUARTERS)) / current_rent

    # Thin-bond-count suburbs get a wider margin (up to ~2x at credibility -> 0),
    # well-sampled suburbs (credibility -> 1) keep the base margin.
    margin_multiplier = 2 - credibility
    margin_pct = base_margin_pct * margin_multiplier

    # Cap the margin itself (not just the point estimate) -- a single
    # volatile quarter in a thin-sample suburb (e.g. Hunters Hill - Woolwich)
    # can otherwise produce a mathematically "correct" but practically
    # unusable margin (72%+ observed pre-cap). Cap width is 2x the empirical
    # cap range as a reasonable ceiling: wide enough to still signal "very
    # uncertain," bounded enough to stay meaningful for display.
    max_margin_pct = 2 * (CAP_HIGH_PCT - CAP_LOW_PCT)
    margin_pct = min(margin_pct, max_margin_pct)

    return {
        "current_rent": round(current_rent, 2),
        "projected_rent_2yr": round(projected_rent, 2),
        "projected_change_pct": round(capped_pct_change * 100, 2),
        "trend_direction": trend_direction,
        "p_value": round(p_value, 4),
        "avg_bonds_recent": round(avg_bonds, 1),
        "credibility": round(credibility, 3),
        "margin_pct": round(margin_pct * 100, 2),
        "history": [
            {"date": row["date"].strftime("%Y-%m"), "rent": round(row["blended_rent"], 2)}
            for _, row in series_df.iterrows()
        ],
    }


def main():
    print("Building population-weighted suburb rent series...")
    suburb_series = load_blended_suburb_series()
    print(f"  {len(suburb_series)} suburbs have at least some rent data")

    conn = sqlite3.connect(DB_PATH)
    valid_suburbs = set(r[0] for r in conn.execute("SELECT suburb FROM suburbs").fetchall())

    results = []
    no_data = []
    for suburb in valid_suburbs:
        series_df = suburb_series.get(suburb)
        if series_df is None:
            no_data.append(suburb)
            continue
        forecast = forecast_suburb(series_df)
        if forecast is None:
            no_data.append(suburb)
            continue
        forecast["suburb"] = suburb
        results.append(forecast)

    result_df = pd.DataFrame(results)
    result_df["history_json"] = result_df["history"].apply(json.dumps)
    result_df_to_save = result_df.drop(columns=["history"])
    result_df_to_save.to_sql("rent_forecasts", conn, if_exists="replace", index=False)
    conn.close()

    print(f"\nSaved {len(result_df)} suburb rent forecasts")
    print(f"No forecast possible for {len(no_data)} suburbs: {sorted(no_data)[:20]}{'...' if len(no_data) > 20 else ''}")

    print(f"\nTrend direction breakdown:")
    print(result_df["trend_direction"].value_counts())

    print(f"\nTop 10 suburbs by projected 2-year rent increase:")
    print(result_df.sort_values("projected_change_pct", ascending=False)
          .head(10)[["suburb", "current_rent", "projected_rent_2yr", "projected_change_pct", "credibility"]].to_string(index=False))

    print(f"\nBottom 10 suburbs by projected 2-year change (largest falls / smallest rises):")
    print(result_df.sort_values("projected_change_pct", ascending=True)
          .head(10)[["suburb", "current_rent", "projected_rent_2yr", "projected_change_pct", "credibility"]].to_string(index=False))

    print(f"\nCredibility distribution (thin-bond-count suburbs get wider margins):")
    print(result_df["credibility"].describe())

    print(f"\nSuburbs with lowest credibility (widest margins, least trustworthy trend):")
    print(result_df.sort_values("credibility")
          .head(10)[["suburb", "avg_bonds_recent", "credibility", "margin_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()