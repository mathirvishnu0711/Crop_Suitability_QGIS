"""Step 5: Validate raw WorldCereal rasters"""
import rasterio
import numpy as np
import json
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
wc_dir = f'{proj}/data/raw/crop_labels/worldcereal'

files = {
    'temporary_crops': 'worldcereal_2021_temporary_crops_coimbatore.tif',
    'maize': 'worldcereal_2021_maize_coimbatore.tif',
    'active_cropland': 'worldcereal_2021_active_cropland_coimbatore.tif'
}

results = {}

for name, fname in files.items():
    path = os.path.join(wc_dir, fname)
    print(f'\n{"="*60}')
    print(f'FILE: {fname}')
    print(f'{"="*60}')
    
    if not os.path.exists(path):
        print(f'  ERROR: File not found!')
        continue
    
    size_mb = os.path.getsize(path) / (1024*1024)
    print(f'  Size: {size_mb:.1f} MB')
    
    with rasterio.open(path) as src:
        print(f'  Bands: {src.count}')
        print(f'  Width: {src.width}')
        print(f'  Height: {src.height}')
        print(f'  CRS: {src.crs}')
        print(f'  Resolution: {src.res[0]:.6f} x {src.res[1]:.6f} degrees')
        print(f'  Bounds: {src.bounds}')
        print(f'  NoData: {src.nodata}')
        print(f'  dtype: {src.dtypes}')
        
        # Calculate native resolution in meters at equator
        res_m = src.res[0] * 111320
        print(f'  Approx resolution: {res_m:.1f}m x {res_m:.1f}m')
        
        # Read all bands
        for band_idx in range(1, src.count + 1):
            data = src.read(band_idx)
            valid = data[data != src.nodata] if src.nodata is not None else data[data != 0]
            
            print(f'\n  Band {band_idx}:')
            print(f'    Shape: {data.shape}')
            print(f'    Unique values: {np.unique(data)}')
            
            if len(valid) > 0:
                print(f'    Min: {valid.min()}')
                print(f'    Max: {valid.max()}')
                print(f'    Mean: {valid.mean():.2f}')
                print(f'    Valid pixels: {len(valid)} / {data.size} ({100*len(valid)/data.size:.1f}%)')
                
                # Count per value
                for val in np.unique(data):
                    count = (data == val).sum()
                    pct = 100 * count / data.size
                    print(f'    Value {val}: {count} pixels ({pct:.1f}%)')
            
            # Store band info
            band_key = f'band_{band_idx}'
            if band_key not in results:
                results[band_key] = {}
            results[band_key]['file'] = fname
            results[band_key]['band'] = band_idx
            results[band_key]['shape'] = list(data.shape)
            results[band_key]['unique_values'] = [int(v) for v in np.unique(data)]
            results[band_key]['nodata'] = src.nodata
            results[band_key]['crs'] = str(src.crs)
            results[band_key]['resolution_deg'] = src.res[0]
            results[band_key]['bounds'] = [src.bounds.left, src.bounds.bottom, src.bounds.right, src.bounds.top]

# Save validation results
validation_path = os.path.join(wc_dir, 'raw_validation_results.json')
with open(validation_path, 'w') as f:
    json.dump(results, f, indent=2)
print(f'\nSaved validation results: {validation_path}')
