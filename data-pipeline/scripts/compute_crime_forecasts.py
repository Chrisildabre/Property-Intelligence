import pandas as pd
import numpy as np
import sqlite3
import json
from scipy import stats

BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"
DB_PATH = "processed/city_soul_score.db"

RECENT_TREND_MONTHS = 18
LONG_TERM_COMPARISON_YEARS = 3
FORECAST_YEARS = 5
DAMPING_FACTOR = 0.75


def build_monthly_series(matched_names, crime_df, month_columns):
    subset = crime_df[crime_df["Suburb"].isin(matched_names)]
    monthly_totals = subset[month_columns].sum(axis=0)
    monthly_totals.index = pd.to_datetime(monthly_totals.index, format="%b %Y")
    return monthly_totals.sort_index()


# def compute_yearly_projection_points(current_annual_total, slope, std_err, is_significant, forecast_years=FORECAST_YEARS):
#     """Return a list of {years_ahead, projected, low, high} for each future year, not just the final one."""
#     points = []
#     for year in range(1, forecast_years + 1):
#         if is_significant:
#             annual_slope = slope * 12
#             cumulative_damped_change = annual_slope * sum(DAMPING_FACTOR ** i for i in range(year))
#             projected = current_annual_total + cumulative_damped_change
#             margin = max(1.645 * std_err * year * 12, 0.25 * abs(cumulative_damped_change))
#         else:
#             projected = current_annual_total
#             margin = 1.645 * std_err * year if std_err else current_annual_total * 0.05 * year

#         points.append({
#             "years_ahead": year,
#             "projected": round(max(0, projected), 1),
#             "low": round(max(0, projected - margin), 1),
#             "high": round(projected + margin, 1),
#         })
#     return points

# def compute_yearly_projection_points(current_annual_total, slope, recent_std, is_significant, forecast_years=FORECAST_YEARS):
#     """Return a list of {years_ahead, projected, low, high} for each future year, not just the final one."""
#     points = []
#     for year in range(1, forecast_years + 1):
#         if is_significant:
#             annual_slope = slope * 12
#             cumulative_damped_change = annual_slope * sum(DAMPING_FACTOR ** i for i in range(year))
#             projected = current_annual_total + cumulative_damped_change
#             margin = max(1.645 * recent_std * (year ** 0.5), 0.25 * abs(cumulative_damped_change))
#         else:
#             projected = current_annual_total
#             # Uncertainty grows with sqrt(time) — standard for a series with no clear drift
#             margin = 1.645 * recent_std * (year ** 0.5)

#         points.append({
#             "years_ahead": year,
#             "projected": round(max(0, projected), 1),
#             "low": round(max(0, projected - margin), 1),
#             "high": round(projected + margin, 1),
#         })
#     return points


# MAX_DECREASE_RATIO = 0.5   # never project below 50% of current value
# MAX_INCREASE_RATIO = 2.0   # never project above 200% of current value
MAX_DECREASE_RATIO = 0.51   # empirically derived: 1st percentile of real 5-year changes = -49%
MAX_INCREASE_RATIO = 2.684  # empirically derived: 99th percentile of real 5-year changes = +168.4%

def compute_yearly_projection_points(current_annual_total, slope, recent_std, is_significant, forecast_years=FORECAST_YEARS):
    points = []
    for year in range(1, forecast_years + 1):
        if is_significant:
            annual_slope = slope * 12
            cumulative_damped_change = annual_slope * sum(DAMPING_FACTOR ** i for i in range(year))
            projected = current_annual_total + cumulative_damped_change
            margin = max(1.645 * recent_std * (year ** 0.5), 0.25 * abs(cumulative_damped_change))
        else:
            projected = current_annual_total
            margin = 1.645 * recent_std * (year ** 0.5)

        # Hard realism cap: real crime totals essentially never swing beyond
        # this range in 5 years, even during genuine sustained trends —
        # this catches cases where a steep short-term slope, even damped,
        # would otherwise still produce an implausible long-run projection.
        floor = current_annual_total * MAX_DECREASE_RATIO
        ceiling = current_annual_total * MAX_INCREASE_RATIO
        projected = min(max(projected, floor), ceiling)

        low = min(max(projected - margin, floor), ceiling)
        high = min(max(projected + margin, floor), ceiling)

        points.append({
            "years_ahead": year,
            "projected": round(projected, 1),
            "low": round(max(0, low), 1),
            "high": round(high, 1),
        })
    return points


