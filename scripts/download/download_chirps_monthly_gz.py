"""Download monthly CHIRPS rainfall 2015-2024 (gzipped tifs)"""
import requests
import gzip
import shutil
import json
import time
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "climate" / "chirps_monthly"
RAW_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DOWNLOADING MONTHLY CHIRPS RAINFALL (2015-2024)")
print("=" * 70)

BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/"

downloaded = []
errors = []

for year in range(2015, 2025):
    for month in range(1, 13):
        gz_filename = "chirps-v2.0.{}.{:02d}.tif.gz".format(year, month)
        tif_filename = "chirps-v2.0.{}.{:02d}.tif".format(year, month)
        output_file = RAW_DIR / tif_filename
        
        if output_file.exists() and output_file.stat().st_size > 10000:
            print("Exists: {}".format(tif_filename))
            downloaded.append(tif_filename)
            continue
        
        url = "{}{}".format(BASE_URL, gz_filename)
        gz_path = RAW_DIR / gz_filename
        
        print("Downloading {}...".format(gz_filename), end=" ")
        
        try:
            response = requests.get(url, timeout=120, stream=True)
            if response.status_code == 200:
                with open(gz_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                # Decompress
                with gzip.open(gz_path, 'rb') as f_in:
                    with open(output_file, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                
                # Remove .gz
                gz_path.unlink()
                
                size_mb = output_file.stat().st_size / 1024 / 1024
                print("OK ({:.1f} MB)".format(size_mb))
                downloaded.append(tif_filename)
            else:
                print("Failed: HTTP {}".format(response.status_code))
                errors.append(gz_filename)
        except Exception as e:
            print("Error: {}".format(str(e)[:50]))
            errors.append(gz_filename)
        
        time.sleep(0.3)

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)
print("Downloaded: {} files".format(len(downloaded)))
print("Errors: {} files".format(len(errors)))

if errors:
    print("Failed:", errors[:10])

# Validate
print("\n--- Validation ---")
try:
    import rasterio
    import numpy as np
    test_file = RAW_DIR / "chirps-v2.0.2020.07.tif"
    if test_file.exists():
        with rasterio.open(test_file) as src:
            data = src.read(1)
            print("CRS: {}".format(src.crs))
            print("Size: {}x{}".format(src.width, src.height))
            print("Resolution: {}".format(src.res))
            print("Bounds: {}".format(src.bounds))
            print("Min: {:.1f}, Max: {:.1f}, Mean: {:.1f}".format(data.min(), data.max(), data.mean()))
except Exception as e:
    print("Validation error: {}".format(e))

results = {
    "date": datetime.now().isoformat(),
    "period": "2015-2024",
    "downloaded": len(downloaded),
    "errors": len(errors),
    "failed_files": errors
}
with open(PROJECT_ROOT / "reports" / "chirps_monthly_download.json", 'w') as f:
    json.dump(results, f, indent=2)
