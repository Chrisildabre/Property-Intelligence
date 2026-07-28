import requests
from dotenv import load_dotenv
import os
import zipfile

load_dotenv()
API_KEY = os.getenv("NSW_TRANSPORT_API_KEY")
headers = {"Authorization": f"apikey {API_KEY}"}

MODES = {
    "lightrail": "https://api.transport.nsw.gov.au/v1/gtfs/schedule/lightrail",
    "metro": "https://api.transport.nsw.gov.au/v1/gtfs/schedule/metro",
    "ferries": "https://api.transport.nsw.gov.au/v1/gtfs/schedule/ferries/sydneyferries",
    "ferries_mff": "https://api.transport.nsw.gov.au/v1/gtfs/schedule/ferries/MFF",
}

def download_and_extract(mode_name, url):
    print(f"\nDownloading {mode_name}...")
    response = requests.get(url, headers=headers, timeout=120, stream=True)
    response.raise_for_status()

    zip_path = f"raw/gtfs/{mode_name}_gtfs.zip"
    os.makedirs("raw/gtfs", exist_ok=True)
    downloaded = 0
    with open(zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
            downloaded += len(chunk)
    print(f"  Downloaded {downloaded} bytes")

    extract_dir = f"raw/gtfs/{mode_name}"
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        print(f"  Files inside: {names}")
        # Only extract the files we actually need
        needed = [n for n in names if n in ("stops.txt", "stop_times.txt", "trips.txt", "calendar.txt", "routes.txt")]
        for name in needed:
            z.extract(name, extract_dir)
    print(f"  Extracted to {extract_dir}")

if __name__ == "__main__":
    for mode_name, url in MODES.items():
        download_and_extract(mode_name, url)