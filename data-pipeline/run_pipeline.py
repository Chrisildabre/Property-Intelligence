import pandas as pd
import json
import os
import time

from pipeline.config import SUBURBS_TO_PROCESS, MASTER_TABLE_PATH, DISPLAY_DATA_PATH
from pipeline.boundaries import get_suburb_geometry
from pipeline.population import get_population_stats
from pipeline.crime import get_crime_stats
from pipeline.osm import get_osm_data
from pipeline.transit import get_transit_data


def load_already_processed():
    """Return the set of suburb labels already saved, so we can skip them."""
    if not os.path.exists(MASTER_TABLE_PATH):
        return set()
    df = pd.read_csv(MASTER_TABLE_PATH)
    return set(df["suburb"])


def append_row_to_csv(row):
    """Append one suburb's row to the master CSV, writing the header only if new."""
    df = pd.DataFrame([row])
    file_exists = os.path.exists(MASTER_TABLE_PATH)
    df.to_csv(MASTER_TABLE_PATH, mode="a", header=not file_exists, index=False)


def append_display_data(suburb_label, display_details):
    """Merge one suburb's display data into the JSON file."""
    if os.path.exists(DISPLAY_DATA_PATH):
        with open(DISPLAY_DATA_PATH) as f:
            all_display_data = json.load(f)
    else:
        all_display_data = {}

    all_display_data[suburb_label] = display_details

    with open(DISPLAY_DATA_PATH, "w") as f:
        json.dump(all_display_data, f, indent=2)


def process_suburb(suburb_label, sa2_parts):
    print(f"\nProcessing {suburb_label} ({sa2_parts})...")

    geometry = get_suburb_geometry(sa2_parts)

    pop_stats = get_population_stats(sa2_parts)
    crime_stats = get_crime_stats(sa2_parts)

    print("  Fetching OSM data...")
    scored_counts, display_details = get_osm_data(geometry)
    time.sleep(10)

    print("  Fetching transit data...")
    total_stops, total_trips = get_transit_data(geometry)

    population = pop_stats["population_2025"]
    crime_rate_per_1000 = (
        (crime_stats["crime_incidents_12mo"] / population) * 1000 if population else None
    )

    row = {
        "suburb": suburb_label,
        "sa2_parts": ", ".join(sa2_parts),
        **pop_stats,
        **crime_stats,
        "crime_rate_per_1000": round(crime_rate_per_1000, 1) if crime_rate_per_1000 else None,
        "total_transit_stops": total_stops,
        "total_weekday_transit_trips": total_trips,
        **scored_counts,
    }

    append_row_to_csv(row)
    append_display_data(suburb_label, display_details)

    print(f"  Done: {row}")


def main():
    already_processed = load_already_processed()
    print(f"Already processed: {sorted(already_processed)}")

    remaining = {
        label: parts for label, parts in SUBURBS_TO_PROCESS.items()
        if label not in already_processed
    }
    print(f"Remaining to process: {list(remaining.keys())}")

    for i, (label, parts) in enumerate(remaining.items(), start=1):
        print(f"\n[{i}/{len(remaining)}]")
        try:
            process_suburb(label, parts)
        except Exception as e:
            print(f"  ERROR processing {label}: {e}")
            print("  Skipping — rerun the script later to retry this suburb.")

    print("\nAll done (or all remaining suburbs attempted).")


if __name__ == "__main__":
    main()