"""Create CHIRPS seasonal and annual rainfall summaries"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
chirps_dir = os.path.join(proj, "data", "interim", "analysis_grid_250m", "chirps_monthly_250m")
summary_dir = os.path.join(proj, "data", "interim", "analysis_grid_250m", "chirps_summaries")
os.makedirs(summary_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds

# Grid parameters
grid_res = 0.00225
minx, miny, maxx, maxy = 76.655250, 10.219500, 77.294250, 11.405250
width, height = 283, 526
target_transform = from_bounds(minx, miny, maxx, maxy, width, height)

# Get metadata from first CHIRPS file
first_file = sorted([f for f in os.listdir(chirps_dir) if f.endswith('.tif')])[0]
with rasterio.open(os.path.join(chirps_dir, first_file)) as src:
    meta = src.meta.copy()
    meta.update({
        'transform': target_transform,
        'width': width,
        'height': height,
        'compress': 'lzw'
    })

# Load all monthly files
print("Loading monthly CHIRPS files...")
monthly_data = {}
for f in sorted(os.listdir(chirps_dir)):
    if f.endswith('.tif'):
        # Parse filename: chirps-v2.0.YYYY.MM_250m.tif
        base = f.replace('_250m.tif', '')
        parts = base.split('.')
        year = int(parts[2])
        month = int(parts[3])
        
        with rasterio.open(os.path.join(chirps_dir, f)) as src:
            data = src.read(1)
            data[data < 0] = 0  # Set nodata to 0
            monthly_data[(year, month)] = data

print(f"Loaded {len(monthly_data)} monthly files")

# Tamil Nadu agricultural seasons:
# Kharif (SW Monsoon): June-September (JJAS)
# Rabi (NE Monsoon): October-December (OND)
# Summer: January-May (JFMAM)
# Annual: January-December

# Kharif: June-September
print("\n=== Kharif (JJAS: Jun-Sep) ===")
for year in range(2015, 2025):
    stack = []
    for month in [6, 7, 8, 9]:
        if (year, month) in monthly_data:
            stack.append(monthly_data[(year, month)])
    
    if len(stack) == 4:
        kharif = np.sum(stack, axis=0)
        outpath = os.path.join(summary_dir, f"rainfall_kharif_{year}_250m.tif")
        with rasterio.open(outpath, 'w', **meta) as dst:
            dst.write(kharif.astype(np.float32), 1)
        print(f"  {year}: mean={kharif.mean():.1f}mm, max={kharif.max():.1f}mm")

# Rabi: October-December
print("\n=== Rabi (OND: Oct-Dec) ===")
for year in range(2015, 2025):
    stack = []
    for month in [10, 11, 12]:
        if (year, month) in monthly_data:
            stack.append(monthly_data[(year, month)])
    
    if len(stack) == 3:
        rabi = np.sum(stack, axis=0)
        outpath = os.path.join(summary_dir, f"rainfall_rabi_{year}_250m.tif")
        with rasterio.open(outpath, 'w', **meta) as dst:
            dst.write(rabi.astype(np.float32), 1)
        print(f"  {year}: mean={rabi.mean():.1f}mm, max={rabi.max():.1f}mm")

# Summer: January-May
print("\n=== Summer (JFMAM: Jan-May) ===")
for year in range(2015, 2025):
    stack = []
    for month in [1, 2, 3, 4, 5]:
        if (year, month) in monthly_data:
            stack.append(monthly_data[(year, month)])
    
    if len(stack) == 5:
        summer = np.sum(stack, axis=0)
        outpath = os.path.join(summary_dir, f"rainfall_summer_{year}_250m.tif")
        with rasterio.open(outpath, 'w', **meta) as dst:
            dst.write(summer.astype(np.float32), 1)
        print(f"  {year}: mean={summer.mean():.1f}mm, max={summer.max():.1f}mm")

# Annual: January-December
print("\n=== Annual ===")
for year in range(2015, 2025):
    stack = []
    for month in range(1, 13):
        if (year, month) in monthly_data:
            stack.append(monthly_data[(year, month)])
    
    if len(stack) == 12:
        annual = np.sum(stack, axis=0)
        outpath = os.path.join(summary_dir, f"rainfall_annual_{year}_250m.tif")
        with rasterio.open(outpath, 'w', **meta) as dst:
            dst.write(annual.astype(np.float32), 1)
        print(f"  {year}: mean={annual.mean():.1f}mm, max={annual.max():.1f}mm")

# 10-year averages
print("\n=== 10-Year Averages (2015-2024) ===")
kharif_avg = np.zeros((height, width), dtype=np.float32)
rabi_avg = np.zeros((height, width), dtype=np.float32)
summer_avg = np.zeros((height, width), dtype=np.float32)
annual_avg = np.zeros((height, width), dtype=np.float32)

kharif_count = rabi_count = summer_count = annual_count = 0

for year in range(2015, 2025):
    # Kharif
    stack = [monthly_data[(year, m)] for m in [6, 7, 8, 9] if (year, m) in monthly_data]
    if len(stack) == 4:
        kharif_avg += np.sum(stack, axis=0)
        kharif_count += 1
    
    # Rabi
    stack = [monthly_data[(year, m)] for m in [10, 11, 12] if (year, m) in monthly_data]
    if len(stack) == 3:
        rabi_avg += np.sum(stack, axis=0)
        rabi_count += 1
    
    # Summer
    stack = [monthly_data[(year, m)] for m in [1, 2, 3, 4, 5] if (year, m) in monthly_data]
    if len(stack) == 5:
        summer_avg += np.sum(stack, axis=0)
        summer_count += 1
    
    # Annual
    stack = [monthly_data[(year, m)] for m in range(1, 13) if (year, m) in monthly_data]
    if len(stack) == 12:
        annual_avg += np.sum(stack, axis=0)
        annual_count += 1

kharif_avg /= kharif_count
rabi_avg /= rabi_count
summer_avg /= summer_count
annual_avg /= annual_count

# Save averages
for name, data in [("kharif", kharif_avg), ("rabi", rabi_avg), ("summer", summer_avg), ("annual", annual_avg)]:
    outpath = os.path.join(summary_dir, f"rainfall_{name}_avg_2015_2024_250m.tif")
    with rasterio.open(outpath, 'w', **meta) as dst:
        dst.write(data.astype(np.float32), 1)
    print(f"  {name} avg: mean={data.mean():.1f}mm, max={data.max():.1f}mm")

print("\n=== Done! ===")
print(f"Files saved to: {summary_dir}")
