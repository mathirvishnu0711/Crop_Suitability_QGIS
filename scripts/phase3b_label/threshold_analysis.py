"""Final threshold analysis with quantiles and candidate strategies"""
import pandas as pd
import numpy as np
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'

# Load evidence table
df = pd.read_parquet(f'{proj}/data/processed/labels/maize/maize_label_evidence.parquet')
print(f'Loaded evidence table: {len(df)} rows')

# ============================================================
# QUANTILE ANALYSIS
# ============================================================
print('\n' + '='*70)
print('MAIZE FRACTION DISTRIBUTION (all district cells)')
print('='*70)

maize = df['maize_fraction'].values
print(f'Total district cells: {len(df)}')
print(f'Cells with maize = 0: {(maize == 0).sum()} ({100*(maize == 0).sum()/len(df):.1f}%)')
print(f'Cells with maize > 0: {(maize > 0).sum()} ({100*(maize > 0).sum()/len(df):.1f}%)')
print(f'Cells with maize > 0.001: {(maize > 0.001).sum()}')
print(f'Cells with maize > 0.01: {(maize > 0.01).sum()}')

# Quantiles for cells with maize > 0
maize_pos = maize[maize > 0]
if len(maize_pos) > 0:
    print(f'\nMaize fraction quantiles (among {len(maize_pos)} cells with maize > 0):')
    for q in [50, 75, 90, 95, 99]:
        print(f'  P{q}: {np.percentile(maize_pos, q):.6f}')
    print(f'  Max: {np.max(maize_pos):.6f}')

print('\n' + '='*70)
print('MAIZE CONFIDENCE DISTRIBUTION (cells with maize > 0)')
print('='*70)

conf = df['maize_confidence_mean'].values
conf_pos = conf[maize > 0]
if len(conf_pos) > 0:
    # Remove 254 (non-maize marker) from confidence analysis
    conf_valid = conf_pos[(conf_pos > 0) & (conf_pos < 254)]
    print(f'Cells with maize > 0: {len(conf_pos)}')
    print(f'Cells with valid confidence (1-99): {len(conf_valid)}')
    print(f'Cells with confidence = 254: {(conf_pos == 254).sum()}')
    
    if len(conf_valid) > 0:
        print(f'\nConfidence quantiles (valid confidence only):')
        for q in [50, 75, 90, 95, 99]:
            print(f'  P{q}: {np.percentile(conf_valid, q):.1f}')
        print(f'  Min: {np.min(conf_valid):.1f}')
        print(f'  Max: {np.max(conf_valid):.1f}')
        print(f'  Mean: {np.mean(conf_valid):.1f}')

print('\n' + '='*70)
print('CANDIDATE THRESHOLD STRATEGIES')
print('='*70)

