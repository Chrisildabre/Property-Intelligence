import zipfile

ZIP_PATH = r"C:\Users\chris\test-download\test.zip"

with zipfile.ZipFile(ZIP_PATH) as z:
    info = z.getinfo("SuburbData26Q1.csv")
    print("Compressed size:", info.compress_size)
    print("Declared uncompressed size:", info.file_size)