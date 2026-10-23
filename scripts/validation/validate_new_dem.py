"""Validate the new Copernicus DEM with comprehensive statistics"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
out_dir = os.path.join(proj, "data", "interim", "terrain")

import rasterio

# Validate the clipped DEM in geographic CRS
dem_path = os.path.join(out_dir, "coimbatore_dem_30m.tif")
dem_utm_path = os.path.join(out_dir, "coimbatore_dem_30m_utm43n.tif")

print("=" * 60)
print("COPERNICUS DEM GLO-30 VALIDATION REPORT")
print("=" * 60)

# Validate geographic version
print("\n--- Geographic CRS (EPSG:4326) ---")
with rasterio.open(dem_path) as src:
    data = src.read(1)
    nodata = src.nodata
    
    print(f"Source: Copernicus DEM GLO-30 (2023_1 release)")
    print(f"Product: COP-DEM-GLO-30-F")
    print(f"CRS: {src.crs}")
    print(f"Width: {src.width} pixels")
    print(f"Height: {src.height} pixels")
    print(f"Resolution: {src.res[0]:.6f}° × {src.res[1]:.6f}° (~{src.res[0] * 111320:.1f}m at equator)")
    print(f"NoData: {nodata}")
    print(f"Bounds: {src.bounds}")
    
    # Calculate statistics
    valid_data = data[data != nodata] if nodata is not None else data.flatten()
    valid_data = valid_data[~np.isnan(valid_data)]
    
    print(f"\nValid pixels: {len(valid_data):,} / {data.size:,} ({len(valid_data)/data.size*100:.1f}%)")
    print(f"Minimum: {valid_data.min():.1f} m")
    print(f"Maximum: {valid_data.max():.1f} m")
    print(f"Mean: {valid_data.mean():.1f} m")
    print(f"Median: {np.median(valid_data):.1f} m")
    print(f"Std Dev: {valid_data.std():.1f} m")
    
    # Percentiles
    percentiles = [5, 25, 50, 75, 95]
    p_values = np.percentile(valid_data, percentiles)
    print(f"\nElevation Percentiles:")
    for p, v in zip(percentiles, p_values):
        print(f"  P{p:02d}: {v:.1f} m")

# Validate UTM version
print("\n--- Projected CRS (EPSG:32643) ---")
with rasterio.open(dem_utm_path) as src:
    data = src.read(1)
    nodata = src.nodata
    
    print(f"CRS: {src.crs}")
    print(f"Width: {src.width} pixels")
    print(f"Height: {src.height} pixels")
    print(f"Resolution: {src.res[0]:.2f}m × {src.res[1]:.2f}m")
    print(f"Bounds: {src.bounds}")
    
    valid_data = data[data != nodata] if nodata is not None else data.flatten()
    valid_data = valid_data[~np.isnan(valid_data)]
    
    print(f"Valid pixels: {len(valid_data):,}")
    print(f"Mean: {valid_data.mean():.1f} m")
    print(f"Median: {np.median(valid_data):.1f} m")

# Compare with old DEM
print("\n" + "=" * 60)
print("COMPARISON WITH OLD DEM")
print("=" * 60)

old_dem_path = os.path.join(proj, "data", "raw", "terrain", "coimbatore_dem_fixed.tif")
with rasterio.open(old_dem_path) as src:
    old_data = src.read(1)
    old_valid = old_data[old_data != src.nodata] if src.nodata else old_data.flatten()
    old_valid = old_valid[~np.isnan(old_valid)]

print(f"\nOld DEM (AWS Terrain Tiles ~222m):")
print(f"  Mean: {old_valid.mean():.1f} m")
print(f"  Median: {np.median(old_valid):.1f} m")
print(f"  Min: {old_valid.min():.1f} m")
print(f"  Max: {old_valid.max():.1f} m")

print(f"\nNew DEM (Copernicus GLO-30 ~30m):")
print(f"  Mean: {valid_data.mean():.1f} m")
print(f"  Median: {np.median(valid_data):.1f} m")
print(f"  Min: {valid_data.min():.1f} m")
print(f"  Max: {valid_data.max():.1f} m")

print(f"\nDifference:")
print(f"  Mean: {valid_data.mean() - old_valid.mean():.1f} m")
print(f"  Median: {np.median(valid_data) - np.median(old_valid):.1f} m")
