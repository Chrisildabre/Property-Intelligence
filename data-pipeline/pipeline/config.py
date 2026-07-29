SHP_PATH = "raw/abs/SA2_boundaries/SA2_2021_AUST_GDA2020.shp"
POP_XLSX_PATH = "raw/abs/SA2_population_2024-25.xlsx"
BOCSAR_CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)"}

# Each suburb defined as: display label -> list of SA2 name(s) that make it up
# SUBURBS_TO_PROCESS = {
#     "Surry Hills": ["Surry Hills"],
#     "Newtown": ["Newtown (NSW)"],
#     "Bondi": ["Bondi Beach - North Bondi"],
#     "Parramatta": ["Parramatta - North", "Parramatta - South"],
#     "Chatswood": ["Chatswood (West) - Lane Cove North", "Chatswood - East"],
#     "Manly": ["Manly - Fairlight"],
#     "Marrickville": ["Marrickville - North", "Marrickville - South"],
#     "Glebe": ["Glebe - Forest Lodge"],
#     "Redfern": ["Redfern"],
#     "Paddington": ["Paddington - Moore Park"],
#     "Mosman": ["Mosman - North", "Mosman - South"],
#     "Bankstown": ["Bankstown - North", "Bankstown - South"],
#     "Liverpool": ["Liverpool - East", "Liverpool - West"],
#     "Penrith": ["Penrith"],
#     "Cronulla": ["Cronulla - Kurnell - Bundeena"],
# }

import json

with open("processed/suburb_groups.json") as f:
    SUBURBS_TO_PROCESS = json.load(f)

POP_COLUMN_NAMES = [
    "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
    "SA3 code", "SA3 name", "SA2 code", "SA2 name",
    "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
    "Natural increase", "Net internal migration", "Net overseas migration",
    "Area km2", "Population density 2025"
]

SCORED_CATEGORIES = {
    "cafes": ("amenity", "cafe"),
    "restaurants": ("amenity", "restaurant"),
    "parks": ("leisure", "park"),
    "gyms": ("leisure", "fitness_centre"),
    "supermarkets": ("shop", "supermarket"),
    "pharmacies": ("amenity", "pharmacy"),
}

DISPLAY_CATEGORIES = {
    "schools": ("amenity", "school"),
    "hospitals": ("amenity", "hospital"),
    "fire_stations": ("amenity", "fire_station"),
    "police_stations": ("amenity", "police"),
    "libraries": ("amenity", "library"),
}

MODE_FOLDERS = {
    "trains": "raw/gtfs/sydneytrains",
    "buses": "raw/gtfs/buses",
    "lightrail": "raw/gtfs/lightrail",
    "metro": "raw/gtfs/metro",
    "ferries": "raw/gtfs/ferries",
    "ferries_mff": "raw/gtfs/ferries_mff",
}

MASTER_TABLE_PATH = "processed/master_suburb_table_v3.csv"
DISPLAY_DATA_PATH = "processed/display_data_v3.json"