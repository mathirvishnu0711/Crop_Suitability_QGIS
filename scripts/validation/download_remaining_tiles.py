"""Download additional Copernicus DEM tiles for E077"""
import boto3
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")

# OpenTopography S3 credentials
endpoint_url = "https://opentopography.s3.sdsc.edu"
access_key = "raster"
secret_key = "raster-1B7Kvi"
bucket_name = "raster"

# Additional tiles needed for E077
tiles = [
    "COP30/COP30_hh/Copernicus_DSM_10_N10_00_E077_00_DEM.tif",
    "COP30/COP30_hh/Copernicus_DSM_10_N11_00_E077_00_DEM.tif",
]

print("=== Downloading additional Copernicus DEM tiles ===")
s3 = boto3.client(
    's3',
    endpoint_url=endpoint_url,
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name='us-east-1'
)

for tile_key in tiles:
    tile_name = os.path.basename(tile_key)
    outpath = os.path.join(dem_dir, tile_name)
    
    if os.path.exists(outpath) and os.path.getsize(outpath) > 100000:
        print(f"  Already exists: {tile_name} ({os.path.getsize(outpath):,} bytes)")
        continue
    
    print(f"  Downloading: {tile_name}")
    try:
        s3.download_file(bucket_name, tile_key, outpath)
        size = os.path.getsize(outpath)
        print(f"    Saved: {outpath} ({size:,} bytes)")
    except Exception as e:
        print(f"    Error: {e}")

print("\n=== All tiles in directory ===")
for f in sorted(os.listdir(dem_dir)):
    fp = os.path.join(dem_dir, f)
    if os.path.isfile(fp) and f.endswith('.tif'):
        size = os.path.getsize(fp)
        print(f"  {f}: {size:,} bytes")
