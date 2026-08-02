import pandas as pd

MASTER_TABLE_PATH = "processed/master_suburb_table_v3.csv"
OUTPUT_PATH = "processed/scored_suburbs_v3.csv"

# --- Sydney-wide reference values (computed once, from sydney_reference_*.py scripts) ---
SYDNEY_POPULATION = 5_638_830

SYDNEY_RAW_COUNTS = {
    "cafes": 3220,
    "restaurants": 3871,
    "parks": 7541,
    "gyms": 496,
    "supermarkets": 948,
    "pharmacies": 608,
}

SYDNEY_CRIME_RATE_PER_1000 = 55.11
SYDNEY_TRANSIT_TRIPS_PER_1000 = 379.72

# Convert Sydney raw counts to per-1000 reference rates
SYDNEY_REFERENCE_RATES = {
    f"{category}_per_1000": (count / SYDNEY_POPULATION) * 1000
    for category, count in SYDNEY_RAW_COUNTS.items()
}
SYDNEY_REFERENCE_RATES["crime_rate_per_1000"] = SYDNEY_CRIME_RATE_PER_1000
SYDNEY_REFERENCE_RATES["transit_trips_per_1000"] = SYDNEY_TRANSIT_TRIPS_PER_1000


# def ratio_score(suburb_rate, sydney_rate, invert=False):
#     """
#     score = 50 at exactly the Sydney average, capped at 100.
#     invert=True for metrics where LOWER is better (e.g. crime).
#     """
#     if sydney_rate == 0:
#         return 50.0  # avoid divide-by-zero; treat as neutral
#     if invert:
#         ratio = sydney_rate / suburb_rate if suburb_rate > 0 else 2.0  # 0 crime = best possible
#     else:
#         ratio = suburb_rate / sydney_rate
#     return min(100.0, ratio * 50)

# def ratio_score(suburb_rate, sydney_rate, invert=False):
#     """
#     Index-style score: 100 = exactly the Sydney average, no cap.
#     invert=True for metrics where LOWER is better (e.g. crime).
#     """
#     if sydney_rate == 0:
#         return 100.0  # avoid divide-by-zero; treat as neutral/average
#     if invert:
#         ratio = sydney_rate / suburb_rate if suburb_rate > 0 else 2.0
#     else:
#         ratio = suburb_rate / sydney_rate
#     return ratio * 100

CREDIBILITY_K = 50  # tuning constant: incidents needed to mostly trust a suburb's own rate

def get_stabilized_crime_rate(incidents, population, sydney_rate):
    """
    Shrinkage/credibility-weighted crime rate: suburbs with few recorded
    incidents get pulled toward the Sydney average (their raw rate is
    statistically unreliable); suburbs with many incidents keep their
    own real rate almost unchanged.
    """
    if population == 0:
        return sydney_rate
    raw_rate = (incidents / population) * 1000
    credibility = incidents / (incidents + CREDIBILITY_K)
    return credibility * raw_rate + (1 - credibility) * sydney_rate

def ratio_score(suburb_rate, sydney_rate, invert=False):
    """
    Plain ratio: 1.0 = exactly the Sydney average.
    invert=True for metrics where LOWER is better (e.g. crime).
    """
    if sydney_rate == 0:
        return 1.0  # avoid divide-by-zero; treat as neutral/average
    if invert:
        ratio = sydney_rate / suburb_rate if suburb_rate > 0 else 2.0
    else:
        ratio = suburb_rate / sydney_rate
    return ratio


DEFAULT_WEIGHTS = {
    "safety": 25,
    "amenity": 25,
    "green_space": 25,
    "transit": 25,
}

def compute_composite_score(row, weights=DEFAULT_WEIGHTS):
    """
    Compute the weighted composite score from the 4 sub-scores.
    `weights` is a dict of {category: 1-100}, representing a slider value;
    normalized internally so they always sum to 1.0 regardless of input scale.
    """
    total_weight = sum(weights.values())
    normalized_weights = {k: v / total_weight for k, v in weights.items()}

    return (
        row["safety_score"] * normalized_weights["safety"] +
        row["amenity_score"] * normalized_weights["amenity"] +
        row["green_space_score"] * normalized_weights["green_space"] +
        row["transit_score"] * normalized_weights["transit"]
    )


