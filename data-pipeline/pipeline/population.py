import pandas as pd
from pipeline.config import POP_XLSX_PATH, POP_COLUMN_NAMES

_pop_df_cache = None

def load_population_df():
    """Load and cache the ABS population table."""
    global _pop_df_cache
    if _pop_df_cache is None:
        df = pd.read_excel(
            POP_XLSX_PATH,
            sheet_name="Table 1",
            skiprows=6,
            header=None,
            names=POP_COLUMN_NAMES
        )
        df = df.dropna(subset=["SA2 name"])
        _pop_df_cache = df
    return _pop_df_cache

def get_population_stats(sa2_parts):
    """
    Given a list of one or more SA2 names, return combined
    population, area, and density for the merged suburb.
    """
    df = load_population_df()
    rows = df[df["SA2 name"].isin(sa2_parts)]
    if len(rows) == 0:
        raise ValueError(f"No population data found for: {sa2_parts}")

    total_population = rows["ERP 2025"].sum()
    total_area = round(rows["Area km2"].sum(), 2)
    density = round(total_population / total_area, 1) if total_area else None

    return {
        "population_2025": total_population,
        "area_km2": total_area,
        "density_2025": density,
    }

def get_greater_sydney_population():
    """Total population across all Greater Sydney SA2s."""
    df = load_population_df()
    return df[df["GCCSA name"] == "Greater Sydney"]["ERP 2025"].sum()