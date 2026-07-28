import pandas as pd
from sklearn.preprocessing import MinMaxScaler

MASTER_TABLE_PATH = "processed/master_suburb_table.csv"
OUTPUT_PATH = "processed/scored_suburbs.csv"

def main():
    df = pd.read_csv(MASTER_TABLE_PATH)

    # --- Step 1: convert raw counts to per-1000-residents rates ---
    per_1000 = lambda col: (df[col] / df["population_2025"]) * 1000

    df["cafes_per_1000"] = per_1000("cafes")
    df["restaurants_per_1000"] = per_1000("restaurants")
    df["parks_per_1000"] = per_1000("parks")
    df["gyms_per_1000"] = per_1000("gyms")
    df["supermarkets_per_1000"] = per_1000("supermarkets")
    df["pharmacies_per_1000"] = per_1000("pharmacies")
    df["transit_trips_per_1000"] = per_1000("total_weekday_transit_trips")
    # crime_rate_per_1000 already exists from earlier

    # --- Step 2: min-max normalize each metric to 0-1 ---
    scaler = MinMaxScaler()

    metrics_to_normalize = [
        "crime_rate_per_1000",
        "cafes_per_1000", "restaurants_per_1000", "gyms_per_1000",
        "supermarkets_per_1000", "pharmacies_per_1000",
        "parks_per_1000",
        "transit_trips_per_1000",
    ]

    normalized = pd.DataFrame(
        scaler.fit_transform(df[metrics_to_normalize]),
        columns=[f"{m}_norm" for m in metrics_to_normalize],
        index=df.index
    )
    df = pd.concat([df, normalized], axis=1)

    # --- Step 3: invert crime (lower crime = better, so flip it) ---
    df["safety_score"] = 1 - df["crime_rate_per_1000_norm"]

    # --- Step 4: build sub-scores (average of related normalized metrics) ---
    df["amenity_score"] = df[[
        "cafes_per_1000_norm", "restaurants_per_1000_norm",
        "gyms_per_1000_norm", "supermarkets_per_1000_norm", "pharmacies_per_1000_norm"
    ]].mean(axis=1)

    df["green_space_score"] = df["parks_per_1000_norm"]
    df["transit_score"] = df["transit_trips_per_1000_norm"]

    # --- Step 5: composite score (equal weights, scaled 0-100) ---
    df["city_soul_score"] = (
        df["safety_score"] * 0.25 +
        df["amenity_score"] * 0.25 +
        df["green_space_score"] * 0.25 +
        df["transit_score"] * 0.25
    ) * 100

    # --- Output ---
    result_cols = [
        "suburb", "safety_score", "amenity_score", "green_space_score", "transit_score",
        "city_soul_score"
    ]
    result = df[result_cols].copy()
    for col in ["safety_score", "amenity_score", "green_space_score", "transit_score"]:
        result[col] = (result[col] * 100).round(1)
    result["city_soul_score"] = result["city_soul_score"].round(1)

    print("\n=== CITY SOUL SCORE RESULTS ===")
    print(result.to_string(index=False))

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nFull scored data (with all intermediate columns) saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()