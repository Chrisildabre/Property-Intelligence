# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field, model_validator
# import sqlite3
# import os

# DB_PATH = os.path.join(os.path.dirname(__file__), "data", "city_soul_score.db")

# app = FastAPI(title="City Soul Score API")

# # Allow the React frontend (running on a different port) to call this API
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # tighten this to your actual frontend URL later
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# def get_db_connection():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row  # lets us access columns by name, like a dict
#     return conn


# class WeightsInput(BaseModel):
#     safety: float = Field(default=25, ge=0, le=100)
#     amenity: float = Field(default=25, ge=0, le=100)
#     green_space: float = Field(default=25, ge=0, le=100)
#     transit: float = Field(default=25, ge=0, le=100)

#     @model_validator(mode="after")
#     def check_total_is_100(self):
#         total = self.safety + self.amenity + self.green_space + self.transit
#         if abs(total - 100) > 0.01:  # small tolerance for floating-point rounding
#             raise ValueError(f"Weights must sum to exactly 100 (got {total})")
#         return self


# def compute_composite(row, weights: WeightsInput):
#     total = weights.safety + weights.amenity + weights.green_space + weights.transit
#     if total == 0:
#         total = 1  # avoid divide-by-zero if someone submits all zeros
#     return (
#         row["safety_score"] * (weights.safety / total) +
#         row["amenity_score"] * (weights.amenity / total) +
#         row["green_space_score"] * (weights.green_space / total) +
#         row["transit_score"] * (weights.transit / total)
#     )


# @app.get("/")
# def root():
#     return {"message": "City Soul Score API is running"}


# # @app.get("/suburbs")
# # def list_suburbs():
# #     conn = get_db_connection()
# #     rows = conn.execute("""
# #         SELECT suburb, population_2025, area_km2, density_2025,
# #                centroid_lat, centroid_lon,
# #                safety_score, amenity_score, green_space_score, transit_score
# #         FROM suburbs
# #         ORDER BY suburb
# #     """).fetchall()
# #     conn.close()

# #     default_weights = WeightsInput()
# #     result = []
# #     for row in rows:
# #         result.append({
# #             "suburb": row["suburb"],
# #             "population_2025": row["population_2025"],
# #             "area_km2": row["area_km2"],
# #             "density_2025": row["density_2025"],
# #             "centroid_lat": row["centroid_lat"],
# #             "centroid_lon": row["centroid_lon"],
# #             "safety_score": row["safety_score"],
# #             "amenity_score": row["amenity_score"],
# #             "green_space_score": row["green_space_score"],
# #             "transit_score": row["transit_score"],
# #             "city_soul_score": round(compute_composite(row, default_weights), 3),
# #         })
# #     return result


# @app.get("/suburbs")
# def list_suburbs():
#     conn = get_db_connection()
#     rows = conn.execute("""
#         SELECT s.suburb, s.population_2025, s.area_km2, s.density_2025,
#                s.centroid_lat, s.centroid_lon,
#                s.safety_score, s.amenity_score, s.green_space_score, s.transit_score,
#                c.total_commute_minutes, c.nearest_station
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         ORDER BY s.suburb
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
#             "commute_minutes": row["total_commute_minutes"],
#             "nearest_station": row["nearest_station"],
#         })
#     return result


# # @app.get("/suburbs/{suburb_name}")
# # def get_suburb_detail(suburb_name: str):
# #     conn = get_db_connection()
# #     row = conn.execute("SELECT * FROM suburbs WHERE suburb = ?", (suburb_name,)).fetchone()

# #     if row is None:
# #         conn.close()
# #         raise HTTPException(status_code=404, detail=f"Suburb '{suburb_name}' not found")

# #     pois = conn.execute(
# #         "SELECT category, name, lat, lon FROM points_of_interest WHERE suburb = ?",
# #         (suburb_name,)
# #     ).fetchall()
# #     conn.close()

