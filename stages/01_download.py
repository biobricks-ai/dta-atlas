import requests
import os
import zlib
from tqdm import tqdm

FILES = {
    "drugs.parquet": "https://zenodo.org/records/8406762/files/drugs.parquet",
    "targets.parquet": "https://zenodo.org/records/8406762/files/targets.parquet",
}

ZIP_URL = "https://zenodo.org/records/8406762/files/dta_atlas_dataset_1_0.zip"
# Details for part.0.parquet
PART0_OFFSET = 122
PART0_SIZE = 114498873

def download_file(url, filename):
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    path = os.path.join("download", filename)
    
    if os.path.exists(path) and os.path.getsize(path) == total_size:
        print(f"{filename} already exists.")
        return

    with open(path, "wb") as file, tqdm(
        desc=filename,
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for data in response.iter_content(chunk_size=1024):
            size = file.write(data)
            bar.update(size)

def download_part0():
    path = os.path.join("download", "interactions.parquet")
    if os.path.exists(path):
        print("interactions.parquet already exists.")
        return

    print("Downloading and extracting interactions partition 0...")
    headers = {"Range": f"bytes={PART0_OFFSET}-{PART0_OFFSET + PART0_SIZE - 1}"}
    response = requests.get(ZIP_URL, headers=headers, stream=True)
    
    # We will download the compressed stream to a temp file, then decompress
    temp_path = os.path.join("download", "part0.deflate")
    
    with open(temp_path, "wb") as file, tqdm(
        desc="part0.deflate",
        total=PART0_SIZE,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for data in response.iter_content(chunk_size=65536):
            size = file.write(data)
            bar.update(size)
    
    print("Decompressing interactions...")
    try:
        with open(temp_path, "rb") as f_in, open(path, "wb") as f_out:
            d = zlib.decompressobj(-zlib.MAX_WBITS)
            chunk_size = 1024 * 1024
            while True:
                chunk = f_in.read(chunk_size)
                if not chunk:
                    break
                f_out.write(d.decompress(chunk))
            f_out.write(d.flush())
        
        os.remove(temp_path)
        print("Extraction complete.")
    except Exception as e:
        print(f"Decompression failed: {e}")
        # Try gzip if raw deflate fails? No, zip uses raw deflate usually.
        # But zlib.decompressobj(-15) should handle it.

def main():
    os.makedirs("download", exist_ok=True)
    for filename, url in FILES.items():
        print(f"Downloading {filename}...")
        download_file(url, filename)
    
    download_part0()

if __name__ == "__main__":
    main()
