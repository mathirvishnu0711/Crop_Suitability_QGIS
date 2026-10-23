"""Fix DEM aspect ratio and validate"""
import rasterio
import numpy as np
import json
from pathlib import Path
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.warp import calculate_default_transform, reproject, Resampling

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "terrain"
REPORTS_DIR = PROJECT_ROOT / "reports"

print("=" * 70)
print("FIXING DEM ASPECT RATIO")
print("=" * 70)

# Load original DEM
old_file = RAW_DIR / "coimbatore_dem_aws_terrain.tif"

with rasterio.open(old_file) as src:
    old_data = src.read(1)
    old_bounds = src.bounds
    old_crs = src.crs
    
    print("Original DEM:")
    print("  CRS: {}".format(old_crs))
    print("  Size: {} x {}".format(src.width, src.height))
    print("  Resolution: {:.6f} x {:.6f} degrees".format(abs(src.res[0]), abs(src.res[1])))
    print("  Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
        old_bounds.left, old_bounds.bottom, old_bounds.right, old_bounds.top))
    
    # The issue: resolution is 0.002037 x 0.004641 (non-square)
    # This is because we used fixed 256x256 output size
    # Fix: Reproject to equal-area or resample to square pixels
    
    # Option 1: Resample to square pixels in WGS84
    # Target resolution: use the smaller pixel size
    target_res = min(abs(src.res[0]), abs(src.res[1]))
    
    # Calculate new dimensions
    width = int((old_bounds.right - old_bounds.left) / target_res)
    height = int((old_bounds.top - old_bounds.bottom) / target_res)
    
    print("\nNew dimensions: {} x {} pixels".format(width, height))
    print("New resolution: {:.6f} degrees (~{:.0f}m)".format(target_res, 
        target_res * 111000 * np.cos(np.radians(11))))
    
    # Create new transform
    new_transform = from_bounds(
        old_bounds.left, old_bounds.bottom, 
        old_bounds.right, old_bounds.top,
        width, height
    )
    
    # Resample data
    new_data = np.full((height, width), np.nan, dtype=np.float32)
    
    # Calculate pixel centers
    for row in range(height):
        for col in range(width):
            # Get the geographic coordinates of this pixel
            x = old_bounds.left + (col + 0.5) * target_res
            y = old_bounds.top - (row + 0.5) * target_res
            
            # Find corresponding pixel in old data
            old_col = int((x - old_bounds.left) / abs(src.res[0]))
            old_row = int((old_bounds.top - y) / abs(src.res[1]))
            
            if 0 <= old_row < src.height and 0 <= old_col < src.width:
                new_data[row, col] = old_data[old_row, old_col]
    
    # Save fixed DEM
    new_file = RAW_DIR / "coimbatore_dem_fixed.tif"
    
    with rasterio.open(
        new_file, 'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype='float32',
        crs=old_crs,
        transform=new_transform,
        nodata=np.nan,
        compress='lzw'
    ) as dst:
        dst.write(new_data, 1)
    
    print("\nSaved fixed DEM: {}".format(new_file))
    
    # Validate
    with rasterio.open(new_file) as src2:
        data = src2.read(1)
        valid = data[~np.isnan(data)]
        
        print("\n--- Fixed DEM Statistics ---")
        print("CRS: {}".format(src2.crs))
        print("Size: {} x {}".format(src2.width, src2.height))
        print("Resolution: {:.6f} x {:.6f} degrees".format(abs(src2.res[0]), abs(src2.res[1])))
        print("Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
            src2.bounds.left, src2.bounds.bottom, src2.bounds.right, src2.bounds.top))
        print("Min: {:.1f} m".format(np.nanmin(valid)))
        print("Max: {:.1f} m".format(np.nanmax(valid)))
        print("Mean: {:.1f} m".format(np.nanmean(valid)))
        print("Median: {:.1f} m".format(np.nanmedian(valid)))
        print("Std: {:.1f} m".format(np.nanstd(valid)))
        print("Valid pixels: {:.1f}%".format(100 * len(valid) / data.size))
        
        # Percentiles
        for p in [1, 5, 25, 50, 75, 95, 99]:
            print("  P{:2d}: {:.1f} m".format(p, np.percentile(valid, p)))
    
    # Save metadata
    meta = {
        "file": str(new_file.name),
        "source": "AWS Terrain Tiles (resampled to square pixels)",
        "crs": "EPSG:4326",
        "resolution_deg": round(target_res, 6),
        "resolution_m": round(target_res * 111000 * np.cos(np.radians(11)), 0),
        "size": [width, height],
        "bounds": [float(old_bounds.left), float(old_bounds.bottom), 
                   float(old_bounds.right), float(old_bounds.top)],
        "statistics": {
            "min": round(float(np.nanmin(valid)), 1),
            "max": round(float(np.nanmax(valid)), 1),
            "mean": round(float(np.nanmean(valid)), 1),
            "median": round(float(np.nanmedian(valid)), 1),
            "std": round(float(np.nanstd(valid)), 1)
        },
        "fix_applied": "Resampled to square pixels"
    }
    
    with open(REPORTS_DIR / "dem_fixed_metadata.json", 'w') as f:
        json.dump(meta, f, indent=2)
    
    print("\nMetadata saved.")
