"""Download Tamil Nadu DES crop statistics PDFs for Coimbatore"""
import urllib.request
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

# Base URL for TN DES Season and Crop Report 2024-25
base = "https://www.tn.gov.in/crop"

# Key tables for district-wise crop data
tables = {
    "area_food_crops": "areaunderfoodcrops.pdf",
    "area_nonfood_crops": "areaundernonfoodcrops.pdf",
    "production_crops": "productionofprincipalcrops.pdf",
    "yield_rate": "averageyieldrateofcrops.pdf",
}

for name, filename in tables.items():
    url = f"{base}/{filename}"
    outpath = f"{proj}/tn_des_2024_25_{name}.pdf"
    print(f"Downloading: {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        with open(outpath, "wb") as f:
            f.write(data)
        print(f"  Saved: {outpath} ({len(data):,} bytes)")
    except Exception as e:
        print(f"  Failed: {e}")

print("\nDone downloading PDFs.")
