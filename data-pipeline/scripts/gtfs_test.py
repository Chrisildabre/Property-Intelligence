
# import requests
# from dotenv import load_dotenv
# import os

# load_dotenv()

# API_KEY = os.getenv("NSW_TRANSPORT_API_KEY")

# URL = "https://api.transport.nsw.gov.au/v1/gtfs/schedule/sydneytrains"

# headers = {
#     "Authorization": f"apikey {API_KEY}"
# }

# response = requests.get(URL, headers=headers, timeout=30)
# print("Status:", response.status_code)
# print("Content-Type:", response.headers.get("Content-Type"))
# print("Content-Length:", response.headers.get("Content-Length"))
# print(response.text[:500])



import requests
from dotenv import load_dotenv
import os
import zipfile
import io

load_dotenv()

API_KEY = os.getenv("NSW_TRANSPORT_API_KEY")
URL = "https://api.transport.nsw.gov.au/v1/gtfs/schedule/sydneytrains"
OUTPUT_PATH = "raw/gtfs/sydneytrains_gtfs.zip"

headers = {"Authorization": f"apikey {API_KEY}"}

response = requests.get(URL, headers=headers, timeout=60)
response.raise_for_status()

print(f"Downloaded {len(response.content)} bytes")

os.makedirs("raw/gtfs", exist_ok=True)
with open(OUTPUT_PATH, "wb") as f:
    f.write(response.content)

with zipfile.ZipFile(io.BytesIO(response.content)) as z:
    print("\nFiles inside the GTFS zip:")
    for name in z.namelist():
        print(" -", name)