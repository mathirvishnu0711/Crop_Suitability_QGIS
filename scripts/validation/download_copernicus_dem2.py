"""Download Copernicus DEM GLO-30 tiles for Coimbatore using Python"""
import urllib.request
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")
os.makedirs(dem_dir, exist_ok=True)

# The correct tile naming for Copernicus DEM on AWS S3
# Format: Copernicus_DSM_GLO-30_N{lat}E{lon}.tif
# Coimbatore bbox: 76.656-77.294°E, 10.220-11.405°N
# Need tiles: N10E076 and N11E076

bucket = "copernicus-dem-30m"

# Try different URL patterns
tile_patterns = [
    f"https://{bucket}.s3.amazonaws.com/Copernicus_DSM_GLO-30_N10E076.tif",
    f"https://{bucket}.s3.eu-central-1.amazonaws.com/Copernicus_DSM_GLO-30_N10E076.tif",
    f"https://s3.amazonaws.com/{bucket}/Copernicus_DSM_GLO-30_N10E076.tif",
    f"https://{bucket}.s3.amazonaws.com/Copernicus_DSM_GLO-30/GLO-30/N10E076/Copernicus_DSM_GLO-30_N10E076.tif",
]

print("Testing URL patterns for Copernicus DEM:")
for url in tile_patterns:
    print(f"\nTrying: {url[:80]}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"  Status: {resp.status}, Size: {resp.headers.get('Content-Length', 'unknown')}")
            if resp.status == 200:
                # Check if it's actually a GeoTIFF
                data = resp.read(100)
                if b'GeoTIFF' in data or b'MM\x00' in data:
                    print("  -> Looks like a GeoTIFF!")
                else:
                    print(f"  -> First bytes: {data[:20]}")
    except Exception as e:
        print(f"  Error: {e}")

# Also try the OpenTopography API
print("\n\n=== Trying OpenTopography API ===")
ot_url = "https://portal.opentopography.org/API/globaldem?demType=COP30&south=10.22&north=11.41&west=76.65&east=77.30&outputFormat=GTiff&API_Key=demo"
print(f"URL: {ot_url[:100]}...")
try:
    req = urllib.request.Request(ot_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
        print(f"  Downloaded: {len(data):,} bytes")
        if len(data) > 10000:  # Likely actual DEM data
            outpath = os.path.join(dem_dir, "copernicus_glo30_coimbatore.tif")
            with open(outpath, 'wb') as f:
                f.write(data)
            print(f"  Saved to: {outpath}")
except Exception as e:
    print(f"  Error: {e}")