# #     poi_by_category = {}
# #     for poi in pois:
# #         poi_by_category.setdefault(poi["category"], []).append({
# #             "name": poi["name"], "lat": poi["lat"], "lon": poi["lon"]
# #         })

# #     default_weights = WeightsInput()
# #     return {
# #         **dict(row),
# #         "city_soul_score": round(compute_composite(row, default_weights), 3),
# #         "points_of_interest": poi_by_category,
# #     }

# @app.get("/suburbs/{suburb_name}")
# def get_suburb_detail(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute("""
#         SELECT s.*, c.total_commute_minutes, c.nearest_station, c.walk_minutes, c.train_minutes_to_central
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         WHERE s.suburb = ?
#     """, (suburb_name,)).fetchone()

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


# @app.post("/score/recompute")
# def recompute_scores(weights: WeightsInput):
#     conn = get_db_connection()
#     rows = conn.execute("SELECT suburb, safety_score, amenity_score, green_space_score, transit_score FROM suburbs").fetchall()
#     conn.close()

#     result = []
#     for row in rows:
#         result.append({
#             "suburb": row["suburb"],
#             "city_soul_score": round(compute_composite(row, weights), 3),
#         })
#     result.sort(key=lambda r: r["city_soul_score"], reverse=True)
#     return result

# import json

# @app.get("/suburbs/{suburb_name}/crime-forecast")
# def get_crime_forecast(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute(
#         "SELECT current_annual_total, change_3yr_pct, trend_direction, history_json, projection_json FROM crime_forecasts WHERE suburb = ?",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         raise HTTPException(status_code=404, detail=f"No crime forecast available for '{suburb_name}'")

#     return {
#         "suburb": suburb_name,
#         "current_annual_total": row["current_annual_total"],
#         "change_3yr_pct": row["change_3yr_pct"],
#         "trend_direction": row["trend_direction"],
#         "history": json.loads(row["history_json"]),
#         "projection": json.loads(row["projection_json"]),
#     }





# PART 2

# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field, model_validator
# import sqlite3
# import os
# import json

# DB_PATH = os.path.join(os.path.dirname(__file__), "data", "city_soul_score.db")

# app = FastAPI(title="City Soul Score API")

# # Allow the React frontend (running on a different port) to call this API
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # tighten this to your actual frontend URL later
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# def get_db_connection():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row  # lets us access columns by name, like a dict
#     return conn


# class WeightsInput(BaseModel):
#     safety: float = Field(default=25, ge=0, le=100)
#     amenity: float = Field(default=25, ge=0, le=100)
#     green_space: float = Field(default=25, ge=0, le=100)
#     transit: float = Field(default=25, ge=0, le=100)

#     @model_validator(mode="after")
#     def check_total_is_100(self):
#         total = self.safety + self.amenity + self.green_space + self.transit
#         if abs(total - 100) > 0.01:  # small tolerance for floating-point rounding
#             raise ValueError(f"Weights must sum to exactly 100 (got {total})")
#         return self


# def compute_composite(row, weights: WeightsInput):
#     total = weights.safety + weights.amenity + weights.green_space + weights.transit
#     if total == 0:
#         total = 1  # avoid divide-by-zero if someone submits all zeros
#     return (
#         row["safety_score"] * (weights.safety / total) +
#         row["amenity_score"] * (weights.amenity / total) +
#         row["green_space_score"] * (weights.green_space / total) +
#         row["transit_score"] * (weights.transit / total)
#     )


# @app.get("/")
# def root():
#     return {"message": "City Soul Score API is running"}


# @app.get("/suburbs")
# def list_suburbs():
#     conn = get_db_connection()
#     rows = conn.execute("""
#         SELECT s.suburb, s.population_2025, s.area_km2, s.density_2025,
#                s.centroid_lat, s.centroid_lon,
#                s.safety_score, s.amenity_score, s.green_space_score, s.transit_score,
#                c.total_commute_minutes, c.nearest_station
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         ORDER BY s.suburb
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
#             "commute_minutes": row["total_commute_minutes"],
#             "nearest_station": row["nearest_station"],
#         })
#     return result


