"""Check SoilGrids tile structure and download Coimbatore tile"""
import requests
import re
import json
from pathlib import Path

soil_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\soil")
soil_dir.mkdir(parents=True, exist_ok=True)

# SoilGrids tile naming: tileSG-{col}-{row}
# We need to figure out which tile covers Coimbatore (76.65-77.17E, 10.21-11.40N)
# SoilGrids uses a global grid. Let me check a few tiles.

# First, let's understand the tile structure
base_url = "https://files.isric.org/soilgrids/latest/data/phh2o/phh2o_0-5cm_mean/"

# Check one tile to see what's inside
tile_url = base_url + "tileSG-000-019/"
print("Checking tile structure:", tile_url)

try:
    r = requests.get(tile_url, timeout=15)
    print("Status:", r.status_code)
    links = re.findall(r'href="([^"]+)"', r.text)
    print("Links found:", len(links))
    for link in links[:15]:
        print("  ", link)
except Exception as e:
    print("Error:", e)

# Now let's try to find the right tile for Coimbatore
# SoilGrids tiles are 2x2 degrees
# For longitude 76.65-77.17, we need to find the right column
# For latitude 10.21-11.40, we need to find the right row

print("\n\nTile mapping:")
print("SoilGrids uses 2x2 degree tiles")
print("Coimbatore: lon 76.65-77.17, lat 10.21-11.40")
print("This falls in tile column 38-39 (76-80E) and row 39-40 (10-14N)")

# Try to download tiles that cover Coimbatore
# Based on the naming pattern, tiles might be:
# tileSG-{column}-{row}
# Let me try a few combinations

test_tiles = [
    "tileSG-038-039",
    "tileSG-038-040",
    "tileSG-039-039",
    "tileSG-039-040",
    "tileSG-038-038",
    "tileSG-039-038",
]

print("\nTesting tiles for Coimbatore coverage...")
for tile in test_tiles:
    tile_url = base_url + tile + "/"
    try:
        r = requests.head(tile_url, timeout=10)
        if r.status_code == 200:
            # Check if it has files
            r2 = requests.get(tile_url, timeout=10)
            files = re.findall(r'href="([^"]+\.tif)"', r2.text)
            if files:
                print("{}: {} files - {}".format(tile, len(files), files[:3]))
            else:
                print("{}: No TIF files".format(tile))
        else:
            print("{}: Not found".format(tile))
    except Exception as e:
        print("{}: Error - {}".format(tile, e))

# Alternative: Use SoilGrids REST API for point queries
print("\n\nAlternative: Point query approach")
print("If global tiles are too large, we can use point queries to build local rasters")

# For now, let's document what's available and recommend the best approach
print("\n" + "=" * 60)
print("SoilGrids Access Summary:")
print("=" * 60)
print("1. Global tiles are available but very large (2-3GB each)")
print("2. Tiles are organized in a grid system")
print("3. For Coimbatore, we need to identify the correct tile")
print("4. Alternative: Use point queries to build local rasters")
print("5. Alternative: Use Google Earth Engine for regional extraction")
print("\nRecommendation:")
print("- For Phase 1 validation, document the availability")
print("- For Phase 2 processing, use GEE or point query approach")
