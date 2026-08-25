import pandas as pd
import numpy as np
import sqlite3

APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"
CORRESPONDENCE_PATH = "processed/postcode_suburb_correspondence.csv"
DB_PATH = "processed/city_soul_score.db"

GROWTH_HORIZON_QUARTERS = 8  # 2 years -- can switch to 20 (5yr) later; kept as one constant
RELIABILITY_MIN_FRACTION = 0.5  # postcode must report in >=50% of the recent window to count

# Confirmed real data error, not a genuine price event: postcode 2152 shows a
# single-quarter median of $17.5M vs a stable $665k-1,208k every other quarter
# (21.5x its own median, the only outlier >3x/<0.33x found across all 4,930
# Total/Total rows). Excluded explicitly rather than silently trusted.
KNOWN_BAD_ROWS = [(2152, "2019-10-01")]


def load_blended_suburb_sales():
    sales = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="Postcode Sales")
    sales["Date"] = pd.to_datetime(sales["Date"])
    sales = sales[(sales["Dwelling Type"] == "Total") & (sales["Aggregated Dwelling Type"] == "Total")]

    for postcode, date_str in KNOWN_BAD_ROWS:
        sales = sales[~((sales["Postcode"] == postcode) & (sales["Date"] == pd.Timestamp(date_str)))]

    correspondence = pd.read_csv(CORRESPONDENCE_PATH)

    price_pivot = sales.pivot_table(index="Date", columns="Postcode", values="Median Sales Price 000s")
    price_pivot = price_pivot.sort_index()
    quarters = list(price_pivot.index)
    recent_quarters = set(quarters[-GROWTH_HORIZON_QUARTERS:])

    suburb_series = {}
    for suburb, group in correspondence.groupby("suburb"):
        postcodes = group["postcode"].tolist()
        weights = dict(zip(group["postcode"], group["weight"]))
        available = [p for p in postcodes if p in price_pivot.columns]
        if not available:
            continue

        reliable = [
            p for p in available
            if price_pivot[p].reindex(quarters).loc[list(recent_quarters)].notna().sum() >= GROWTH_HORIZON_QUARTERS * RELIABILITY_MIN_FRACTION
        ]
        blend_postcodes = reliable if reliable else available

        rows = []
        for q in quarters:
            vals = price_pivot.loc[q, blend_postcodes].dropna()
            if len(vals) == 0:
                continue
            present_weights = {p: weights[p] for p in vals.index}
            weight_sum = sum(present_weights.values())
            if weight_sum == 0:
                continue
            blended = sum(vals[p] * present_weights[p] for p in vals.index) / weight_sum
            rows.append({"date": q, "price_000s": blended})

        if rows:
            suburb_series[suburb] = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)

    return suburb_series


