"""Download all SoilGrids properties with correct WCS format"""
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
print("SOILGRIDS DOWNLOAD - ALL PROPERTIES")
print("=" * 70)

WCS_URL = "https://maps.isric.org/mapserv"

properties = {
    "phh2o": "Soil pH",
    "nitrogen": "Total Nitrogen (g/kg)",
    "soc": "Soil Organic Carbon (g/kg)",
    "sand": "Sand content (%)",
    "silt": "Silt content (%)",
    "clay": "Clay content (%)",
    "cec": "Cation Exchange Capacity (cmol/kg)",
    "bdod": "Bulk Density (cg/cm³)",
}

depth = "0-5cm"
quantile = "Q0.5"

downloaded = {}
errors = []

for prop_code, prop_name in properties.items():
    layer_name = "{}_{}_{}".format(prop_code, depth, quantile)
    output_file = RAW_DIR / "soilgrids_{}_{}.tif".format(prop_code, depth.replace("-", "_"))
    
    if output_file.exists() and output_file.stat().st_size > 10000:
        print("Already exists: {}".format(output_file.name))
        downloaded[prop_code] = {"file": str(output_file), "name": prop_name, "size_kb": output_file.stat().st_size/1024}
        continue
    
    print("\n--- {} ({}) ---".format(prop_name, prop_code))
    print("Layer: {}".format(layer_name))
    
    params = [
        ('map', '/map/{}.map'.format(prop_code)),
        ('SERVICE', 'WCS'),
        ('VERSION', '2.0.1'),
        ('REQUEST', 'GetCoverage'),
        ('COVERAGEID', layer_name),
        ('FORMAT', 'GEOTIFF_INT16'),
        ('SUBSET', 'X({},{})'.format(MIN_LON, MAX_LON)),
        ('SUBSET', 'Y({},{})'.format(MIN_LAT, MAX_LAT)),
        ('SUBSETTINGCRS', 'http://www.opengis.net/def/crs/EPSG/0/4326')
    ]
    
    try:
        response = requests.get(WCS_URL, params=params, timeout=120)
        print("Status: {}".format(response.status_code))
        
        if response.status_code == 200 and len(response.content) > 1000:
            with open(output_file, 'wb') as f:
                f.write(response.content)
            size_kb = len(response.content) / 1024
            print("Downloaded: {} ({:.1f} KB)".format(output_file.name, size_kb))
            downloaded[prop_code] = {"file": str(output_file), "name": prop_name, "size_kb": size_kb}
        else:
            print("Error or small response: {}".format(response.text[:300] if len(response.content) < 1000 else 'OK'))
            errors.append({"property": prop_code, "error": "HTTP {}".format(response.status_code)})
    except Exception as e:
        print("Exception: {}".format(str(e)[:100]))
        errors.append({"property": prop_code, "error": str(e)[:200]})

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)
print("Downloaded: {}".format(len(downloaded)))
print("Errors: {}".format(len(errors)))

if downloaded:
    print("\nDownloaded files:")
    for key, info in downloaded.items():
        print("  - {}: {} ({:.1f} KB)".format(key, info['name'], info['size_kb']))

if errors:
    print("\nErrors:")
    for e in errors:
        print("  {}: {}".format(e['property'], e['error'][:100]))

# Validate the files
print("\n--- Validating downloaded files ---")
try:
    import rasterio
    for prop_code in downloaded:
        tif_path = downloaded[prop_code]['file']
        try:
            with rasterio.open(tif_path) as src:
                data = src.read(1)
                import numpy as np
                valid = np.sum(data != src.nodata) if src.nodata else data.size
                total = data.size
                print("  {}: {}x{}, nodata={}, valid pixels={:.1f}%".format(
                    prop_code, src.width, src.height, src.nodata, 100*valid/total))
        except Exception as e:
            print("  {}: ERROR - {}".format(prop_code, str(e)[:80]))
except ImportError:
    print("rasterio not available for validation")

# Save results
results = {
    "date": datetime.now().isoformat(),
    "depth": depth,
    "quantile": quantile,
    "bbox": {"min_lon": MIN_LON, "min_lat": MIN_LAT, "max_lon": MAX_LON, "max_lat": MAX_LAT},
    "downloaded": {k: v for k, v in downloaded.items()},
    "errors": errors
}
with open(REPORTS_DIR / "soilgrids_download_complete.json", 'w') as f:
    json.dump(results, f, indent=2)
print("\nResults saved to soilgrids_download_complete.json")
