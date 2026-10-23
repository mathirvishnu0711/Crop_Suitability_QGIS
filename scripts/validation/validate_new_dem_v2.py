"""Validate the new Copernicus DEM - fixed nodata handling"""
import os
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
out_dir = os.path.join(proj, "data", "interim", "terrain")

import rasterio

dem_path = os.path.join(out_dir, "coimbatore_dem_30m.tif")
dem_utm_path = os.path.join(out_dir, "coimbatore_dem_30m_utm43n.tif")

print("=" * 60)
print("COPERNICUS DEM GLO-30 VALIDATION REPORT")
print("=" * 60)

print("\n--- Geographic CRS (EPSG:4326) ---")
with rasterio.open(dem_path) as src:
    data = src.read(1)
    
    # Exclude nodata (-9999) and any negative elevations that are clearly invalid
    valid_mask = (data > -9000) & (~np.isnan(data))
    valid_data = data[valid_mask]
    
    print(f"Source: Copernicus DEM GLO-30 (COP-DEM-GLO-30-F, 2023_1 release)")
    print(f"Provider: ESA via OpenTopography")
    print(f"CRS: {src.crs}")
    print(f"Dimensions: {src.width} × {src.height} pixels")
    print(f"Resolution: {src.res[0]:.6f}° (~{src.res[0] * 111320:.1f}m)")
    print(f"Bounds: {src.bounds}")
    
    total_pixels = data.size
    nodata_pixels = total_pixels - len(valid_data)
    
    print(f"\nTotal pixels: {total_pixels:,}")
    print(f"Valid pixels: {len(valid_data):,} ({len(valid_data)/total_pixels*100:.1f}%)")
    print(f"Nodata pixels: {nodata_pixels:,} ({nodata_pixels/total_pixels*100:.1f}%)")
    
    print(f"\n--- Elevation Statistics (valid pixels only) ---")
    print(f"Minimum: {valid_data.min():.1f} m")
    print(f"Maximum: {valid_data.max():.1f} m")
    print(f"Mean: {valid_data.mean():.1f} m")
    print(f"Median: {np.median(valid_data):.1f} m")
    print(f"Std Dev: {valid_data.std():.1f} m")
    
    percentiles = [5, 10, 25, 50, 75, 90, 95]
    p_values = np.percentile(valid_data, percentiles)
    print(f"\nElevation Percentiles:")
    for p, v in zip(percentiles, p_values):
        print(f"  P{p:02d}: {v:.1f} m")

print("\n" + "=" * 60)
print("COMPARISON WITH OLD DEM")
print("=" * 60)

old_dem_path = os.path.join(proj, "data", "raw", "terrain", "coimbatore_dem_fixed.tif")
with rasterio.open(old_dem_path) as src:
    old_data = src.read(1)
    old_nodata = src.nodata
    if old_nodata is not None:
        old_valid = old_data[old_data != old_nodata]
    else:
        old_valid = old_data.flatten()
    old_valid = old_valid[~np.isnan(old_valid)]

print(f"\nOld DEM (AWS Terrain Tiles, ~222m):")
print(f"  Mean:   {old_valid.mean():.1f} m")
print(f"  Median: {np.median(old_valid):.1f} m")
print(f"  Min:    {old_valid.min():.1f} m")
print(f"  Max:    {old_valid.max():.1f} m")

print(f"\nNew DEM (Copernicus GLO-30, ~30m):")
print(f"  Mean:   {valid_data.mean():.1f} m")
print(f"  Median: {np.median(valid_data):.1f} m")
print(f"  Min:    {valid_data.min():.1f} m")
print(f"  Max:    {valid_data.max():.1f} m")

print(f"\nDifference (new - old):")
print(f"  Mean:   {valid_data.mean() - old_valid.mean():.1f} m")
print(f"  Median: {np.median(valid_data) - np.median(old_valid):.1f} m")
print(f"  Min:    {valid_data.min() - old_valid.min():.1f} m")
print(f"  Max:    {valid_data.max() - old_valid.max():.1f} m")

# Sample points sanity check
print("\n" + "=" * 60)
print("SAMPLE POINT VALIDATION")
print("=" * 60)

with rasterio.open(dem_utm_path) as src:
    utm_data = src.read(1)
    utm_valid = utm_data[utm_data > -9000]
    utm_transform = src.transform

# Known locations in EPSG:4326 → sample from geographic DEM
with rasterio.open(dem_path) as src:
    geo_data = src.read(1)
    geo_transform = src.transform
    
    locations = [
        ("Coimbatore City Center", 76.9558, 11.0168),
        ("Pollachi", 77.0023, 10.6588),
        ("Mettupalayam", 76.9389, 11.2986),
        ("Valparai", 76.9494, 10.3263),
        ("Tiruppur", 77.3411, 11.1085),
        ("Karur", 78.0774, 10.9584),
    ]
    
    for name, lon, lat in locations:
        row, col = rasterio.transform.rowcol(geo_transform, lon, lat)
        if 0 <= row < geo_data.shape[0] and 0 <= col < geo_data.shape[1]:
            elev = geo_data[row, col]
            if elev > -9000:
                print(f"  {name}: {elev:.1f} m")
            else:
                print(f"  {name}: NODATA")
        else:
            print(f"  {name}: OUT OF BOUNDS")
