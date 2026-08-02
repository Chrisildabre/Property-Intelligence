import pandas as pd
import numpy as np
import sqlite3
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

DB_PATH = "processed/city_soul_score.db"
N_NEIGHBORS = 6

def main():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(
        "SELECT suburb, safety_score, amenity_score, green_space_score, transit_score, density_2025 FROM suburbs",
        conn
    )

    print(f"Loaded {len(df)} suburbs")

    # Log-transform density since it spans several orders of magnitude
    # (10 to 19,000+ people/km2) — without this, density would either be
    # ignored (if left small-scale) or dominate everything (if left raw).
    df["log_density"] = np.log1p(df["density_2025"])

    feature_columns = ["safety_score", "amenity_score", "green_space_score", "transit_score", "log_density"]

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(df[feature_columns])

    model = NearestNeighbors(n_neighbors=N_NEIGHBORS, metric="euclidean")
    model.fit(scaled_features)

    distances, indices = model.kneighbors(scaled_features)

    rows = []
    for i, suburb_name in enumerate(df["suburb"]):
        for rank, (neighbor_idx, dist) in enumerate(zip(indices[i][1:], distances[i][1:]), start=1):
            rows.append({
                "suburb": suburb_name,
                "similar_suburb": df.iloc[neighbor_idx]["suburb"],
                "rank": rank,
                "distance": round(float(dist), 4),
            })

    similar_df = pd.DataFrame(rows)
    similar_df.to_sql("similar_suburbs", conn, if_exists="replace", index=False)
    conn.close()

    print(f"Saved {len(similar_df)} similarity relationships to 'similar_suburbs' table")

    print("\nExample - suburbs similar to Penrith:")
    print(similar_df[similar_df["suburb"] == "Penrith"])

if __name__ == "__main__":
    main()