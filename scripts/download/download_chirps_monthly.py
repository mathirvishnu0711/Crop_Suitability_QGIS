"""Download monthly CHIRPS rainfall 2015-2024"""
import requests
import json
from pathlib import Path
from datetime import datetime
import time

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "climate" / "chirps_monthly"
RAW_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DOWNLOADING MONTHLY CHIRPS RAINFALL (2015-2024)")
print("=" * 70)

# CHIRPS monthly URLs
BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly_tifs/"

downloaded = []
errors = []

for year in range(2015, 2025):
    for month in range(1, 13):
        filename = "chirps-v2.0.{}.{:02d}.tif".format(year, month)
        output_file = RAW_DIR / filename
        
        if output_file.exists() and output_file.stat().st_size > 10000:
            print("Exists: {}".format(filename))
            downloaded.append(filename)
            continue
        
        url = "{}{}/{}".format(BASE_URL, year, filename)
        print("Downloading {}...".format(filename), end=" ")
        
        try:
            response = requests.get(url, timeout=120)
            if response.status_code == 200 and len(response.content) > 10000:
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                print("OK ({:.1f} MB)".format(len(response.content)/1024/1024))
                downloaded.append(filename)
            else:
                print("Failed: HTTP {} or small".format(response.status_code))
                errors.append(filename)
        except Exception as e:
            print("Error: {}".format(str(e)[:50]))
            errors.append(filename)
        
        time.sleep(0.5)  # Be nice to server

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)
print("Downloaded: {} files".format(len(downloaded)))
print("Errors: {} files".format(len(errors)))

if errors:
    print("Failed files:", errors[:10])

# Save results
results = {
    "date": datetime.now().isoformat(),
    "period": "2015-2024",
    "total_files": len(downloaded) + len(errors),
    "downloaded": len(downloaded),
    "errors": len(errors),
    "failed_files": errors
}
with open(PROJECT_ROOT / "reports" / "chirps_monthly_download.json", 'w') as f:
    json.dump(results, f, indent=2)
