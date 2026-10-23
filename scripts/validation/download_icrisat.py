"""Download ICRISAT district-level crop data for Tamil Nadu"""
import urllib.request
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

# ICRISAT district-level data
print("=== ICRISAT District Level Data ===")
icrisat_url = "http://data.icrisat.org/dld/src/crops.html"

# Try to download the actual data files
# ICRISAT has Excel files for district-level crop data
data_urls = [
    "http://data.icrisat.org/dld/dld_data/area_prod/area_prod.xls",
    "http://data.icrisat.org/dld/dld_data/area_prod/area_prod.xlsx",
    "http://data.icrisat.org/dld/dld_data/ap_yld/Combined_appended_yield.xls",
]

for url in data_urls:
    print(f"\nTrying: {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            print(f"  Downloaded: {len(data):,} bytes")
            # Save
            ext = url.split('.')[-1]
            outpath = f"{proj}/icrisat_crop_data.{ext}"
            with open(outpath, 'wb') as f:
                f.write(data)
            print(f"  Saved to: {outpath}")
            break
    except Exception as e:
        print(f"  Error: {e}")
