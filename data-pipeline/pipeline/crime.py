import re
import pandas as pd
from pipeline.config import BOCSAR_CSV_PATH

_crime_by_suburb_cache = None
_bocsar_suburb_names_cache = None

def load_crime_totals():
    """
    Load BOCSAR data once, compute each gazetted suburb's total incidents
    over the most recent 12 months, and cache the result.
    """
    global _crime_by_suburb_cache, _bocsar_suburb_names_cache
    if _crime_by_suburb_cache is None:
        df = pd.read_csv(BOCSAR_CSV_PATH)
        recent_months = [c for c in df.columns
                          if c not in ["Suburb", "Offence category", "Subcategory"]][-12:]
        df["total_12mo"] = df[recent_months].sum(axis=1)
        _crime_by_suburb_cache = df.groupby("Suburb")["total_12mo"].sum()
        _bocsar_suburb_names_cache = list(df["Suburb"].unique())
    return _crime_by_suburb_cache

def match_sa2_to_bocsar(sa2_name):
    """
    Match one SA2 name to BOCSAR gazetted suburb name(s):
    1. Try exact match (after stripping "(NSW)" state qualifiers)
    2. If compound ("X - Y - Z"), try matching each part
    Returns a list of matched BOCSAR suburb names (may be empty).
    """
    load_crime_totals()  # ensures _bocsar_suburb_names_cache is populated
    bocsar_lower_map = {name.lower(): name for name in _bocsar_suburb_names_cache}

    clean_name = re.sub(r"\s*\(NSW\)\s*", "", sa2_name).strip()

    if clean_name.lower() in bocsar_lower_map:
        return [bocsar_lower_map[clean_name.lower()]]

    parts = [p.strip() for p in clean_name.split(" - ")]
    return [bocsar_lower_map[p.lower()] for p in parts if p.lower() in bocsar_lower_map]

def get_crime_stats(sa2_parts):
    """
    Given a list of one or more SA2 names, return combined 12-month
    crime incident total across all matched BOCSAR suburbs.
    """
    crime_by_suburb = load_crime_totals()

    all_matched = set()
    for sa2_name in sa2_parts:
        all_matched.update(match_sa2_to_bocsar(sa2_name))

    total_crime = crime_by_suburb[crime_by_suburb.index.isin(all_matched)].sum()
    return {
        "crime_incidents_12mo": int(total_crime),
        "matched_bocsar_suburbs": ", ".join(sorted(all_matched)),
    }

def get_greater_sydney_crime_rate(sydney_sa2_names, sydney_population):
    """Compute the Sydney-wide reference crime rate per 1000, using robust matching."""
    crime_by_suburb = load_crime_totals()

    all_matched = set()
    matched_sa2_count = 0
    for sa2_name in sydney_sa2_names:
        matches = match_sa2_to_bocsar(sa2_name)
        if matches:
            matched_sa2_count += 1
            all_matched.update(matches)

    total_crime = crime_by_suburb[crime_by_suburb.index.isin(all_matched)].sum()
    return (total_crime / sydney_population) * 1000