# @app.get("/suburbs/{suburb_name}")
# def get_suburb_detail(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute("""
#         SELECT s.*, c.total_commute_minutes, c.nearest_station, c.walk_minutes, c.train_minutes_to_central
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         WHERE s.suburb = ?
#     """, (suburb_name,)).fetchone()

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


# @app.post("/score/recompute")
# def recompute_scores(weights: WeightsInput):
#     conn = get_db_connection()
#     rows = conn.execute("SELECT suburb, safety_score, amenity_score, green_space_score, transit_score FROM suburbs").fetchall()
#     conn.close()

#     result = []
#     for row in rows:
#         result.append({
#             "suburb": row["suburb"],
#             "city_soul_score": round(compute_composite(row, weights), 3),
#         })
#     result.sort(key=lambda r: r["city_soul_score"], reverse=True)
#     return result


# @app.get("/suburbs/{suburb_name}/crime-forecast")
# def get_crime_forecast(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute(
#         "SELECT current_annual_total, change_3yr_pct, trend_direction, history_json, projection_json FROM crime_forecasts WHERE suburb = ?",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         raise HTTPException(status_code=404, detail=f"No crime forecast available for '{suburb_name}'")

#     return {
#         "suburb": suburb_name,
#         "current_annual_total": row["current_annual_total"],
#         "change_3yr_pct": row["change_3yr_pct"],
#         "trend_direction": row["trend_direction"],
#         "history": json.loads(row["history_json"]),
#         "projection": json.loads(row["projection_json"]),
#     }


# @app.get("/suburbs/{suburb_name}/development-approvals")
# def get_development_approvals(suburb_name: str):
#     """
#     Display-only 'growth signal' — NOT part of the composite city_soul_score.
#     Development approval volume can read as positive (growth, future amenity,
#     rising demand) or negative (construction disruption, oversupply risk), so
#     it is intentionally never folded into a single score. See docs/data_notes.md
#     for the Central Coast coverage gap and single-project volatility caveats.
#     """
#     conn = get_db_connection()
#     row = conn.execute(
#         """SELECT total_dwellings_approved_12mo, low_density_count, medium_density_count,
#                   high_density_count, population_2025, data_window_end,
#                   dwellings_per_1000_pop, approval_ratio_vs_sydney
#            FROM development_approvals WHERE suburb = ?""",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         # Suburb exists but has no approvals data (e.g. Central Coast gap) —
#         # this is a legitimate "no data" state, not a 404. The frontend should
#         # render an explicit "no data available" message rather than treating
#         # this suburb as having zero development activity.
#         return {
#             "suburb": suburb_name,
#             "has_data": False,
#             "total_dwellings_approved_12mo": None,
#             "low_density_count": None,
#             "medium_density_count": None,
#             "high_density_count": None,
#             "data_window_end": None,
#             "dwellings_per_1000_pop": None,
#             "approval_ratio_vs_sydney": None,
#         }

#     return {
#         "suburb": suburb_name,
#         "has_data": True,
#         "total_dwellings_approved_12mo": row["total_dwellings_approved_12mo"],
#         "low_density_count": row["low_density_count"],
#         "medium_density_count": row["medium_density_count"],
#         "high_density_count": row["high_density_count"],
#         "data_window_end": row["data_window_end"],
#         "dwellings_per_1000_pop": round(row["dwellings_per_1000_pop"], 3) if row["dwellings_per_1000_pop"] is not None else None,
#         "approval_ratio_vs_sydney": row["approval_ratio_vs_sydney"],
#     }


# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field, model_validator
# import sqlite3
# import os
# import json

# DB_PATH = os.path.join(os.path.dirname(__file__), "data", "city_soul_score.db")

