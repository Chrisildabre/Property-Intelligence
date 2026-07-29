import geopandas as gpd
from shapely.ops import unary_union
from pipeline.config import SHP_PATH

_sa2_gdf_cache = None

def load_sa2_gdf():
    """Load the SA2 shapefile once and cache it in memory for reuse."""
    global _sa2_gdf_cache
    if _sa2_gdf_cache is None:
        _sa2_gdf_cache = gpd.read_file(SHP_PATH)
    return _sa2_gdf_cache

def get_suburb_geometry(sa2_parts):
    """
    Given a list of one or more SA2 names that together make up a suburb,
    return a single merged geometry (handles both single-SA2 and
    split/multi-SA2 suburbs the same way).
    """
    gdf = load_sa2_gdf()
    parts = gdf[gdf["SA2_NAME21"].isin(sa2_parts)]
    if len(parts) == 0:
        raise ValueError(f"No SA2 boundaries found for: {sa2_parts}")
    if len(parts) == 1:
        geometry = parts.iloc[0]["geometry"]
    else:
        geometry = unary_union(parts["geometry"].tolist())

    # Handle MultiPolygon results by keeping the largest piece
    if geometry.geom_type == "MultiPolygon":
        geometry = max(geometry.geoms, key=lambda g: g.area)
    return geometry

def get_greater_sydney_sa2_names():
    """Return all SA2 names that fall within Greater Sydney."""
    gdf = load_sa2_gdf()
    sydney = gdf[gdf["GCC_NAME21"] == "Greater Sydney"]
    return list(sydney["SA2_NAME21"])