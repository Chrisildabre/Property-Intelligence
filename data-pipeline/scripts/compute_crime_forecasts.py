import pandas as pd
import numpy as np
import sqlite3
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

    if is_significant:
        annual_slope = slope * 12
        cumulative_damped_change = annual_slope * sum(DAMPING_FACTOR ** i for i in range(FORECAST_YEARS))
        projected_annual_total = current_annual_total + cumulative_damped_change
        margin = max(1.645 * std_err * FORECAST_YEARS * 12, 0.25 * abs(cumulative_damped_change))
    else:
        projected_annual_total = current_annual_total
        margin = 1.645 * recent.std()

    projected_range_low = max(0, projected_annual_total - margin)
    projected_range_high = projected_annual_total + margin

    return {
        "current_annual_total": round(current_annual_total, 1),
        "change_3yr_pct": round(long_term_change_pct, 1) if long_term_change_pct is not None else None,
        "trend_direction": direction,
        "projected_5yr_total": round(projected_annual_total, 1),
        "projected_5yr_low": round(projected_range_low, 1),
        "projected_5yr_high": round(projected_range_high, 1),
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

        forecast["suburb"] = row["suburb"]
        results.append(forecast)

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