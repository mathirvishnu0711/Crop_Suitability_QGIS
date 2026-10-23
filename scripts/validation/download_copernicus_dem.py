"""Download Copernicus DEM GLO-30 tiles for Coimbatore district"""
import subprocess
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")
os.makedirs(dem_dir, exist_ok=True)

# Coimbatore bounding box: 76.656-77.294°E, 10.220-11.405°N
# Need tiles covering: N10E076 and N11E076
# Copernicus DEM tiles are 1°x1°

tiles = [
    "Copernicus_DSM_GLO-30_N10E076.tif",
    "Copernicus_DSM_GLO-30_N11E076.tif",
]

bucket = "copernicus-dem-30m"
base_url = f"https://{bucket}.s3.amazonaws.com"

print("=== Downloading Copernicus DEM GLO-30 tiles ===")
print(f"Bucket: {bucket}")
print(f"Tiles needed: {tiles}")
print()

for tile in tiles:
    url = f"{base_url}/{tile}"
    outpath = os.path.join(dem_dir, tile)
    
    if os.path.exists(outpath):
        print(f"  Already exists: {tile}")
        continue
    
    print(f"  Downloading: {tile}")
    # Use curl to download
    cmd = f'curl -L -o "{outpath}" "{url}"'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
    
    if os.path.exists(outpath):
        size = os.path.getsize(outpath)
        print(f"    Saved: {outpath} ({size:,} bytes)")
    else:
        print(f"    FAILED: {result.stderr[:200]}")

print("\n=== Done ===")
print(f"Files in {dem_dir}:")
for f in os.listdir(dem_dir):
    fp = os.path.join(dem_dir, f)
    size = os.path.getsize(fp)
    print(f"  {f}: {size:,} bytes")
