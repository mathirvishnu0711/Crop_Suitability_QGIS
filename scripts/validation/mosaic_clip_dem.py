"""Mosaic and clip Copernicus DEM to Coimbatore district boundary"""
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")
out_dir = os.path.join(proj, "data", "interim", "terrain")
os.makedirs(out_dir, exist_ok=True)

# Input tiles
tiles = [
    os.path.join(dem_dir, "Copernicus_DSM_10_N10_00_E076_00_DEM.tif"),
    os.path.join(dem_dir, "Copernicus_DSM_10_N11_00_E076_00_DEM.tif"),
]

# Output files
mosaic_path = os.path.join(out_dir, "copernicus_glo30_mosaic.tif")
clipped_path = os.path.join(out_dir, "coimbatore_dem_30m.tif")
clipped_utm_path = os.path.join(out_dir, "coimbatore_dem_30m_utm43n.tif")

# Boundary file
boundary = os.path.join(proj, "data", "raw", "boundary", "coimbatore_district_official.gpkg")

print("=== Step 1: Mosaic tiles ===")
# Use GDAL VRT to mosaic
vrt_path = os.path.join(out_dir, "copernicus_glo30_mosaic.vrt")

# Create VRT
cmd = f'gdalbuildvrt "{vrt_path}" "{tiles[0]}" "{tiles[1]}"'
print(f"  Running: {cmd}")
os.system(cmd)

# Convert VRT to GeoTIFF
cmd = f'gdal_translate -of GTiff -co COMPRESS=LZW "{vrt_path}" "{mosaic_path}"'
print(f"  Running: gdal_translate to GeoTIFF")
os.system(cmd)

if os.path.exists(mosaic_path):
    size = os.path.getsize(mosaic_path)
    print(f"  Mosaic created: {mosaic_path} ({size:,} bytes)")
else:
    print("  ERROR: Mosaic creation failed")
    sys.exit(1)

print("\n=== Step 2: Clip to district boundary ===")
cmd = f'gdalwarp -cutline "{boundary}" -crop_to_cutline -dstnodata -9999 -co COMPRESS=LZW "{mosaic_path}" "{clipped_path}"'
print(f"  Running: gdalwarp with cutline")
os.system(cmd)

if os.path.exists(clipped_path):
    size = os.path.getsize(clipped_path)
    print(f"  Clipped DEM created: {clipped_path} ({size:,} bytes)")
else:
    print("  ERROR: Clipping failed")
    sys.exit(1)

print("\n=== Step 3: Reproject to EPSG:32643 ===")
cmd = f'gdalwarp -t_srs EPSG:32643 -dstnodata -9999 -co COMPRESS=LZW "{clipped_path}" "{clipped_utm_path}"'
print(f"  Running: gdalwarp to UTM 43N")
os.system(cmd)

if os.path.exists(clipped_utm_path):
    size = os.path.getsize(clipped_utm_path)
    print(f"  UTM DEM created: {clipped_utm_path} ({size:,} bytes)")
else:
    print("  ERROR: Reprojection failed")

print("\n=== Done ===")