# app = FastAPI(title="City Soul Score API")

# # Allow the React frontend (running on a different port) to call this API
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # tighten this to your actual frontend URL later
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# def get_db_connection():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row  # lets us access columns by name, like a dict
#     return conn


# class WeightsInput(BaseModel):
#     safety: float = Field(default=25, ge=0, le=100)
#     amenity: float = Field(default=25, ge=0, le=100)
#     green_space: float = Field(default=25, ge=0, le=100)
#     transit: float = Field(default=25, ge=0, le=100)

#     @model_validator(mode="after")
#     def check_total_is_100(self):
#         total = self.safety + self.amenity + self.green_space + self.transit
#         if abs(total - 100) > 0.01:  # small tolerance for floating-point rounding
#             raise ValueError(f"Weights must sum to exactly 100 (got {total})")
#         return self


# def compute_composite(row, weights: WeightsInput):
#     total = weights.safety + weights.amenity + weights.green_space + weights.transit
#     if total == 0:
#         total = 1  # avoid divide-by-zero if someone submits all zeros
#     return (
#         row["safety_score"] * (weights.safety / total) +
#         row["amenity_score"] * (weights.amenity / total) +
#         row["green_space_score"] * (weights.green_space / total) +
#         row["transit_score"] * (weights.transit / total)
#     )


# @app.get("/")
# def root():
#     return {"message": "City Soul Score API is running"}


# @app.get("/suburbs")
# def list_suburbs():
#     conn = get_db_connection()
#     rows = conn.execute("""
#         SELECT s.suburb, s.population_2025, s.area_km2, s.density_2025,
#                s.centroid_lat, s.centroid_lon,
#                s.safety_score, s.amenity_score, s.green_space_score, s.transit_score,
#                c.total_commute_minutes, c.nearest_station
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         ORDER BY s.suburb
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
#             "commute_minutes": row["total_commute_minutes"],
#             "nearest_station": row["nearest_station"],
#         })
#     return result


# @app.get("/suburbs/{suburb_name}")
# def get_suburb_detail(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute("""
#         SELECT s.*, c.total_commute_minutes, c.nearest_station, c.walk_minutes, c.train_minutes_to_central
#         FROM suburbs s
#         LEFT JOIN commute_times c ON s.suburb = c.suburb
#         WHERE s.suburb = ?
#     """, (suburb_name,)).fetchone()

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


# @app.post("/score/recompute")
# def recompute_scores(weights: WeightsInput):
#     conn = get_db_connection()
#     rows = conn.execute("SELECT suburb, safety_score, amenity_score, green_space_score, transit_score FROM suburbs").fetchall()
#     conn.close()

#     result = []
#     for row in rows:
#         result.append({
#             "suburb": row["suburb"],
#             "city_soul_score": round(compute_composite(row, weights), 3),
#         })
#     result.sort(key=lambda r: r["city_soul_score"], reverse=True)
#     return result


# @app.get("/suburbs/{suburb_name}/crime-forecast")
# def get_crime_forecast(suburb_name: str):
#     conn = get_db_connection()
#     row = conn.execute(
#         "SELECT current_annual_total, change_3yr_pct, trend_direction, history_json, projection_json FROM crime_forecasts WHERE suburb = ?",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         raise HTTPException(status_code=404, detail=f"No crime forecast available for '{suburb_name}'")

#     return {
#         "suburb": suburb_name,
#         "current_annual_total": row["current_annual_total"],
#         "change_3yr_pct": row["change_3yr_pct"],
#         "trend_direction": row["trend_direction"],
#         "history": json.loads(row["history_json"]),
#         "projection": json.loads(row["projection_json"]),
#     }


