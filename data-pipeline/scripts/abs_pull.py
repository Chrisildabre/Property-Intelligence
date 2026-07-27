import requests

URL = "https://www.abs.gov.au/statistics/people/population/regional-population/2024-25/32180DS0001_2024-25.xlsx"
OUTPUT_PATH = "raw/abs/SA2_population_2024-25.xlsx"

def download():
    response = requests.get(URL, timeout=60)
    response.raise_for_status()

    print(f"Downloaded {len(response.content)} bytes")
    expected = int(response.headers.get("Content-Length", 0))
    print(f"Expected Content-Length: {expected} bytes")

    with open(OUTPUT_PATH, "wb") as f:
        f.write(response.content)

    print(f"Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    download()