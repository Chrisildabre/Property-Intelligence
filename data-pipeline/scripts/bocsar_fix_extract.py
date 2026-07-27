import zipfile

ZIP_PATH = r"C:\Users\chris\test-download\test.zip"
OUTPUT_PATH = "raw/bocsar/SuburbData26Q1_fixed.csv"

with zipfile.ZipFile(ZIP_PATH) as z:
    with z.open("SuburbData26Q1.csv") as source:
        with open(OUTPUT_PATH, "wb") as out:
            while True:
                chunk = source.read(1024 * 1024)  # 1 MB at a time
                if not chunk:
                    break
                out.write(chunk)

print("Done extracting.")