# @app.get("/suburbs/{suburb_name}/development-approvals")
# def get_development_approvals(suburb_name: str):
#     """
#     Display-only 'growth signal' — NOT part of the composite city_soul_score.
#     Development approval volume can read as positive (growth, future amenity,
#     rising demand) or negative (construction disruption, oversupply risk), so
#     it is intentionally never folded into a single score. See docs/data_notes.md
#     for the Central Coast coverage gap and single-project volatility caveats.
#     """
#     conn = get_db_connection()
#     row = conn.execute(
#         """SELECT total_dwellings_approved_12mo, low_density_count, medium_density_count,
#                   high_density_count, population_2025, data_window_end,
#                   dwellings_per_1000_pop, approval_ratio_vs_sydney
#            FROM development_approvals WHERE suburb = ?""",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         # Suburb exists but has no approvals data (e.g. Central Coast gap) —
#         # this is a legitimate "no data" state, not a 404. The frontend should
#         # render an explicit "no data available" message rather than treating
#         # this suburb as having zero development activity.
#         return {
#             "suburb": suburb_name,
#             "has_data": False,
#             "total_dwellings_approved_12mo": None,
#             "low_density_count": None,
#             "medium_density_count": None,
#             "high_density_count": None,
#             "data_window_end": None,
#             "dwellings_per_1000_pop": None,
#             "approval_ratio_vs_sydney": None,
#         }

#     return {
#         "suburb": suburb_name,
#         "has_data": True,
#         "total_dwellings_approved_12mo": row["total_dwellings_approved_12mo"],
#         "low_density_count": row["low_density_count"],
#         "medium_density_count": row["medium_density_count"],
#         "high_density_count": row["high_density_count"],
#         "data_window_end": row["data_window_end"],
#         "dwellings_per_1000_pop": round(row["dwellings_per_1000_pop"], 3) if row["dwellings_per_1000_pop"] is not None else None,
#         "approval_ratio_vs_sydney": row["approval_ratio_vs_sydney"],
#     }


# @app.get("/suburbs/{suburb_name}/rent-forecast")
# def get_rent_forecast(suburb_name: str):
#     """
#     Display-only growth/affordability signal — NOT part of the composite
#     city_soul_score. Forecast horizon is 2 years, not 5 like crime forecasting:
#     with only ~7 years of rent history, every possible 5-year window would
#     span the same 2020-2024 COVID crash-and-recovery cycle, so a 5-year
#     projection would encode one macro event as if it were normal long-run
#     volatility. See docs/data_notes.md for the full methodology, the
#     population-weighted postcode blending approach, and validated limitations.

#     Reshapes history/projection into the same {date, value} / {years_ahead,
#     projected, low, high} format CrimeForecastChart already expects, so the
#     same chart component can render both.
#     """
#     conn = get_db_connection()
#     row = conn.execute(
#         """SELECT current_rent, projected_rent_2yr, projected_change_pct, trend_direction,
#                   p_value, avg_bonds_recent, credibility, margin_pct, history_json
#            FROM rent_forecasts WHERE suburb = ?""",
#         (suburb_name,)
#     ).fetchone()
#     conn.close()

#     if row is None:
#         # Suburb has no rent forecast (documented Postcode Rent coverage gap,
#         # e.g. Central Coast + a few Blue Mountains/fringe suburbs) — legitimate
#         # no-data state, not a 404.
#         return {
#             "suburb": suburb_name,
#             "has_data": False,
#             "current_rent": None,
#             "projected_rent_2yr": None,
#             "projected_change_pct": None,
#             "trend_direction": None,
#             "credibility": None,
#             "margin_pct": None,
#             "history": [],
#             "projection": [],
#         }

#     history_raw = json.loads(row["history_json"])
#     history = [{"date": h["date"], "value": h["rent"]} for h in history_raw]

#     # Margin band is a fraction of current_rent (how it was computed), applied
#     # around the projected point for display.
#     margin_dollars = (row["margin_pct"] / 100) * row["current_rent"]
#     projection = [{
#         "years_ahead": 2,
#         "projected": row["projected_rent_2yr"],
#         "low": round(row["projected_rent_2yr"] - margin_dollars, 2),
#         "high": round(row["projected_rent_2yr"] + margin_dollars, 2),
#     }]

