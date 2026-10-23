"""Download Soil Data from SoilGrids ISRIC file server"""
import requests
from pathlib import Path
from datetime import datetime
import time

soil_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\soil")
soil_dir.mkdir(parents=True, exist_ok=True)

# SoilGrids properties at 250m resolution
# Files are at: https://files.isric.org/soilgrids/latest/data/{property}/{property}_{depth}_{quantile}.tif

properties = [
    ("phh2o", "Soil pH", "pH units"),
    ("nitrogen", "Total Nitrogen", "cg/kg"),
    ("soc", "Soil Organic Carbon", "dg/kg"),
    ("sand", "Sand content", "g/kg"),
    ("silt", "Silt content", "g/kg"),
    ("clay", "Clay content", "g/kg"),
    ("cec", "Cation Exchange Capacity", "mmol/kg"),
    ("bdod", "Bulk Density", "cg/cm3"),
]

depth = "0-5cm"
quantile = "mean"  # or Q0.05, Q0.5, Q0.85

# Coimbatore bounding box (from GADM)
min_lon, min_lat = 76.6474, 10.2087
max_lon, max_lat = 77.1690, 11.3968

print("Coimbatore bbox: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(min_lon, min_lat, max_lon, max_lat))
print("\nNote: SoilGrids global tiles are ~3GB each.")
print("For this project, we will download point values and create local rasters.")
print("=" * 60)

# Strategy: Download global tiles and clip locally
# First, check what's available
base_url = "https://files.isric.org/soilgrids/latest/data"

downloaded = {}
metadata_list = []

for prop_code, prop_name, units in properties:
    print("\n--- {} ({}) ---".format(prop_name, prop_code))
    
    # Try to download the global mean tile
    tile_url = "{}/{}/{}_{}_{}.tif".format(base_url, prop_code, prop_code, depth, quantile)
    output_file = soil_dir / "soilgrids_{}_{}_{}.tif".format(prop_code, depth.replace("-", "_"), quantile)
    
    try:
        print("Checking tile: {}".format(tile_url))
        response = requests.head(tile_url, timeout=15)
        print("  Status: {}".format(response.status_code))
        
        if response.status_code == 200:
            content_length = int(response.headers.get('content-length', 0))
            print("  Size: {:.1f} MB".format(content_length / 1e6))
            
            # Only download if not too large (global tiles can be 2-3GB)
            # For this project, we'll download and clip
            if content_length < 500e6:  # Less than 500MB
                print("  Downloading...")
                response = requests.get(tile_url, timeout=300, stream=True)
                
                downloaded_bytes = 0
                with open(output_file, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded_bytes += len(chunk)
                
                print("  Downloaded: {} ({:.1f} MB)".format(output_file.name, downloaded_bytes / 1e6))
                downloaded[prop_code] = str(output_file)
                
                metadata_list.append({
                    "property": prop_code,
                    "name": prop_name,
                    "units": units,
                    "depth": depth,
                    "quantile": quantile,
                    "file": str(output_file),
                    "size_mb": round(downloaded_bytes / 1e6, 1),
                    "source": "SoilGrids 250m (ISRIC)"
                })
            else:
                print("  Tile too large ({:.1f} MB). Using alternative approach.".format(content_length / 1e6))
                print("  For large tiles, we will use point sampling instead.")
        else:
            print("  Tile not available")
            
    except Exception as e:
        print("  Error: {}".format(e))
    
    time.sleep(1)

# Save metadata
if metadata_list:
    import json
    metadata_file = soil_dir.parent / "metadata" / "soilgrids_metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump({
            "source": "SoilGrids 250m (ISRIC World Soil Information)",
            "source_url": "https://soilgrids.org",
            "download_date": datetime.now().isoformat(),
            "depth": depth,
            "quantile": quantile,
            "properties": metadata_list,
            "crs": "EPSG:4326",
            "resolution": "250m",
            "notes": [
                "SoilGrids provides global soil property predictions at 250m resolution",
                "Based on machine learning from soil profile data",
                "Properties: pH, nitrogen, organic carbon, sand, silt, clay, CEC, bulk density",
                "Data is freely available under CC BY 4.0 license"
            ]
        }, f, indent=2)
    print("\nMetadata saved to: {}".format(metadata_file))

print("\n" + "=" * 60)
print("SoilGrids download complete!")
print("Properties downloaded: {}".format(len(downloaded)))

if not downloaded:
    print("\nNote: Global tiles may be too large to download directly.")
    print("Alternative approaches for Phase 2:")
    print("1. Use SoilGrids API with point queries")
    print("2. Use Google Earth Engine to extract soil data")
    print("3. Use pre-processed regional datasets")
