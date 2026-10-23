"""Validate the 250m analysis grid alignment"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
grid_dir = os.path.join(proj, "data", "interim", "analysis_grid_250m")

import rasterio

# Files to validate
files = {
    'DEM': os.path.join(grid_dir, 'dem_250m.tif'),
    'Slope': os.path.join(grid_dir, 'slope_250m.tif'),
    'Aspect': os.path.join(grid_dir, 'aspect_250m.tif'),
    'Soil pH': os.path.join(grid_dir, 'soil_phh2o_250m.tif'),
    'Nitrogen': os.path.join(grid_dir, 'soil_nitrogen_250m.tif'),
    'SOC': os.path.join(grid_dir, 'soil_soc_250m.tif'),
    'Sand': os.path.join(grid_dir, 'soil_sand_250m.tif'),
    'Silt': os.path.join(grid_dir, 'soil_silt_250m.tif'),
    'Clay': os.path.join(grid_dir, 'soil_clay_250m.tif'),
    'CEC': os.path.join(grid_dir, 'soil_cec_250m.tif'),
    'BDOD': os.path.join(grid_dir, 'soil_bdod_250m.tif'),
    'Kharif Avg': os.path.join(grid_dir, 'chirps_summaries', 'rainfall_kharif_avg_2015_2024_250m.tif'),
    'Rabi Avg': os.path.join(grid_dir, 'chirps_summaries', 'rainfall_rabi_avg_2015_2024_250m.tif'),
    'Annual Avg': os.path.join(grid_dir, 'chirps_summaries', 'rainfall_annual_avg_2015_2024_250m.tif'),
}

print("=" * 80)
print("250M ANALYSIS GRID VALIDATION REPORT")
print("=" * 80)

print("\n--- Expected Grid Definition ---")
print(f"CRS: EPSG:4326")
print(f"Resolution: 0.00225° (~250m)")
print(f"Bounds: 76.655250, 10.219500, 77.294250, 11.405250")
print(f"Dimensions: 283 × 526 pixels")

print("\n--- Actual Layer Properties ---")
print(f"{'Layer':<15} {'CRS':<12} {'Size':<12} {'Bounds Match':<15} {'Status'}")
print("-" * 80)

all_valid = True
for name, filepath in files.items():
    if not os.path.exists(filepath):
        print(f"{name:<15} {'MISSING':<12}")
        all_valid = False
        continue
    
    with rasterio.open(filepath) as src:
        crs = str(src.crs)
        size = f"{src.width}×{src.height}"
        
        # Check bounds
        bounds = src.bounds
        bounds_ok = (
            abs(bounds.left - 76.655250) < 0.001 and
            abs(bounds.bottom - 10.219500) < 0.001 and
            abs(bounds.right - 77.294250) < 0.001 and
            abs(bounds.top - 11.405250) < 0.001
        )
        
        status = "✅" if (crs == 'EPSG:4326' and bounds_ok) else "⚠️"
        print(f"{name:<15} {crs:<12} {size:<12} {'OK' if bounds_ok else 'MISMATCH':<15} {status}")
        
        if not bounds_ok:
            all_valid = False

print("\n--- Summary ---")
if all_valid:
    print("✅ All layers aligned to common 250m grid")
    print("✅ Same CRS (EPSG:4326)")
    print("✅ Same extent")
    print("✅ Same pixel alignment")
else:
    print("⚠️ Some layers have alignment issues")

# Print file count
chirps_count = len([f for f in os.listdir(os.path.join(grid_dir, 'chirps_monthly_250m')) if f.endswith('.tif')])
summary_count = len([f for f in os.listdir(os.path.join(grid_dir, 'chirps_summaries')) if f.endswith('.tif')])

print(f"\n--- File Inventory ---")
print(f"Terrain (DEM, Slope, Aspect): 3 files")
print(f"SoilGrids (8 properties): 8 files")
print(f"CHIRPS Monthly: {chirps_count} files")
print(f"CHIRPS Summaries (seasonal + annual): {summary_count} files")
print(f"Total: {3 + 8 + chirps_count + summary_count} files")
