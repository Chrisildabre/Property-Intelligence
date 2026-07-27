import requests

URL = "https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/edition-3-july-2021-june-2026/access-and-downloads/digital-boundary-files/SA2_2021_AUST_SHP_GDA2020.zip"
OUTPUT_PATH = "raw/abs/SA2_2021_AUST_SHP_GDA2020.zip"

def download():
    response = requests.get(URL, timeout=180, stream=True)
    response.raise_for_status()

    expected = int(response.headers.get("Content-Length", 0))
    print(f"Expected size: {expected} bytes")

    downloaded = 0
    with open(OUTPUT_PATH, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
            downloaded += len(chunk)

    print(f"Downloaded: {downloaded} bytes")
    if expected and downloaded != expected:
        raise Exception("Size mismatch! Download may be incomplete.")
    print("Download verified OK.")

if __name__ == "__main__":
    download()