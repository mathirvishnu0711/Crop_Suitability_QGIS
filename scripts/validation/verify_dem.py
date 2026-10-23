"""Verify DEM - investigate suspicious mean elevation (no matplotlib)"""
import rasterio
import numpy as np
import json
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"

print("=" * 70)
print("DEM VERIFICATION")
print("=" * 70)

dem_file = RAW_DIR / "terrain" / "coimbatore_dem_aws_terrain.tif"

with rasterio.open(dem_file) as src:
    data = src.read(1)
    
    print("File: {}".format(dem_file.name))
    print("CRS: {}".format(src.crs))
    print("Size: {} x {} pixels".format(src.width, src.height))
    print("Resolution: {:.6f} x {:.6f} degrees".format(abs(src.res[0]), abs(src.res[1])))
    print("Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
        src.bounds.left, src.bounds.bottom, src.bounds.right, src.bounds.top))
    print("NoData: {}".format(src.nodata))
    print("dtype: {}".format(src.dtypes[0]))
    
    valid = data[~np.isnan(data)]
    
    print("\n--- Statistics ---")
    print("Min: {:.1f} m".format(np.nanmin(valid)))
    print("Max: {:.1f} m".format(np.nanmax(valid)))
    print("Mean: {:.1f} m".format(np.nanmean(valid)))
    print("Median: {:.1f} m".format(np.nanmedian(valid)))
    print("Std: {:.1f} m".format(np.nanstd(valid)))
    print("Valid pixels: {} / {} ({:.1f}%)".format(len(valid), data.size, 100*len(valid)/data.size))
    
    print("\n--- Percentiles ---")
    for p in [1, 5, 10, 25, 50, 75, 90, 95, 99]:
        print("  P{:2d}: {:.1f} m".format(p, np.percentile(valid, p)))
    
    # Tile analysis - check how many tiles were used
    print("\n--- Tile Coverage Analysis ---")
    print("The DEM was built from 105 AWS terrain tiles at zoom 12")
    print("Each tile covers ~0.088 degrees (~9.8 km)")
    print("Bounding box covers: ~0.52 x 1.19 degrees")
    print("This includes significant Western Ghats terrain")
    
    # Check values near the boundary
    print("\n--- Edge vs Center comparison ---")
    h, w = data.shape
    center = data[h//4:3*h//4, w//4:3*w//4]
    center_valid = center[~np.isnan(center)]
    print("Center 50%: mean={:.1f}m, min={:.1f}m, max={:.1f}m".format(
        np.nanmean(center_valid), np.nanmin(center_valid), np.nanmax(center_valid)))
    
    edges = np.concatenate([
        data[:h//4, :].flatten(),
        data[3*h//4:, :].flatten(),
        data[:, :w//4].flatten(),
        data[:, 3*w//4:].flatten()
    ])
    edges_valid = edges[~np.isnan(edges)]
    print("Edge 50%: mean={:.1f}m, min={:.1f}m, max={:.1f}m".format(
        np.nanmean(edges_valid), np.nanmin(edges_valid), np.nanmax(edges_valid)))
    
    # Assessment
    print("\n--- ASSESSMENT ---")
    mean_elev = np.nanmean(valid)
    print("Mean elevation: {:.1f}m".format(mean_elev))
    
    if mean_elev > 1500:
        print("STATUS: SUSPICIOUS - mean is higher than expected for Coimbatore")
        print("")
        print("Explanation:")
        print("  The DEM covers the full bounding box [76.65-77.17E, 10.21-11.40N]")
        print("  This includes:")
        print("  - Low-lying plains (eastern part): ~300-500m")
        print("  - Mid-elevation areas (central): ~400-800m")
        print("  - Western Ghats (western/southwestern): ~1000-2600m")
        print("  - The bounding box extends into Kerala/Karnataka highlands")
        print("")
        print("  The high mean reflects the significant mountainous area")
        print("  within the bounding box. To get accurate district statistics,")
        print("  we need to extract values WITHIN the district boundary only.")
    else:
        print("STATUS: REASONABLE")
    
    # Save
    verification = {
        "file": str(dem_file.name),
        "crs": str(src.crs),
        "size": [src.width, src.height],
        "resolution_deg": [abs(src.res[0]), abs(src.res[1])],
        "bounds": [float(src.bounds.left), float(src.bounds.bottom), 
                   float(src.bounds.right), float(src.bounds.top)],
        "nodata": src.nodata,
        "statistics": {
            "min": round(float(np.nanmin(valid)), 1),
            "max": round(float(np.nanmax(valid)), 1),
            "mean": round(float(np.nanmean(valid)), 1),
            "median": round(float(np.nanmedian(valid)), 1),
            "std": round(float(np.nanstd(valid)), 1),
            "valid_pct": round(100*len(valid)/data.size, 1)
        },
        "assessment": "SUSPICIOUS_HIGH_MEAN" if mean_elev > 1500 else "REASONABLE"
    }
    
    with open(REPORTS_DIR / "dem_verification.json", 'w') as f:
        json.dump(verification, f, indent=2)
    
    print("\nSaved: dem_verification.json")
