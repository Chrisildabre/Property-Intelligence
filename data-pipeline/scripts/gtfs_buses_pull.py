import requests
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("NSW_TRANSPORT_API_KEY")

URL = "https://api.transport.nsw.gov.au/v1/gtfs/schedule/buses"
OUTPUT_PATH = "raw/gtfs/buses_gtfs.zip"

headers = {"Authorization": f"apikey {API_KEY}"}

def download():
    response = requests.get(URL, headers=headers, timeout=180, stream=True)
    response.raise_for_status()

    os.makedirs("raw/gtfs", exist_ok=True)
    downloaded = 0
    with open(OUTPUT_PATH, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
            downloaded += len(chunk)
            print(f"\rDownloaded: {downloaded / (1024*1024):.1f} MB", end="")

    print(f"\nDone. Total size: {downloaded} bytes")

if __name__ == "__main__":
    download()