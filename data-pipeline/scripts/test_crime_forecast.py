import pandas as pd
import numpy as np
import sqlite3
from scipy import stats

BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"
DB_PATH = "processed/city_soul_score.db"

TREND_WINDOW_YEARS = 4  # how much recent history to base the trend on
RECENT_TREND_MONTHS = 18  # captures current momentum, avoids blending old + new regimes
LONG_TERM_COMPARISON_YEARS = 3
FORECAST_YEARS = 5

def get_matched_bocsar_names(suburb_label):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT matched_bocsar_suburbs FROM suburbs WHERE suburb = ?", (suburb_label,)).fetchone()
    conn.close()
    if row is None:
        return []
    return [name.strip() for name in row[0].split(",")]

def build_monthly_series(suburb_label):
    matched_names = get_matched_bocsar_names(suburb_label)
    df = pd.read_csv(BOCSAR_CSV_PATH)
    subset = df[df["Suburb"].isin(matched_names)]
    month_columns = [c for c in df.columns if c not in ["Suburb", "Offence category", "Subcategory"]]
    monthly_totals = subset[month_columns].sum(axis=0)
    monthly_totals.index = pd.to_datetime(monthly_totals.index, format="%b %Y")
    return monthly_totals.sort_index()

DAMPING_FACTOR = 0.75  # each subsequent year, the trend's effect shrinks by this much

def compute_trend_forecast(monthly_series):
    rolling_annual = monthly_series.rolling(window=12).sum().dropna()

    recent = rolling_annual.tail(RECENT_TREND_MONTHS)
    x = np.arange(len(recent))
    y = recent.values
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    current_annual_total = rolling_annual.iloc[-1]
    is_significant = p_value < 0.05

    if not is_significant:
        direction = "No clear recent trend (stable)"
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
        # Damped trend: the yearly rate of change shrinks geometrically each
        # subsequent year, instead of assuming the same growth continues
        # unabated for 5 straight years (which is rarely realistic).
        annual_slope = slope * 12
        cumulative_damped_change = annual_slope * sum(DAMPING_FACTOR ** i for i in range(FORECAST_YEARS))
        projected_annual_total = current_annual_total + cumulative_damped_change

        # Widen uncertainty to reflect real structural risk of assuming a
        # short-window trend persists — not just the regression's own std error
        margin = max(1.645 * std_err * FORECAST_YEARS * 12, 0.25 * abs(cumulative_damped_change))
    else:
        projected_annual_total = current_annual_total
        margin = 1.645 * recent.std()

    projected_range_low = max(0, round(projected_annual_total - margin, 1))
    projected_range_high = round(projected_annual_total + margin, 1)

    return {
        "current_annual_total": round(current_annual_total, 1),
        f"change_over_last_{LONG_TERM_COMPARISON_YEARS}yr_pct": round(long_term_change_pct, 1) if long_term_change_pct else None,
        "recent_trend_direction": direction,
        "recent_trend_window_months": RECENT_TREND_MONTHS,
        "projected_annual_total_5yr": round(projected_annual_total, 1),
        "projected_range_low": projected_range_low,
        "projected_range_high": projected_range_high,
        "note": "5-year projection uses a damped trend (assumes the recent rate of change gradually moderates, not continues unabated); wide range reflects genuine long-range uncertainty.",
    }

def main():
    series = build_monthly_series("Newtown")
    result = compute_trend_forecast(series)
    print("Newtown crime forecast:")
    for k, v in result.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()