#     return {
#         "suburb": suburb_name,
#         "has_data": True,
#         "current_rent": row["current_rent"],
#         "projected_rent_2yr": row["projected_rent_2yr"],
#         "projected_change_pct": row["projected_change_pct"],
#         "trend_direction": row["trend_direction"],
#         "credibility": row["credibility"],
#         "margin_pct": row["margin_pct"],
#         "history": history,
#         "projection": projection,
#     }


# # @app.get("/suburbs/{suburb_name}/similar-suburbs")
# # def get_similar_suburbs(suburb_name: str):
# #     """
# #     k-NN similarity (StandardScaler + NearestNeighbors on the 4 sub-scores +
# #     log-density). Honest caveat, surfaced in the UI not just docs: this finds
# #     suburbs with a similar STATISTICAL PROFILE, not similar CHARACTER — e.g.
# #     a low-density outer suburb can match a low-density wealthy suburb for
# #     entirely opposite reasons. Distance is a raw k-NN distance (lower = more
# #     similar), not normalized to a 0-100 scale.
# #     """
# #     conn = get_db_connection()
# #     rows = conn.execute(
# #         """SELECT similar_suburb, rank, distance FROM similar_suburbs
# #            WHERE suburb = ? ORDER BY rank""",
# #         (suburb_name,)
# #     ).fetchall()
# #     conn.close()
 
# #     if not rows:
# #         return {"suburb": suburb_name, "has_data": False, "similar_suburbs": []}
 
# #     return {
# #         "suburb": suburb_name,
# #         "has_data": True,
# #         "similar_suburbs": [
# #             {"suburb": row["similar_suburb"], "rank": row["rank"], "distance": row["distance"]}
# #             for row in rows
# #         ],
# #     }
# @app.get("/suburbs/{suburb_name}/similar-suburbs")
# def get_similar_suburbs(suburb_name: str):
#     """
#     Two-stage similarity match: (1) filter to suburbs within a rent and
#     commute-time band of the target (widened automatically if too few
#     candidates qualify), then (2) rank the filtered pool by lifestyle-profile
#     distance (safety, amenities, green space, transit, log-density).
 
#     This replaced a single-distance k-NN across all 7 features after it
#     surfaced a real problem: Rose Bay (and later Newtown/Redfern) matched
#     suburbs like Penrith purely on density/scores despite a huge price and
#     commute gap, because 2 mismatched features out of 7 weren't enough to
#     outweigh 5 closely-matched ones. Filtering by price/commute FIRST fixes
#     this directly. See docs/data_notes.md for full history.
 
#     rent_diff_pct and commute_diff_min are surfaced so users can see WHY a
#     match was suggested, not just a raw distance number.
#     """
#     conn = get_db_connection()
#     rows = conn.execute(
#         """SELECT similar_suburb, rank, distance, rent_diff_pct, commute_diff_min
#            FROM similar_suburbs WHERE suburb = ? ORDER BY rank""",
#         (suburb_name,)
#     ).fetchall()
#     conn.close()
 
#     if not rows:
#         return {"suburb": suburb_name, "has_data": False, "similar_suburbs": []}
 
#     return {
#         "suburb": suburb_name,
#         "has_data": True,
#         "similar_suburbs": [
#             {
#                 "suburb": row["similar_suburb"],
#                 "rank": row["rank"],
#                 "distance": row["distance"],
#                 "rent_diff_pct": row["rent_diff_pct"],
#                 "commute_diff_min": row["commute_diff_min"],
#             }
#             for row in rows
#         ],
#     }




from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator
import sqlite3
import os
import json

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


