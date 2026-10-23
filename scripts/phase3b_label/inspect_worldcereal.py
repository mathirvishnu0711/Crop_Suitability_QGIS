"""Step 1: Deep inspection of original WorldCereal rasters"""
import rasterio
import numpy as np
import json
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
wc_dir = f'{proj}/data/raw/crop_labels/worldcereal'

files = {
    'maize': 'worldcereal_2021_maize_coimbatore.tif',
    'temporary_crops': 'worldcereal_2021_temporary_crops_coimbatore.tif',
    'active_cropland': 'worldcereal_2021_active_cropland_coimbatore.tif'
}

for name, fname in files.items():
    path = os.path.join(wc_dir, fname)
    print(f'\n{"="*70}')
    print(f'FILE: {fname}')
    print(f'{"="*70}')
    
    with rasterio.open(path) as src:
        print(f'Band count: {src.count}')
        print(f'Data types: {src.dtypes}')
        print(f'CRS: {src.crs}')
        print(f'Resolution: {src.res}')
        print(f'Bounds: {src.bounds}')
        print(f'Width x Height: {src.width} x {src.height}')
        print(f'NoData (source): {src.nodata}')
        print(f'Off band: {src.get_off_band() if hasattr(src, "get_off_band") else "N/A"}')
        
        # Check all metadata/tags
        tags = src.tags()
        print(f'\nRaster tags: {tags}')
        
        for band_idx in range(1, src.count + 1):
            band_tags = src.tags(band_idx)
            print(f'\nBand {band_idx} tags: {band_tags}')
            print(f'Band {band_idx} description: {src.descriptions[band_idx-1] if src.descriptions else "None"}')
            print(f'Band {band_idx} nodata: {src.nodata}')
            print(f'Band {band_idx} dtype: {src.dtypes[band_idx-1]}')
            
            # Check scale/offset
            try:
                scale = src.scales[band_idx-1] if src.scales else None
                offset = src.offsets[band_idx-1] if src.offsets else None
                print(f'Band {band_idx} scale: {scale}')
                print(f'Band {band_idx} offset: {offset}')
            except:
                print(f'Band {band_idx} scale/offset: could not read')
            
            # Read and analyze
            data = src.read(band_idx)
            print(f'Band {band_idx} shape: {data.shape}')
            print(f'Band {band_idx} unique values: {np.unique(data)}')
            print(f'Band {band_idx} min: {data.min()}')
            print(f'Band {band_idx} max: {data.max()}')
            print(f'Band {band_idx} mean: {data.mean():.2f}')
            
            # Value distribution
            unique, counts = np.unique(data, return_counts=True)
            total = data.size
            print(f'Band {band_idx} value distribution:')
            for v, c in zip(unique, counts):
                print(f'  {v}: {c} pixels ({100*c/total:.2f}%)')
            
            # Check for scale factor in tags
            if 'SCALE' in str(band_tags).upper() or 'OFFSET' in str(band_tags).upper():
                print(f'  ** SCALE/OFFSET FOUND IN TAGS **')
