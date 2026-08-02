from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "city_soul_score.db")

app = FastAPI(title="City Soul Score API")

# Allow the React frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your actual frontend URL later
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name, like a dict
    return conn


class WeightsInput(BaseModel):
    safety: float = Field(default=25, ge=0, le=100)
    amenity: float = Field(default=25, ge=0, le=100)
    green_space: float = Field(default=25, ge=0, le=100)
    transit: float = Field(default=25, ge=0, le=100)

    @model_validator(mode="after")
    def check_total_is_100(self):
        total = self.safety + self.amenity + self.green_space + self.transit
        if abs(total - 100) > 0.01:  # small tolerance for floating-point rounding
            raise ValueError(f"Weights must sum to exactly 100 (got {total})")
        return self


def compute_composite(row, weights: WeightsInput):
    total = weights.safety + weights.amenity + weights.green_space + weights.transit
    if total == 0:
        total = 1  # avoid divide-by-zero if someone submits all zeros
    return (
        row["safety_score"] * (weights.safety / total) +
        row["amenity_score"] * (weights.amenity / total) +
        row["green_space_score"] * (weights.green_space / total) +
        row["transit_score"] * (weights.transit / total)
    )


@app.get("/")
def root():
    return {"message": "City Soul Score API is running"}


# @app.get("/suburbs")
# def list_suburbs():
#     conn = get_db_connection()
#     rows = conn.execute("""
#         SELECT suburb, population_2025, area_km2, density_2025,
#                centroid_lat, centroid_lon,
#                safety_score, amenity_score, green_space_score, transit_score
#         FROM suburbs
#         ORDER BY suburb
#     """).fetchall()
#     conn.close()

#     default_weights = WeightsInput()
#     result = []
#     for row in rows:
#         result.append({
#             "suburb": row["suburb"],
#             "population_2025": row["population_2025"],
#             "area_km2": row["area_km2"],
#             "density_2025": row["density_2025"],
#             "centroid_lat": row["centroid_lat"],
#             "centroid_lon": row["centroid_lon"],
#             "safety_score": row["safety_score"],
#             "amenity_score": row["amenity_score"],
#             "green_space_score": row["green_space_score"],
#             "transit_score": row["transit_score"],
#             "city_soul_score": round(compute_composite(row, default_weights), 3),
#         })
#     return result


@app.get("/suburbs")
def list_suburbs():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT s.suburb, s.population_2025, s.area_km2, s.density_2025,
               s.centroid_lat, s.centroid_lon,
               s.safety_score, s.amenity_score, s.green_space_score, s.transit_score,
               c.total_commute_minutes, c.nearest_station
        FROM suburbs s
        LEFT JOIN commute_times c ON s.suburb = c.suburb
        ORDER BY s.suburb
    """).fetchall()
    conn.close()

    default_weights = WeightsInput()
    result = []
    for row in rows:
        result.append({
            "suburb": row["suburb"],
            "population_2025": row["population_2025"],
            "area_km2": row["area_km2"],
            "density_2025": row["density_2025"],
            "centroid_lat": row["centroid_lat"],
            "centroid_lon": row["centroid_lon"],
            "safety_score": row["safety_score"],
            "amenity_score": row["amenity_score"],
            "green_space_score": row["green_space_score"],
            "transit_score": row["transit_score"],
            "city_soul_score": round(compute_composite(row, default_weights), 3),
            "commute_minutes": row["total_commute_minutes"],
            "nearest_station": row["nearest_station"],
        })
    return result


# @app.get("/suburbs/{suburb_name}")
# def get_suburb_detail(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute("SELECT * FROM suburbs WHERE suburb = ?", (suburb_name,)).fetchone()

#     if row is None:
#         conn.close()
#         raise HTTPException(status_code=404, detail=f"Suburb '{suburb_name}' not found")

#     pois = conn.execute(
#         "SELECT category, name, lat, lon FROM points_of_interest WHERE suburb = ?",
#         (suburb_name,)
#     ).fetchall()
#     conn.close()

#     poi_by_category = {}
#     for poi in pois:
#         poi_by_category.setdefault(poi["category"], []).append({
#             "name": poi["name"], "lat": poi["lat"], "lon": poi["lon"]
#         })

#     default_weights = WeightsInput()
#     return {
#         **dict(row),
#         "city_soul_score": round(compute_composite(row, default_weights), 3),
#         "points_of_interest": poi_by_category,
#     }

@app.get("/suburbs/{suburb_name}")
def get_suburb_detail(suburb_name: str):
    conn = get_db_connection()
    row = conn.execute("""
        SELECT s.*, c.total_commute_minutes, c.nearest_station, c.walk_minutes, c.train_minutes_to_central
        FROM suburbs s
        LEFT JOIN commute_times c ON s.suburb = c.suburb
        WHERE s.suburb = ?
    """, (suburb_name,)).fetchone()

    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Suburb '{suburb_name}' not found")

    pois = conn.execute(
        "SELECT category, name, lat, lon FROM points_of_interest WHERE suburb = ?",
        (suburb_name,)
    ).fetchall()
    conn.close()

    poi_by_category = {}
    for poi in pois:
        poi_by_category.setdefault(poi["category"], []).append({
            "name": poi["name"], "lat": poi["lat"], "lon": poi["lon"]
        })

    default_weights = WeightsInput()
    return {
        **dict(row),
        "city_soul_score": round(compute_composite(row, default_weights), 3),
        "points_of_interest": poi_by_category,
    }


@app.post("/score/recompute")
def recompute_scores(weights: WeightsInput):
    conn = get_db_connection()
    rows = conn.execute("SELECT suburb, safety_score, amenity_score, green_space_score, transit_score FROM suburbs").fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "suburb": row["suburb"],
            "city_soul_score": round(compute_composite(row, weights), 3),
        })
    result.sort(key=lambda r: r["city_soul_score"], reverse=True)
    return result