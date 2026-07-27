# import requests
# import zipfile
# import io

# URL = "https://bocsarblob.blob.core.windows.net/bocsar-open-data/SuburbData26Q1.zip"

# def download_and_extract():
#     response = requests.get(URL, timeout=60)
#     response.raise_for_status()

#     with zipfile.ZipFile(io.BytesIO(response.content)) as z:
#         print("Files inside the zip:")
#         for name in z.namelist():
#             print(" -", name)
#         z.extractall("raw/bocsar")
#         print("\nExtracted to raw/bocsar")

# if __name__ == "__main__":
#     download_and_extract()

import requests
import zipfile
import io

URL = "https://bocsarblob.blob.core.windows.net/bocsar-open-data/SuburbData.zip"

def download_and_extract():
    response = requests.get(URL, timeout=120)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        print("Files inside the zip:")
        for name in z.namelist():
            print(" -", name)
        z.extractall("raw/bocsar")
        print("\nExtracted to raw/bocsar")

if __name__ == "__main__":
    download_and_extract()