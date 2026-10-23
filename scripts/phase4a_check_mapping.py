import pandas as pd
import numpy as np
import rasterio
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
df = pd.read_parquet(f'{proj}/data/processed/features/spatial_features_250m.parquet')
with rasterio.open(f'{proj}/data/processed/masks/district_mask_250m.tif') as src:
    dm = src.read(1)
with rasterio.open(f'{proj}/data/processed/grid/analysis_grid_template_250m.tif') as src:
    t = src.transform
    grid_w = src.width
    grid_h = src.height

dm_flat = dm.ravel()
district_indices = np.where(dm_flat > 0)[0]
print(f'District linear indices: {len(district_indices)}')
print(f'df rows: {len(df)}')
print(f'cell_id match district indices: {np.all(district_indices == df["cell_id"].values)}')

# Convert first district linear index to row,col -> x,y
idx = district_indices[0]
row, col = divmod(idx, grid_w)
x, y = rasterio.transform.xy(t, row, col)
print(f'Linear idx {idx} -> row={row} col={col} x={x} y={y}')
print(f'Parquet first: x_utm={df["x_utm"].values[0]} y_utm={df["y_utm"].values[0]}')
