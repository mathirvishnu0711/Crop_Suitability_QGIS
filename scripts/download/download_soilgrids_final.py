"""Download SoilGrids with correct layer names"""
import requests
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "soil"
REPORTS_DIR = PROJECT_ROOT / "reports"
RAW_DIR.mkdir(parents=True, exist_ok=True)

MIN_LON, MIN_LAT = 76.6474, 10.2087
MAX_LON, MAX_LAT = 77.1690, 11.3968

print("=" * 70)
print("SOILGRIDS DOWNLOAD (CORRECT LAYER NAMES)")
print("=" * 70)

WCS_BASE = "https://maps.isric.org/mapserv"

# Properties and their map files
properties = {
    "phh2o": "Soil pH",
    "nitrogen": "Total Nitrogen",
    "soc": "Soil Organic Carbon",
    "sand": "Sand content",
    "silt": "Silt content",
    "clay": "Clay content",
    "cec": "Cation Exchange Capacity",
    "bdod": "Bulk Density",
}

depth = "0-5cm"
quantile = "Q0.5"

downloaded = {}
errors = []

for prop_code, prop_name in properties.items():
    layer_name = "{}_{}_{}".format(prop_code, depth, quantile)
    output_file = RAW_DIR / "soilgrids_{}_{}.tif".format(prop_code, depth.replace("-", "_"))
    
    if output_file.exists() and output_file.stat().st_size > 1000:
        print("Already exists: {}".format(output_file.name))
        downloaded[prop_code] = str(output_file)
        continue
    
    print("\n--- {} ({}) ---".format(prop_name, prop_code))
    print("Layer: {}".format(layer_name))
    
    params = {
        "map": "/map/{}.map".format(prop_code),
        "SERVICE": "WCS",
        "VERSION": "2.0.1",
        "REQUEST": "GetCoverage",
        "COVERAGEID": layer_name,
        "FORMAT": "GEOTIFF",
        "SUBSET": "X({},{})".format(MIN_LON, MAX_LON),
        "SUBSET": "Y({},{})".format(MIN_LAT, MAX_LAT),
    }
    
    try:
        response = requests.get(WCS_BASE, params=params, timeout=120)
        print("Status: {}".format(response.status_code))
        print("Content-Type: {}".format(response.headers.get('content-type', 'unknown')))
        
        if response.status_code == 200:
            ct = response.headers.get('content-type', '')
            if 'tiff' in ct.lower() or 'image' in ct.lower() or len(response.content) > 10000:
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                print("Downloaded: {} ({:.1f} KB)".format(output_file.name, len(response.content)/1024))
                downloaded[prop_code] = str(output_file)
            else:
                print("Not TIFF. Response: {}".format(response.text[:300]))
                errors.append({"property": prop_code, "error": "Not TIFF"})
        else:
            print("Error: {}".format(response.text[:300]))
            errors.append({"property": prop_code, "error": "HTTP {}".format(response.status_code)})
    except Exception as e:
        print("Exception: {}".format(str(e)[:100]))
        errors.append({"property": prop_code, "error": str(e)})

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)
print("Downloaded: {}".format(len(downloaded)))
print("Errors: {}".format(len(errors)))

if downloaded:
    print("\nDownloaded files:")
    for key, path in downloaded.items():
        print("  - {}: {}".format(key, path))

results = {
    "date": datetime.now().isoformat(),
    "depth": depth,
    "quantile": quantile,
    "downloaded": downloaded,
    "errors": errors
}
with open(REPORTS_DIR / "soilgrids_download_final.json", 'w') as f:
    json.dump(results, f, indent=2)
