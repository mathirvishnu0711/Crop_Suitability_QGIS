import pandas as pd
import numpy as np
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
df = pd.read_parquet(f'{proj}/data/processed/labels/maize/maize_label_evidence.parquet')

maize = df['maize_fraction'].values
conf = df['maize_confidence_mean'].values

maize_pos = df[maize > 0]
print(f'Cells with maize > 0: {len(maize_pos)}')
print(f'  Confidence NaN: {maize_pos["maize_confidence_mean"].isna().sum()}')
print(f'  Confidence non-NaN: {maize_pos["maize_confidence_mean"].notna().sum()}')

valid_conf = maize_pos['maize_confidence_mean'].dropna()
if len(valid_conf) > 0:
    print(f'  Confidence min: {valid_conf.min():.2f}')
    print(f'  Confidence max: {valid_conf.max():.2f}')
    print(f'  Confidence mean: {valid_conf.mean():.2f}')
    for q in [5, 25, 50, 75, 90, 95, 99]:
        print(f'  P{q}: {np.percentile(valid_conf, q):.2f}')
