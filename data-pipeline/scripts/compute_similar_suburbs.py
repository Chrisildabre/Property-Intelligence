# import pandas as pd
# import numpy as np
# import sqlite3
# from sklearn.preprocessing import StandardScaler
# from sklearn.neighbors import NearestNeighbors

# DB_PATH = "processed/city_soul_score.db"
# N_NEIGHBORS = 6

# def main():
#     conn = sqlite3.connect(DB_PATH)
#     df = pd.read_sql(
#         "SELECT suburb, safety_score, amenity_score, green_space_score, transit_score, density_2025 FROM suburbs",
#         conn
#     )

#     print(f"Loaded {len(df)} suburbs")

#     # Log-transform density since it spans several orders of magnitude
#     # (10 to 19,000+ people/km2) — without this, density would either be
#     # ignored (if left small-scale) or dominate everything (if left raw).
#     df["log_density"] = np.log1p(df["density_2025"])

#     feature_columns = ["safety_score", "amenity_score", "green_space_score", "transit_score", "log_density"]

#     scaler = StandardScaler()
#     scaled_features = scaler.fit_transform(df[feature_columns])

#     model = NearestNeighbors(n_neighbors=N_NEIGHBORS, metric="euclidean")
#     model.fit(scaled_features)

#     distances, indices = model.kneighbors(scaled_features)

#     rows = []
#     for i, suburb_name in enumerate(df["suburb"]):
#         for rank, (neighbor_idx, dist) in enumerate(zip(indices[i][1:], distances[i][1:]), start=1):
#             rows.append({
#                 "suburb": suburb_name,
#                 "similar_suburb": df.iloc[neighbor_idx]["suburb"],
#                 "rank": rank,
#                 "distance": round(float(dist), 4),
#             })

#     similar_df = pd.DataFrame(rows)
#     similar_df.to_sql("similar_suburbs", conn, if_exists="replace", index=False)
#     conn.close()

#     print(f"Saved {len(similar_df)} similarity relationships to 'similar_suburbs' table")

#     print("\nExample - suburbs similar to Penrith:")
#     print(similar_df[similar_df["suburb"] == "Penrith"])

# if __name__ == "__main__":
#     main()




import pandas as pd
import numpy as np
import sqlite3
from sklearn.preprocessing import StandardScaler

DB_PATH = "processed/city_soul_score.db"
N_NEIGHBORS = 5

# Starting-point bands, not empirically derived -- widened automatically per
# suburb if too few candidates qualify. Worth revisiting if results still feel
# off once you've spot-checked a few more suburbs.
RENT_BAND_PCT = 0.25          # +/- 25% of the suburb's own rent
RENT_BAND_MIN_DOLLARS = 100   # floor, so very cheap suburbs don't get an absurdly tight band
COMMUTE_BAND_PCT = 0.30       # +/- 30% of the suburb's own commute/walk figure
COMMUTE_BAND_MIN_MINUTES = 15 # floor, so very short commute suburbs don't get an absurdly tight band

MAX_WIDEN_ATTEMPTS = 5
WIDEN_MULTIPLIER = 1.6


def main():
    conn = sqlite3.connect(DB_PATH)

    suburbs_df = pd.read_sql(
        "SELECT suburb, safety_score, amenity_score, green_space_score, transit_score, density_2025 FROM suburbs",
        conn
    )
    rent_df = pd.read_sql("SELECT suburb, current_rent FROM rent_forecasts", conn)
    commute_df = pd.read_sql("SELECT suburb, total_commute_minutes, walk_minutes FROM commute_times", conn)
    commute_df["commute_minutes_for_matching"] = commute_df["total_commute_minutes"].fillna(
        commute_df["walk_minutes"]
    )

    df = suburbs_df.merge(rent_df, on="suburb", how="inner")
    df = df.merge(
        commute_df.dropna(subset=["commute_minutes_for_matching"])[["suburb", "commute_minutes_for_matching"]],
        on="suburb", how="inner"
    )
    df = df.rename(columns={"commute_minutes_for_matching": "commute_minutes"})
    df["log_density"] = np.log1p(df["density_2025"])
    df = df.reset_index(drop=True)

    excluded = set(suburbs_df["suburb"]) - set(df["suburb"])
    print(f"{len(df)} suburbs eligible for matching, {len(excluded)} excluded (missing rent/commute): {sorted(excluded)}")

    lifestyle_features = ["safety_score", "amenity_score", "green_space_score", "transit_score", "log_density"]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[lifestyle_features])
    scaled_df = pd.DataFrame(scaled, columns=lifestyle_features, index=df.index)

    rows = []
    widen_count = 0

    for i, target in df.iterrows():
        rent_band_width = max(target["current_rent"] * RENT_BAND_PCT, RENT_BAND_MIN_DOLLARS)
        commute_band_width = max(target["commute_minutes"] * COMMUTE_BAND_PCT, COMMUTE_BAND_MIN_MINUTES)

        candidates = pd.DataFrame()
        attempts = 0
        while len(candidates) < N_NEIGHBORS and attempts < MAX_WIDEN_ATTEMPTS:
            rent_lo, rent_hi = target["current_rent"] - rent_band_width, target["current_rent"] + rent_band_width
            commute_lo, commute_hi = target["commute_minutes"] - commute_band_width, target["commute_minutes"] + commute_band_width

            mask = (
                (df["suburb"] != target["suburb"]) &
                (df["current_rent"].between(rent_lo, rent_hi)) &
                (df["commute_minutes"].between(commute_lo, commute_hi))
            )
            candidates = df[mask]

            if len(candidates) < N_NEIGHBORS:
                rent_band_width *= WIDEN_MULTIPLIER
                commute_band_width *= WIDEN_MULTIPLIER
                attempts += 1

        if attempts > 0:
            widen_count += 1

        if len(candidates) == 0:
            continue  # genuinely no comparable suburb even after widening -- rare, but possible

        # Rank candidates by lifestyle-profile distance (5-feature scaled space)
        target_vec = scaled_df.loc[i].values
        candidate_vecs = scaled_df.loc[candidates.index].values
        distances = np.linalg.norm(candidate_vecs - target_vec, axis=1)

        ranked = candidates.copy()
        ranked["distance"] = distances
        ranked = ranked.sort_values("distance").head(N_NEIGHBORS)

        for rank, (_, cand) in enumerate(ranked.iterrows(), start=1):
            rows.append({
                "suburb": target["suburb"],
                "similar_suburb": cand["suburb"],
                "rank": rank,
                "distance": round(float(cand["distance"]), 4),
                "rent_diff_pct": round((cand["current_rent"] - target["current_rent"]) / target["current_rent"] * 100, 1),
                "commute_diff_min": round(cand["commute_minutes"] - target["commute_minutes"], 1),
            })

    similar_df = pd.DataFrame(rows)
    similar_df.to_sql("similar_suburbs", conn, if_exists="replace", index=False)
    conn.close()

    print(f"\nSaved {len(similar_df)} similarity relationships")
    print(f"{widen_count} suburbs needed a widened rent/commute band to find {N_NEIGHBORS} candidates")

    print("\nCheck - suburbs similar to Penrith:")
    print(similar_df[similar_df["suburb"] == "Penrith"].to_string(index=False))

    print("\nCheck - suburbs similar to Surry Hills:")
    print(similar_df[similar_df["suburb"] == "Surry Hills"].to_string(index=False))


if __name__ == "__main__":
    main()