"""Download SoilGrids via WCS with correct endpoints"""
import requests
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "soil"
REPORTS_DIR = PROJECT_ROOT / "reports"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Coimbatore bounding box
MIN_LON, MIN_LAT = 76.6474, 10.2087
MAX_LON, MAX_LAT = 77.1690, 11.3968

print("=" * 70)
print("SOILGRIDS WCS DOWNLOAD (CORRECTED)")
print("=" * 70)

# SoilGrids WCS - each property has its own map file
# Format: https://maps.isric.org/mapserv?map=/map/{property}.map
WCS_BASE = "https://maps.isric.org/mapserv"

# Properties with their map files
properties = {
    "phh2o": {"name": "Soil pH", "map": "/map/phh2o.map"},
    "nitrogen": {"name": "Total Nitrogen", "map": "/map/nitrogen.map"},
    "soc": {"name": "Soil Organic Carbon", "map": "/map/soc.map"},
    "sand": {"name": "Sand content", "map": "/map/sand.map"},
    "silt": {"name": "Silt content", "map": "/map/silt.map"},
    "clay": {"name": "Clay content", "map": "/map/clay.map"},
    "cec": {"name": "Cation Exchange Capacity", "map": "/map/cec.map"},
    "bdod": {"name": "Bulk Density", "map": "/map/bdod.map"},
}

depth = "0-5cm"
quantile = "Q0.5"

downloaded = {}
errors = []

# First test with one property
print("Testing WCS connection...")
test_prop = "phh2o"
test_url = "{}?map={}".format(WCS_BASE, properties[test_prop]["map"])
try:
    r = requests.get(test_url, timeout=30)
    print("Test URL: {}".format(test_url))
    print("Status: {}".format(r.status_code))
    print("Response: {}".format(r.text[:200]))
except Exception as e:
    print("Error: {}".format(e))

# Try GetCapabilities
print("\n--- GetCapabilities Test ---")
cap_url = "{}?map={}&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCapabilities".format(
    WCS_BASE, properties["phh2o"]["map"])
try:
    r = requests.get(cap_url, timeout=30)
    print("Status: {}".format(r.status_code))
    if r.status_code == 200:
        print("Content-Type: {}".format(r.headers.get('content-type', 'unknown')))
        print("Response preview: {}".format(r.text[:500]))
except Exception as e:
    print("Error: {}".format(e))

# Try direct GetCoverage
print("\n--- GetCoverage Test ---")
for prop_code, prop_info in properties.items():
    layer_name = "{}_{}_{}".format(prop_code, depth.replace("-", ""), quantile)
    output_file = RAW_DIR / "soilgrids_{}_{}.tif".format(prop_code, depth.replace("-", "_"))
    
    if output_file.exists() and output_file.stat().st_size > 1000:
        print("Already exists: {}".format(output_file.name))
        downloaded[prop_code] = str(output_file)
        continue
    
    params = {
        "map": prop_info["map"],
        "SERVICE": "WCS",
        "VERSION": "2.0.1",
        "REQUEST": "GetCoverage",
        "COVERAGEID": layer_name,
        "FORMAT": "GEOTIFF",
        "SUBSET": "X({},{})".format(MIN_LON, MAX_LON),
        "SUBSET": "Y({},{})".format(MIN_LAT, MAX_LAT),
    }
    
    # Note: WCS subset format may vary
    # Try with BBOX instead
    params_bbox = {
        "map": prop_info["map"],
        "SERVICE": "WCS",
        "VERSION": "2.0.1",
        "REQUEST": "GetCoverage",
        "COVERAGEID": layer_name,
        "FORMAT": "GEOTIFF",
        "BBOX": "{},{},{},{}".format(MIN_LON, MIN_LAT, MAX_LON, MAX_LAT),
        "CRS": "EPSG:4326",
        "WIDTH": 500,
        "HEIGHT": 500
    }
    
    print("\n--- {} ({}) ---".format(prop_info["name"], prop_code))
    print("Layer: {}".format(layer_name))
    
    try:
        response = requests.get(WCS_BASE, params=params_bbox, timeout=120)
        print("Status: {}".format(response.status_code))
        print("Content-Type: {}".format(response.headers.get('content-type', 'unknown')))
        
        if response.status_code == 200:
            ct = response.headers.get('content-type', '')
            if 'tiff' in ct.lower() or 'geotiff' in ct.lower() or 'image' in ct.lower():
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

if errors:
    print("\nErrors detail:")
    for e in errors:
        print("  {}: {}".format(e['property'], e['error'][:100]))

# Save results
results = {
    "date": datetime.now().isoformat(),
    "method": "WCS with BBOX",
    "downloaded": downloaded,
    "errors": errors
}
with open(REPORTS_DIR / "soilgrids_wcs_results.json", 'w') as f:
    json.dump(results, f, indent=2)
