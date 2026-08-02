import pandas as pd

STOPS_PATH = "raw/gtfs/sydneytrains/stops.txt"

def main():
    stops = pd.read_csv(STOPS_PATH)
    central_candidates = stops[stops["stop_name"].str.contains("Central", case=False, na=False)]
    print(central_candidates[["stop_id", "stop_name", "location_type", "parent_station"]])

if __name__ == "__main__":
    main()