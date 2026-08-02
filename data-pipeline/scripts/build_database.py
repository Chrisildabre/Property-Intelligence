import sqlite3
import pandas as pd
import json
import os

MASTER_TABLE_PATH = "processed/master_suburb_table_v3.csv"
DISPLAY_DATA_PATH = "processed/display_data_v3.json"
SCORED_TABLE_PATH = "processed/scored_suburbs_v3.csv"
DB_PATH = "processed/city_soul_score.db"

def build_suburbs_table(conn):
    master = pd.read_csv(MASTER_TABLE_PATH)
    scores = pd.read_csv(SCORED_TABLE_PATH)

    # Merge raw data with the 4 sub-scores (not the composite, which is weight-dependent)
    score_cols = ["suburb", "safety_score", "amenity_score", "green_space_score", "transit_score"]
    merged = master.merge(scores[score_cols], on="suburb", how="inner")

    merged.to_sql("suburbs", conn, if_exists="replace", index=False)
    print(f"Loaded {len(merged)} suburbs into 'suburbs' table")

def build_poi_table(conn):
    if not os.path.exists(DISPLAY_DATA_PATH):
        print(f"Warning: {DISPLAY_DATA_PATH} not found — skipping POI table")
        return

    with open(DISPLAY_DATA_PATH) as f:
        display_data = json.load(f)

    rows = []
    for suburb, categories in display_data.items():
        for category, points in categories.items():
            for point in points:
                rows.append({
                    "suburb": suburb,
                    "category": category,
                    "name": point["name"],
                    "lat": point["lat"],
                    "lon": point["lon"],
                })

    poi_df = pd.DataFrame(rows)
    poi_df.to_sql("points_of_interest", conn, if_exists="replace", index=False)
    print(f"Loaded {len(poi_df)} points of interest into 'points_of_interest' table")

def main():
    conn = sqlite3.connect(DB_PATH)
    build_suburbs_table(conn)
    build_poi_table(conn)

    # Quick sanity check
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM suburbs")
    print(f"\nTotal suburbs in DB: {cursor.fetchone()[0]}")

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print("Tables:", [row[0] for row in cursor.fetchall()])

    conn.close()
    print(f"\nDatabase saved to {DB_PATH}")

if __name__ == "__main__":
    main()