def main():
    df = pd.read_csv(MASTER_TABLE_PATH)

    # Exclude non-residential/negligible-population SA2s from scoring
    # (parks, industrial zones, airports, cemeteries, etc. — not real
    # "suburbs" someone would search for livability info about)
    before_count = len(df)
    excluded = df[df["population_2025"] < 1000]
    df = df[df["population_2025"] >= 1000].copy()
    print(f"Excluded {before_count - len(df)} non-residential/negligible-population suburbs from scoring:")
    print(excluded[["suburb", "population_2025"]].to_string(index=False))
    print()

    # --- Step 1: convert raw counts to per-1000-residents rates ---
    per_1000 = lambda col: (df[col] / df["population_2025"]) * 1000

    df["cafes_per_1000"] = per_1000("cafes")
    df["restaurants_per_1000"] = per_1000("restaurants")
    df["parks_per_1000"] = per_1000("parks")
    df["gyms_per_1000"] = per_1000("gyms")
    df["supermarkets_per_1000"] = per_1000("supermarkets")
    df["pharmacies_per_1000"] = per_1000("pharmacies")
    df["transit_trips_per_1000"] = per_1000("total_weekday_transit_trips")
    # crime_rate_per_1000 already exists in master table

    # --- Step 2: score each metric against the FIXED Sydney reference ---
    # df["safety_score"] = df["crime_rate_per_1000"].apply(
    #     lambda r: ratio_score(r, SYDNEY_REFERENCE_RATES["crime_rate_per_1000"], invert=True)
    # )

    df["crime_rate_per_1000_stabilized"] = df.apply(
        lambda row: get_stabilized_crime_rate(
            row["crime_incidents_12mo"], row["population_2025"], SYDNEY_CRIME_RATE_PER_1000
        ),
        axis=1
    )

    df["safety_score"] = df["crime_rate_per_1000_stabilized"].apply(
        lambda r: ratio_score(r, SYDNEY_REFERENCE_RATES["crime_rate_per_1000"], invert=True)
    )

    amenity_metrics = ["cafes_per_1000", "restaurants_per_1000", "gyms_per_1000",
                        "supermarkets_per_1000", "pharmacies_per_1000"]
    for metric in amenity_metrics:
        df[f"{metric}_score"] = df[metric].apply(
            lambda r, m=metric: ratio_score(r, SYDNEY_REFERENCE_RATES[m])
        )
    df["amenity_score"] = df[[f"{m}_score" for m in amenity_metrics]].mean(axis=1)

    df["green_space_score"] = df["parks_per_1000"].apply(
        lambda r: ratio_score(r, SYDNEY_REFERENCE_RATES["parks_per_1000"])
    )

    df["transit_score"] = df["transit_trips_per_1000"].apply(
        lambda r: ratio_score(r, SYDNEY_REFERENCE_RATES["transit_trips_per_1000"])
    )

    # --- Step 3: composite score (equal weights) ---
    # df["city_soul_score"] = (
    #     df["safety_score"] * 0.25 +
    #     df["amenity_score"] * 0.25 +
    #     df["green_space_score"] * 0.25 +
    #     df["transit_score"] * 0.25
    # )

    df["city_soul_score"] = df.apply(compute_composite_score, axis=1)

    # --- Output ---
    result_cols = ["suburb", "safety_score", "amenity_score", "green_space_score",
                   "transit_score", "city_soul_score"]
    # result_cols = ["sa2_name", "safety_score", "amenity_score", "green_space_score",
    #                "transit_score", "city_soul_score"]
    result = df[result_cols].copy()
    for col in result_cols[1:]:
        result[col] = result[col].round(2)

    print("\n=== CITY SOUL SCORE RESULTS (Sydney-referenced) ===")
    print(result.to_string(index=False))

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nFull scored data saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()