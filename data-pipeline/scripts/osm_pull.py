# import requests
# import time

# SUBURBS = {
#     "Surry Hills": (-33.8930, 151.2070, -33.8800, 151.2160),
#     "Newtown": (-33.9020, 151.1750, -33.8930, 151.1850),
#     "Bondi": (-33.8950, 151.2650, -33.8850, 151.2800),
# }

# OVERPASS_URL = "https://overpass-api.de/api/interpreter"
# HEADERS = {
#     "User-Agent": "CitySoulScore/0.1 (learning project; contact: your_email@example.com)"
# }

# def fetch_pois(bbox, tag_key, tag_value):
#     """Fetch nodes matching a specific OSM tag within a bounding box."""
#     south, west, north, east = bbox
#     query = f"""
#     [out:json];
#     node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
#     out;
#     """
#     response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS)
#     response.raise_for_status()
#     data = response.json()
#     return data["elements"]
import requests
import time

SUBURBS = {
    "Surry Hills": (-33.8930, 151.2070, -33.8800, 151.2160),
    "Newtown": (-33.9020, 151.1750, -33.8930, 151.1850),
    "Bondi": (-33.8950, 151.2650, -33.8850, 151.2800),
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {
    "User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)",
    # "Accept": "*/*",
    # "Content-Type": "application/x-www-form-urlencoded"
}

def fetch_pois(bbox, tag_key, tag_value, retries=3):
    south, west, north, east = bbox
    query = f"""
    [out:json][timeout:25];
    (
      node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
    );
    out center;
    """
    for attempt in range(retries):
        response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=30)

        if response.status_code in (429,504):
            wait = 10 * (attempt + 1)
            print(f"Rate limited, waiting {wait}s...")
            time.sleep(wait)
            continue

        if response.status_code != 200:
            print(f"Error {response.status_code}: {response.text[:500]}")

        response.raise_for_status()
        return response.json()["elements"]

    raise Exception(f"Failed after {retries} retries")

if __name__ == "__main__":
    for suburb_name, bbox in SUBURBS.items():
        time.sleep(15)
        print(f"\n--- {suburb_name} ---")

        cafes = fetch_pois(bbox, "amenity", "cafe")
        print(f"Cafes: {len(cafes)}")
        time.sleep(5)

        parks = fetch_pois(bbox, "leisure", "park")
        print(f"Parks: {len(parks)}")
        time.sleep(5)

        hospitals = fetch_pois(bbox, "amenity", "hospital")
        print(f"Hospitals: {len(hospitals)}")
        time.sleep(5)



# import requests
# import time

# SUBURBS = {
#     "Surry Hills": (-33.8930, 151.2070, -33.8800, 151.2160),
#     "Newtown": (-33.9020, 151.1750, -33.8930, 151.1850),
#     "Bondi": (-33.8950, 151.2650, -33.8850, 151.2800),
# }

# OVERPASS_URL = "https://overpass.kumi.systems/api/interpreter"
# HEADERS = {
#     "User-Agent": "CitySoulScore/0.1 (learning project; contact: chrisildabre@gmail.com)"
# }

# def fetch_pois(bbox, tag_key, tag_value, retries=3):
#     south, west, north, east = bbox
#     query = f"""
#     [out:json];
#     (
#       node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
#       way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
#       relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
#     );
#     out center;
#     """
#     for attempt in range(retries):
#         # response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS)
#         response = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=30)
#         if response.status_code == 429:
#             wait = 10 * (attempt + 1)
#             print(f"Rate limited, waiting {wait}s...")
#             time.sleep(wait)
#             continue
#         if response.status_code != 200:
#             print(f"Error {response.status_code}: {response.text[:300]}")
#         response.raise_for_status()
#         return response.json()["elements"]
#     raise Exception(f"Failed after {retries} retries")

# if __name__ == "__main__":
#     for suburb_name, bbox in SUBURBS.items():
#         print(f"\n--- {suburb_name} ---")

#         cafes = fetch_pois(bbox, "amenity", "cafe")
#         print(f"Cafes: {len(cafes)}")
#         time.sleep(5)

#         parks = fetch_pois(bbox, "leisure", "park")
#         print(f"Parks: {len(parks)}")
#         time.sleep(5)

#         hospitals = fetch_pois(bbox, "amenity", "hospital")
#         print(f"Hospitals: {len(hospitals)}")
#         time.sleep(5)