@app.get("/suburbs/{suburb_name}/crime-forecast")
def get_crime_forecast(suburb_name: str):
    conn = get_db_connection()
    row = conn.execute(
        "SELECT current_annual_total, change_3yr_pct, trend_direction, history_json, projection_json FROM crime_forecasts WHERE suburb = ?",
        (suburb_name,)
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail=f"No crime forecast available for '{suburb_name}'")

    return {
        "suburb": suburb_name,
        "current_annual_total": row["current_annual_total"],
        "change_3yr_pct": row["change_3yr_pct"],
        "trend_direction": row["trend_direction"],
        "history": json.loads(row["history_json"]),
        "projection": json.loads(row["projection_json"]),
    }


@app.get("/suburbs/{suburb_name}/development-approvals")
def get_development_approvals(suburb_name: str):
    """
    Display-only 'growth signal' — NOT part of the composite city_soul_score.
    Development approval volume can read as positive (growth, future amenity,
    rising demand) or negative (construction disruption, oversupply risk), so
    it is intentionally never folded into a single score. See docs/data_notes.md
    for the Central Coast coverage gap and single-project volatility caveats.
    """
    conn = get_db_connection()
    row = conn.execute(
        """SELECT total_dwellings_approved_12mo, low_density_count, medium_density_count,
                  high_density_count, population_2025, data_window_end,
                  dwellings_per_1000_pop, approval_ratio_vs_sydney
           FROM development_approvals WHERE suburb = ?""",
        (suburb_name,)
    ).fetchone()
    conn.close()

    if row is None:
        return {
            "suburb": suburb_name,
            "has_data": False,
            "total_dwellings_approved_12mo": None,
            "low_density_count": None,
            "medium_density_count": None,
            "high_density_count": None,
            "data_window_end": None,
            "dwellings_per_1000_pop": None,
            "approval_ratio_vs_sydney": None,
        }

    return {
        "suburb": suburb_name,
        "has_data": True,
        "total_dwellings_approved_12mo": row["total_dwellings_approved_12mo"],
        "low_density_count": row["low_density_count"],
        "medium_density_count": row["medium_density_count"],
        "high_density_count": row["high_density_count"],
        "data_window_end": row["data_window_end"],
        "dwellings_per_1000_pop": round(row["dwellings_per_1000_pop"], 3) if row["dwellings_per_1000_pop"] is not None else None,
        "approval_ratio_vs_sydney": row["approval_ratio_vs_sydney"],
    }


@app.get("/suburbs/{suburb_name}/rent-forecast")
def get_rent_forecast(suburb_name: str):
    """
    Display-only growth/affordability signal — NOT part of the composite
    city_soul_score. Forecast horizon is 2 years, not 5 like crime forecasting:
    with only ~7 years of rent history, every possible 5-year window would
    span the same 2020-2024 COVID crash-and-recovery cycle, so a 5-year
    projection would encode one macro event as if it were normal long-run
    volatility. See docs/data_notes.md for the full methodology.
    """
    conn = get_db_connection()
    row = conn.execute(
        """SELECT current_rent, projected_rent_2yr, projected_change_pct, trend_direction,
                  p_value, avg_bonds_recent, credibility, margin_pct, history_json
           FROM rent_forecasts WHERE suburb = ?""",
        (suburb_name,)
    ).fetchone()
    conn.close()

    if row is None:
        return {
            "suburb": suburb_name,
            "has_data": False,
            "current_rent": None,
            "projected_rent_2yr": None,
            "projected_change_pct": None,
            "trend_direction": None,
            "credibility": None,
            "margin_pct": None,
            "history": [],
            "projection": [],
        }

    history_raw = json.loads(row["history_json"])
    history = [{"date": h["date"], "value": h["rent"]} for h in history_raw]

    margin_dollars = (row["margin_pct"] / 100) * row["current_rent"]
    projection = [{
        "years_ahead": 2,
        "projected": row["projected_rent_2yr"],
        "low": round(row["projected_rent_2yr"] - margin_dollars, 2),
        "high": round(row["projected_rent_2yr"] + margin_dollars, 2),
    }]

    return {
        "suburb": suburb_name,
        "has_data": True,
        "current_rent": row["current_rent"],
        "projected_rent_2yr": row["projected_rent_2yr"],
        "projected_change_pct": row["projected_change_pct"],
        "trend_direction": row["trend_direction"],
        "credibility": row["credibility"],
        "margin_pct": row["margin_pct"],
        "history": history,
        "projection": projection,
    }


