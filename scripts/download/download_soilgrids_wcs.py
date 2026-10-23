"""Download SoilGrids data via WCS for Coimbatore"""
import requests
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "soil"
REPORTS_DIR = PROJECT_ROOT / "reports"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Coimbatore bounding box (GADM)
MIN_LON, MIN_LAT = 76.6474, 10.2087
MAX_LON, MAX_LAT = 77.1690, 11.3968

print("=" * 70)
print("DOWNLOADING SOILGRIDS DATA VIA WCS")
print("=" * 70)
print("Bounding box: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(MIN_LON, MIN_LAT, MAX_LON, MAX_LAT))

# SoilGrids WCS endpoint
WCS_BASE = "https://maps.isric.org/mapserv"

# SoilGrids properties and their WCS layer names
# Format: property_depth_quantile
# We want Q0.5 (median) at 0-5cm depth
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

depths = ["0-5cm", "5-15cm"]
quantile = "Q0.5"  # Median

downloaded = {}
errors = []

for prop_code, prop_name in properties.items():
    print("\n--- {} ({}) ---".format(prop_name, prop_code))
    
    for depth in depths:
        layer_name = "{}_{}_{}".format(prop_code, depth.replace("-", ""), quantile)
        output_file = RAW_DIR / "soilgrids_{}_{}.tif".format(prop_code, depth.replace("-", "_"))
        
        if output_file.exists() and output_file.stat().st_size > 1000:
            print("  Already exists: {}".format(output_file.name))
            downloaded["{}_{}".format(prop_code, depth)] = str(output_file)
            continue
        
        # WCS GetCoverage request
        params = {
            "map": "/map/soilgrids.map",
            "SERVICE": "WCS",
            "VERSION": "2.0.1",
            "REQUEST": "GetCoverage",
            "COVERAGE": layer_name,
            "FORMAT": "GeoTIFF",
            "CRS": "EPSG:4326",
            "BBOX": "{},{},{},{}".format(MIN_LAT, MIN_LON, MAX_LAT, MAX_LON),
            "WIDTH": 500,
            "HEIGHT": 500
        }
        
        try:
            print("  Requesting {} at {}...".format(prop_name, depth))
            response = requests.get(WCS_BASE, params=params, timeout=120, stream=True)
            
            print("  Status: {}".format(response.status_code))
            print("  Content-Type: {}".format(response.headers.get('content-type', 'unknown')))
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                # Check if it's a TIFF
                if 'tiff' in content_type.lower() or 'geotiff' in content_type.lower() or 'image' in content_type.lower():
                    with open(output_file, 'wb') as f:
                        f.write(response.content)
                    
                    size_kb = response.headers.get('content-length', len(response.content))
                    print("  Downloaded: {} ({:.1f} KB)".format(output_file.name, 
                        int(size_kb) / 1024 if str(size_kb).isdigit() else len(response.content) / 1024))
                    downloaded["{}_{}".format(prop_code, depth)] = str(output_file)
                else:
                    # Might be XML error
                    content_preview = response.text[:500]
                    print("  Not a TIFF. Response: {}".format(content_preview[:200]))
                    errors.append({
                        "property": prop_code,
                        "depth": depth,
                        "error": "Not TIFF response",
                        "response_preview": content_preview[:500]
                    })
            else:
                content_preview = response.text[:500]
                print("  Error: {}".format(content_preview[:200]))
                errors.append({
                    "property": prop_code,
                    "depth": depth,
                    "error": "HTTP {}".format(response.status_code),
                    "response_preview": content_preview[:500]
                })
                
        except Exception as e:
            print("  Exception: {}".format(str(e)[:100]))
            errors.append({
                "property": prop_code,
                "depth": depth,
                "error": str(e)
            })

# Summary
print("\n" + "=" * 70)
print("DOWNLOAD SUMMARY")
print("=" * 70)
print("Downloaded: {} layers".format(len(downloaded)))
print("Errors: {} layers".format(len(errors)))

if downloaded:
    print("\nDownloaded files:")
    for key, path in downloaded.items():
        print("  - {}: {}".format(key, path))

if errors:
    print("\nErrors:")
    for err in errors:
        print("  - {} at {}: {}".format(err['property'], err['depth'], err['error'][:100]))

# Save results
results = {
    "download_date": datetime.now().isoformat(),
    "bounding_box": {
        "min_lon": MIN_LON,
        "min_lat": MIN_LAT,
        "max_lon": MAX_LON,
        "max_lat": MAX_LAT
    },
    "wcs_endpoint": WCS_BASE,
    "quantile": quantile,
    "downloaded": downloaded,
    "errors": errors,
    "total_downloaded": len(downloaded),
    "total_errors": len(errors)
}

with open(REPORTS_DIR / "soilgrids_download_results.json", 'w') as f:
    json.dump(results, f, indent=2)

print("\nResults saved: soilgrids_download_results.json")