def main():
    print("Building population-weighted suburb sale price series...")
    suburb_series = load_blended_suburb_sales()
    print(f"  {len(suburb_series)} suburbs have at least some sales data")

    conn = sqlite3.connect(DB_PATH)
    rent_df = pd.read_sql("SELECT suburb, current_rent FROM rent_forecasts", conn)
    rent_lookup = dict(zip(rent_df["suburb"], rent_df["current_rent"]))

    similar_df = pd.read_sql("SELECT suburb, similar_suburb FROM similar_suburbs", conn)
    similar_lookup = similar_df.groupby("suburb")["similar_suburb"].apply(list).to_dict()

    valid_suburbs = set(r[0] for r in conn.execute("SELECT suburb FROM suburbs").fetchall())

    # Pass 1: compute each suburb's growth trend AND current price using two
    # DIFFERENT methods, because they have different statistical needs.
    #
    # growth_pct: linear regression across the FULL recent window (same core
    # method as rent forecasting). This fixed Kingsford (postcode 2032, Sales
    # No ~30-50/quarter) -- genuine multi-quarter volatility (965, 1938,
    # 1650, 1178, 1870... all within one year) that no small endpoint
    # snapshot could reliably capture, since a regression uses every quarter
    # instead of just the ones at the edges.
    #
    # current_price_000s: 3-quarter MEDIAN of actual observed prices, NOT the
    # regression's fitted/extrapolated endpoint. Confirmed real bug: using
    # the fitted endpoint for "current price" let a noisy trend contaminate
    # the price snapshot too -- Mascot's real recent prices were a stable
    # 865-906 for 4 straight quarters, with one wild final value (398,
    # already known as small-sample noise, not a data error). The
    # regression's fitted endpoint came out at 687.7 -- dragged down by that
    # one point -- which inflated the calculated yield. A 3-quarter median of
    # the ACTUAL values correctly recovers ~890, since a median genuinely
    # discards a single outlier rather than letting it pull an extrapolation
    # off course.
    from scipy import stats as scipy_stats

    suburb_stats = {}
    for suburb, series_df in suburb_series.items():
        if len(series_df) < GROWTH_HORIZON_QUARTERS + 1:
            continue
        recent = series_df.tail(GROWTH_HORIZON_QUARTERS + 1).reset_index(drop=True)

        x = np.arange(len(recent))
        y = recent["price_000s"].values
        slope, intercept, r_value, p_value, std_err = scipy_stats.linregress(x, y)

        fitted_start = intercept
        fitted_end = intercept + slope * (len(recent) - 1)
        if fitted_start <= 0:
            continue
        growth_pct = (fitted_end - fitted_start) / fitted_start

        current_price = recent["price_000s"].iloc[-3:].median()

        suburb_stats[suburb] = {
            "current_price_000s": current_price,
            "growth_pct": growth_pct,
            "trend_r_squared": round(r_value ** 2, 3),
        }

    # Pass 2: for each suburb, compute growth lag vs its similar_suburbs peers
    # (peers with no sales data of their own are skipped, not imputed)
    results = []
    for suburb in valid_suburbs:
        stats = suburb_stats.get(suburb)
        rent = rent_lookup.get(suburb)
        if stats is None or rent is None:
            continue

        peers = similar_lookup.get(suburb, [])
        peer_growths = [suburb_stats[p]["growth_pct"] for p in peers if p in suburb_stats]

        if not peer_growths:
            continue  # no peers with usable data -- can't compute a lag, skip rather than guess

        peer_avg_growth = np.mean(peer_growths)
        growth_lag = stats["growth_pct"] - peer_avg_growth  # negative = underperformed peers

        annual_rent = rent * 52
        price_dollars = stats["current_price_000s"] * 1000
        yield_pct = (annual_rent / price_dollars) * 100 if price_dollars > 0 else None

        results.append({
            "suburb": suburb,
            "current_price_000s": round(stats["current_price_000s"], 1),
            "current_rent": rent,
            "yield_pct": round(yield_pct, 2) if yield_pct is not None else None,
            "growth_pct": round(stats["growth_pct"] * 100, 2),
            "peer_avg_growth_pct": round(peer_avg_growth * 100, 2),
            "growth_lag_pct": round(growth_lag * 100, 2),
            "trend_r_squared": stats["trend_r_squared"],
            "n_peers_used": len(peer_growths),
        })

    result_df = pd.DataFrame(results)

    # Confidence-weight growth_lag by the suburb's own trend fit quality
    # before ranking. Raw growth_lag_pct is still shown as-is for
    # transparency -- only the RANKING input is discounted, not the
    # displayed number. Rationale: a suburb whose apparent price decline vs
    # peers comes from a strong, well-fit trend (high r_squared) is a
    # stronger "genuinely underpriced" signal than one where the same
    # decline is mostly small-sample noise (e.g. Kingsford/Warwick Farm-style
    # thin sales volume, r_squared near 0) -- without this, a suburb could
    # rank as "highly undervalued" partly because its data happens to be
    # noisy, not because it's genuinely lagging.
    result_df["confidence_weighted_growth_lag"] = result_df["growth_lag_pct"] * result_df["trend_r_squared"]

    # Combine via percentile rank, not raw weighted sum -- yield (%) and
    # growth lag (percentage points) aren't naturally comparable magnitudes,
    # so blending raw values would let whichever has the larger numeric range
    # dominate arbitrarily.
    result_df["yield_percentile"] = result_df["yield_pct"].rank(pct=True)
    result_df["catchup_percentile"] = (-result_df["confidence_weighted_growth_lag"]).rank(pct=True)  # more negative lag = more catch-up potential = higher percentile
    result_df["undervalued_score"] = (result_df["yield_percentile"] + result_df["catchup_percentile"]) / 2

    result_df = result_df.sort_values("undervalued_score", ascending=False).reset_index(drop=True)

    result_df.to_sql("undervalued_suburbs", conn, if_exists="replace", index=False)
    conn.close()

    excluded = valid_suburbs - set(result_df["suburb"])
    print(f"\nSaved {len(result_df)} suburbs with an undervalued score")
    print(f"{len(excluded)} suburbs excluded (missing sales, rent, or usable peer data)")

    print(f"\nTop 15 most 'undervalued' suburbs:")
    print(result_df.head(15)[["suburb", "current_price_000s", "yield_pct", "growth_pct", "peer_avg_growth_pct", "growth_lag_pct", "trend_r_squared", "confidence_weighted_growth_lag", "undervalued_score"]].to_string(index=False))

    print(f"\nBottom 10 (most 'overvalued' by this metric):")
    print(result_df.tail(10)[["suburb", "current_price_000s", "yield_pct", "growth_pct", "peer_avg_growth_pct", "growth_lag_pct", "trend_r_squared", "confidence_weighted_growth_lag", "undervalued_score"]].to_string(index=False))

    print(f"\nLowest trend_r_squared in the top 15 (weakest-fitting trends -- treat with more caution):")
    print(result_df.head(15).sort_values("trend_r_squared")[["suburb", "trend_r_squared"]].to_string(index=False))

    print(f"\nYield distribution (sanity check -- is this just surfacing the cheapest suburbs?):")
    print(result_df[["current_price_000s", "yield_pct"]].describe())


if __name__ == "__main__":
    main()