@app.get("/suburbs/{suburb_name}/similar-suburbs")
def get_similar_suburbs(suburb_name: str):
    """
    Two-stage similarity match: (1) filter to suburbs within a rent and
    commute-time band of the target (widened automatically if too few
    candidates qualify), then (2) rank the filtered pool by lifestyle-profile
    distance (safety, amenities, green space, transit, log-density).

    This replaced a single-distance k-NN across all 7 features after it
    surfaced a real problem: Rose Bay (and later Newtown/Redfern) matched
    suburbs like Penrith purely on density/scores despite a huge price and
    commute gap. Filtering by price/commute FIRST fixes this directly. See
    docs/data_notes.md for the full history.

    rent_diff_pct and commute_diff_min are surfaced so users can see WHY a
    match was suggested, not just a raw distance number.
    """
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT similar_suburb, rank, distance, rent_diff_pct, commute_diff_min
           FROM similar_suburbs WHERE suburb = ? ORDER BY rank""",
        (suburb_name,)
    ).fetchall()
    conn.close()

    if not rows:
        return {"suburb": suburb_name, "has_data": False, "similar_suburbs": []}

    return {
        "suburb": suburb_name,
        "has_data": True,
        "similar_suburbs": [
            {
                "suburb": row["similar_suburb"],
                "rank": row["rank"],
                "distance": row["distance"],
                "rent_diff_pct": row["rent_diff_pct"],
                "commute_diff_min": row["commute_diff_min"],
            }
            for row in rows
        ],
    }


@app.get("/undervalued-suburbs")
def get_undervalued_suburbs(limit: int = 20):
    """
    Leaderboard, not a per-suburb detail — ranks suburbs across all of
    Sydney, unlike the other display features which describe one suburb at
    a time. Combines price-to-rent yield with growth lag vs each suburb's
    own similar_suburbs peers (not a generic citywide average), ranked by
    percentile rather than a raw weighted sum since yield (%) and growth lag
    (percentage points) aren't naturally comparable magnitudes.

    growth_lag_pct is shown RAW (not confidence-weighted) for transparency;
    the ranking itself uses a confidence-weighted version (multiplied by
    trend_r_squared) so a suburb doesn't rank highly purely because its
    price trend happens to be statistically noisy. See docs/data_notes.md
    for the full methodology and debugging history -- several real bugs
    were found and fixed here (a genuine data error, endpoint-comparison
    fragility, and a subtle cross-contamination between the growth and
    yield calculations).

    285 of 321 suburbs have a score -- suburbs missing sales data, rent
    data, or usable peer data are excluded, not imputed.
    """
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT suburb, current_price_000s, current_rent, yield_pct, growth_pct,
                  peer_avg_growth_pct, growth_lag_pct, trend_r_squared, n_peers_used,
                  undervalued_score
           FROM undervalued_suburbs
           ORDER BY undervalued_score DESC
           LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()

    return {
        "count": len(rows),
        "suburbs": [
            {
                "suburb": row["suburb"],
                "current_price_000s": row["current_price_000s"],
                "current_rent": row["current_rent"],
                "yield_pct": row["yield_pct"],
                "growth_pct": row["growth_pct"],
                "peer_avg_growth_pct": row["peer_avg_growth_pct"],
                "growth_lag_pct": row["growth_lag_pct"],
                "trend_r_squared": row["trend_r_squared"],
                "n_peers_used": row["n_peers_used"],
                "undervalued_score": round(row["undervalued_score"], 4),
            }
            for row in rows
        ],
    }