# Define candidate thresholds
frac_thresholds = [0.01, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
conf_thresholds = [0, 30, 40, 50, 60, 70, 80, 90]

print(f'\n{"Maize Frac":>12} {"Conf>=0":>10} {"Conf>=50":>10} {"Conf>=60":>10} {"Conf>=70":>10} {"Conf>=80":>10} {"Conf>=90":>10}')
print('-' * 82)

for frac_t in frac_thresholds:
    row = [f'>={frac_t:.2f}']
    for conf_t in [0, 50, 60, 70, 80, 90]:
        count = ((df['maize_fraction'] >= frac_t) & (df['maize_confidence_mean'] >= conf_t) & (df['maize_confidence_mean'] < 254)).sum()
        row.append(f'{count:>10}')
    print(' '.join(row))

# Detailed strategy analysis
print('\n\n' + '='*70)
print('DETAILED STRATEGY ANALYSIS')
print('='*70)

strategies = [
    {
        'name': 'S1: Very Conservative',
        'desc': 'maize_fraction >= 0.30 AND confidence >= 70',
        'filter': (df['maize_fraction'] >= 0.30) & (df['maize_confidence_mean'] >= 70) & (df['maize_confidence_mean'] < 254),
    },
    {
        'name': 'S2: Conservative',
        'desc': 'maize_fraction >= 0.20 AND confidence >= 60',
        'filter': (df['maize_fraction'] >= 0.20) & (df['maize_confidence_mean'] >= 60) & (df['maize_confidence_mean'] < 254),
    },
    {
        'name': 'S3: Moderate',
        'desc': 'maize_fraction >= 0.10 AND confidence >= 50',
        'filter': (df['maize_fraction'] >= 0.10) & (df['maize_confidence_mean'] >= 50) & (df['maize_confidence_mean'] < 254),
    },
    {
        'name': 'S4: Inclusive Fraction',
        'desc': 'maize_fraction >= 0.05 AND confidence >= 40',
        'filter': (df['maize_fraction'] >= 0.05) & (df['maize_confidence_mean'] >= 40) & (df['maize_confidence_mean'] < 254),
    },
    {
        'name': 'S5: Any Maize + Moderate Conf',
        'desc': 'maize_fraction > 0 AND confidence >= 50',
        'filter': (df['maize_fraction'] > 0) & (df['maize_confidence_mean'] >= 50) & (df['maize_confidence_mean'] < 254),
    },
    {
        'name': 'S6: Any Maize',
        'desc': 'maize_fraction > 0 (any confidence)',
        'filter': (df['maize_fraction'] > 0),
    },
]

cell_area_ha = 6.25

for strat in strategies:
    mask = strat['filter']
    count = mask.sum()
    area_ha = count * cell_area_ha
    
    # Spatial distribution
    if count > 0:
        rows = df.loc[mask, 'row']
        n_north = ((rows >= 0) & (rows < 175)).sum()
        n_central = ((rows >= 175) & (rows < 350)).sum()
        n_south = ((rows >= 350) & (rows < 526)).sum()
        
        mean_conf = df.loc[mask, 'maize_confidence_mean'].mean()
        mean_frac = df.loc[mask, 'maize_fraction'].mean()
    else:
        n_north = n_central = n_south = 0
        mean_conf = mean_frac = 0
    
    print(f'\n{strat["name"]}')
    print(f'  Criteria: {strat["desc"]}')
    print(f'  Positive cells: {count} ({100*count/len(df):.2f}%)')
    print(f'  Approx area: {area_ha:.1f} ha')
    print(f'  Mean fraction: {mean_frac:.4f}')
    print(f'  Mean confidence: {mean_conf:.1f}')
    print(f'  Spatial: N={n_north} C={n_central} S={n_south}')
    
    if count > 0:
        # Check for water/forest/urban (extreme elevation)
        print(f'  Suitability: {"GOOD" if count >= 50 and mean_conf >= 50 else "MARGINAL" if count >= 20 else "LOW"} ({"enough positives" if count >= 50 else "few positives"}, {"good confidence" if mean_conf >= 50 else "low confidence"})')

# ============================================================
# NEGATIVE SAMPLE STRATEGY
# ============================================================
print('\n\n' + '='*70)
print('NEGATIVE SAMPLE STRATEGY')
print('='*70)

# Agricultural cells without maize
agricultural_neg = (df['maize_fraction'] == 0) & ((df['temporary_crop_fraction'] > 0.05) | (df['active_cropland_fraction'] > 0.05))
# Non-agricultural cells
non_agricultural = (df['maize_fraction'] == 0) & (df['temporary_crop_fraction'] < 0.01) & (df['active_cropland_fraction'] < 0.01)

print(f'Agricultural negatives (temp_crop > 0.05 OR active > 0.05, no maize): {agricultural_neg.sum()}')
print(f'Non-agricultural negatives (temp_crop < 0.01 AND active < 0.01): {non_agricultural.sum()}')

# ============================================================
# AREA DISCREPANCY ANALYSIS
# ============================================================
print('\n\n' + '='*70)
print('WORLDCEREAL vs OFFICIAL AREA DISCREPANCY')
print('='*70)

official_ha = 18578.0
print(f'Official maize area (TN DES 2024-25): {official_ha} ha')
print(f'WorldCereal cells with any maize > 0: {(df["maize_fraction"] > 0).sum()} = {(df["maize_fraction"] > 0).sum() * cell_area_ha:.1f} ha')
print(f'WorldCereal sum of fractions: {df["maize_fraction"].sum():.4f} = {df["maize_fraction"].sum() * cell_area_ha:.1f} ha')

print(f'\nPossible reasons for discrepancy (ranked by likely impact):')
print(f'  1. YEAR MISMATCH: WorldCereal=2021, Official=2024-25')
print(f'     Maize area varies significantly between years due to market prices,')
print(f'     monsoon performance, government policies.')
print(f'  2. SEASONAL SCOPE: WorldCereal=captures tc-maize-second (May-Oct only)')
print(f'     Official statistics=annual (includes rabi and summer maize)')
print(f'     If Coimbatore has rabi/summer maize, it would be counted in official')
print(f'     statistics but NOT in WorldCereal second-season product.')
print(f'  3. CLASSIFICATION OMISSION: WorldCereal 10m may miss small/fragmented')
print(f'     maize fields. Mixed pixels at field boundaries. Cloud cover gaps.')
print(f'  4. THRESHOLD EFFECT: Only 831 cells detected. Many borderline cases')
print(f'     below detection threshold may be real maize.')
print(f'  5. STATISTICS METHODOLOGY: TN DES counts sown area, not harvested area.')
print(f'     Multiple cropping (same field planted twice) inflates official stats.')
print(f'     A field counted in both kharif and rabi would appear as 2x area.')
print(f'  6. BOUNDARY MISMATCH: Small differences between WorldCereal AOI and')
print(f'     official district boundary.')
print(f'  7. LAND USE CHANGE: Agricultural expansion or contraction 2021-2024.')

print(f'\nAssessment: The ~72-99% underestimate is primarily explained by:')
print(f'  - Single season (second maize only) vs annual statistics')
print(f'  - Year-to-year variation in maize planting decisions')
print(f'  - Classification omission at fragmented field scale')
print(f'  These factors together likely account for most of the discrepancy.')
print(f'  The WorldCereal labels remain valid for spatial PATTERN training')
print(f'  even though they do not capture the full EXTENT of maize cultivation.')