def compute_trend_forecast(monthly_series):
    rolling_annual = monthly_series.rolling(window=12).sum().dropna()
    if len(rolling_annual) < RECENT_TREND_MONTHS:
        return None

    recent = rolling_annual.tail(RECENT_TREND_MONTHS)
    x = np.arange(len(recent))
    y = recent.values
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    current_annual_total = rolling_annual.iloc[-1]
    is_significant = p_value < 0.05

    if not is_significant:
        direction = "Stable"
    elif slope > 0:
        direction = "Increasing"
    else:
        direction = "Decreasing"

    long_term_months_ago = LONG_TERM_COMPARISON_YEARS * 12
    if len(rolling_annual) > long_term_months_ago:
        past_annual_total = rolling_annual.iloc[-long_term_months_ago]
        long_term_change_pct = ((current_annual_total - past_annual_total) / past_annual_total) * 100
    else:
        long_term_change_pct = None

    yearly_points = compute_yearly_projection_points(current_annual_total, slope, recent.std(), is_significant)

    # Keep last 5 years of history for the chart (60 monthly rolling-annual points)
    history = rolling_annual.tail(60)
    history_points = [
        {"date": date.strftime("%Y-%m"), "value": round(value, 1)}
        for date, value in history.items()
    ]

    return {
        "current_annual_total": round(current_annual_total, 1),
        "change_3yr_pct": round(long_term_change_pct, 1) if long_term_change_pct is not None else None,
        "trend_direction": direction,
        "history": history_points,
        "projection": yearly_points,
    }


def main():
    conn = sqlite3.connect(DB_PATH)
    suburbs = pd.read_sql("SELECT suburb, matched_bocsar_suburbs FROM suburbs", conn)

    print("Loading BOCSAR data...")
    crime_df = pd.read_csv(BOCSAR_CSV_PATH)
    month_columns = [c for c in crime_df.columns if c not in ["Suburb", "Offence category", "Subcategory"]]

    results = []
    skipped = []
    for i, row in suburbs.iterrows():
        if not row["matched_bocsar_suburbs"]:
            skipped.append(row["suburb"])
            continue

        matched_names = [n.strip() for n in row["matched_bocsar_suburbs"].split(",")]
        series = build_monthly_series(matched_names, crime_df, month_columns)
        forecast = compute_trend_forecast(series)

        if forecast is None:
            skipped.append(row["suburb"])
            continue

        results.append({
            "suburb": row["suburb"],
            "current_annual_total": forecast["current_annual_total"],
            "change_3yr_pct": forecast["change_3yr_pct"],
            "trend_direction": forecast["trend_direction"],
            "history_json": json.dumps(forecast["history"]),
            "projection_json": json.dumps(forecast["projection"]),
        })

        if (i + 1) % 50 == 0:
            print(f"  Processed {i + 1}/{len(suburbs)}...")

    if skipped:
        print(f"\nSkipped {len(skipped)} suburbs (no BOCSAR match or insufficient history): {skipped}")

    result_df = pd.DataFrame(results)
    result_df.to_sql("crime_forecasts", conn, if_exists="replace", index=False)
    conn.close()

    print(f"\nSaved {len(result_df)} crime forecasts")
    print("\nDirection breakdown:")
    print(result_df["trend_direction"].value_counts())


if __name__ == "__main__":
    main()