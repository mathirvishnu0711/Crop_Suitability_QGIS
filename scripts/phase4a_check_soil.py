import pandas as pd
import numpy as np
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
df = pd.read_parquet(f'{proj}/data/processed/features/spatial_features_250m.parquet')
valid = df[df['valid_soil'] == 1]
print(f"Total rows: {len(df)}, valid_soil=1 rows: {len(valid)} ({100*len(valid)/len(df):.1f}%)")
print(f"feature_complete=1 rows: {df['feature_complete'].sum()}")

soil_cols = ['soil_ph', 'soil_nitrogen', 'soil_soc', 'soil_sand', 'soil_silt', 'soil_clay', 'soil_cec', 'soil_bulk_density']
for c in soil_cols:
    print(f"{c:20s}: min={valid[c].min():8.2f} max={valid[c].max():8.2f} mean={valid[c].mean():8.2f} median={valid[c].median():8.2f}")
