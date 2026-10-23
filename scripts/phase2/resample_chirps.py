"""Resample CHIRPS monthly files to 250m grid"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
grid_dir = os.path.join(proj, "data", "interim", "analysis_grid_250m")
chirps_dir = os.path.join(proj, "data", "processed", "climate", "chirps_monthly_cropped")
chirps_out_dir = os.path.join(grid_dir, "chirps_monthly_250m")
os.makedirs(chirps_out_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import reproject, Resampling

# Grid parameters (must match build_250m_grid.py)
grid_res = 0.00225
minx, miny, maxx, maxy = 76.655250, 10.219500, 77.294250, 11.405250
width, height = 283, 526
target_crs = 'EPSG:4326'
target_transform = from_bounds(minx, miny, maxx, maxy, width, height)

chirps_files = sorted([f for f in os.listdir(chirps_dir) if f.endswith('.tif')])
print(f"Resampling {len(chirps_files)} CHIRPS files to 250m grid...")

for i, chirps_file in enumerate(chirps_files):
    src_path = os.path.join(chirps_dir, chirps_file)
    dst_path = os.path.join(chirps_out_dir, chirps_file.replace('.tif', '_250m.tif'))
    
    with rasterio.open(src_path) as src:
        dst_meta = src.meta.copy()
        dst_meta.update({
            'crs': target_crs,
            'transform': target_transform,
            'width': width,
            'height': height,
            'compress': 'lzw'
        })
        
        with rasterio.open(dst_path, 'w', **dst_meta) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=target_transform,
                dst_crs=target_crs,
                resampling=Resampling.bilinear
            )
    
    if (i + 1) % 12 == 0:
        print(f"  Processed {i + 1}/{len(chirps_files)}")

print(f"Done! Saved {len(chirps_files)} files to {chirps_out_dir}")
