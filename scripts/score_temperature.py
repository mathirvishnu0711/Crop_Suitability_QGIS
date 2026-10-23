import numpy as np
import rasterio
import os
import sys
import csv
import json

sys.stdout.reconfigure(encoding='utf-8')

# Paths
temp_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\climate\temperature'
suit_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\suitability'
kb_csv = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\knowledge\crop_requirements.csv'
district_mask = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\masks\district_mask_250m.tif'

# Load district mask
with rasterio.open(district_mask) as src:
    mask = src.read(1)
    district_valid = mask > 0
    profile = src.profile.copy()
    transform = src.transform
    crs = src.crs
    shape = (src.height, src.width)

print('District mask: %d valid cells' % district_valid.sum())

# Load knowledge base
with open(kb_csv, 'r') as f:
    reader = csv.DictReader(f)
    kb = list(reader)

# Crop growing season months (Coimbatore)
# Kharif: Jun-Sep (main), Rabi: Oct-Dec (secondary)
# Coconut: perennial (annual mean)
CROP_SEASONS = {
    'maize': ['jun', 'jul', 'aug', 'sep'],      # Kharif
    'groundnut': ['jun', 'jul', 'aug', 'sep'],   # Kharif
    'cotton': ['jun', 'jul', 'aug', 'sep'],      # Kharif
    'sorghum': ['jul', 'aug', 'sep', 'oct'],     # Kharif/early Rabi
    'rice': ['aug', 'sep', 'oct', 'nov'],        # Samba season
    'coconut': None,                              # Perennial: use annual mean
}

# Load monthly temperature data and compute growing-season means
print('\nLoading monthly temperatures...')
months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
          'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

monthly_data = {}
for m in months:
    f = os.path.join(temp_dir, 'temperature_tavg_%s_250m.tif' % m)
    with rasterio.open(f) as src:
        monthly_data[m] = src.read(1)
    print('  Loaded tavg %s' % m)

# Also load annual mean for coconut
annual_file = os.path.join(temp_dir, 'temperature_mean_annual_250m.tif')
with rasterio.open(annual_file) as src:
    annual_mean = src.read(1)
print('  Loaded annual mean')

# Also load tmin and tmax for min/max climatology
tmin_file = os.path.join(temp_dir, 'temperature_min_climatology_250m.tif')
tmax_file = os.path.join(temp_dir, 'temperature_max_climatology_250m.tif')
with rasterio.open(tmin_file) as src:
    tmin_clim = src.read(1)
with rasterio.open(tmax_file) as src:
    tmax_clim = src.read(1)

# Compute growing-season mean for each crop
print('\nComputing growing-season means...')
growing_season_means = {}
for crop, season_months in CROP_SEASONS.items():
    if season_months is None:
        growing_season_means[crop] = annual_mean
        print('  %s: annual mean = %.1fC (perennial)' % (crop, np.nanmean(annual_mean[district_valid])))
    else:
        stack = np.array([monthly_data[m] for m in season_months])
        gs_mean = np.nanmean(stack, axis=0)
        growing_season_means[crop] = gs_mean
        print('  %s: %s mean = %.1fC' % (crop, '+'.join(season_months), np.nanmean(gs_mean[district_valid])))

# Piecewise trapezoidal scoring function (same as Phase 4A engine)
def score_piecewise(value, opt_min, opt_max, acc_min, acc_max):
    """Score using piecewise trapezoidal function."""
    result = np.zeros_like(value, dtype=np.float32)
    valid = ~np.isnan(value)
    v = value[valid]
    
    # Score = 1 within optimal range
    opt_mask = (v >= opt_min) & (v <= opt_max)
    result[valid] = np.where(opt_mask, 1.0, 0.0)
    
    # Linear ramp from acc_min to opt_min (below optimal)
    below_opt = (v >= acc_min) & (v < opt_min)
    if opt_min > acc_min:
        score_below = (v - acc_min) / (opt_min - acc_min)
        result[valid] = np.where(below_opt, score_below, result[valid])
    
    # Linear ramp from opt_max to acc_max (above optimal)
    above_opt = (v > opt_max) & (v <= acc_max)
    if acc_max > opt_max:
        score_above = (acc_max - v) / (acc_max - opt_max)
        result[valid] = np.where(above_opt, score_above, result[valid])
    
    # Outside acceptable range = 0
    outside = (v < acc_min) | (v > acc_max)
    result[valid] = np.where(outside, 0.0, result[valid])
    
    # NaN where original was NaN or outside district
    result[~valid] = np.nan
    
    return result

# Score temperature for each crop
print('\nScoring temperature suitability...')
for crop in ['maize', 'groundnut', 'cotton', 'sorghum', 'rice', 'coconut']:
    # Get requirements from KB
    temp_rows = [r for r in kb if r['crop'] == crop and r['parameter'] == 'temperature_growing_season']
    if not temp_rows:
        print('  WARNING: No temperature requirement for %s' % crop)
        continue
    
    req = temp_rows[0]
    opt_min = float(req['optimal_min'])
    opt_max = float(req['optimal_max'])
    acc_min = float(req['acceptable_min'])
    acc_max = float(req['acceptable_max'])
    
    print('  %s: opt=[%.0f,%.0f]C acc=[%.0f,%.0f]C' % (crop, opt_min, opt_max, acc_min, acc_max))
    
    # Get growing-season mean
    gs_mean = growing_season_means[crop]
    
    # Score
    score = score_piecewise(gs_mean, opt_min, opt_max, acc_min, acc_max)
    
    # Apply district mask
    score[~district_valid] = np.nan
    
    # Stats
    valid_scores = score[district_valid]
    print('    mean=%.3f range=[%.3f, %.3f]' % (np.nanmean(valid_scores), np.nanmin(valid_scores), np.nanmax(valid_scores)))
    
    # Write output
    out_file = os.path.join(suit_dir, 'temperature_score_%s_250m.tif' % crop)
    with rasterio.open(out_file, 'w', **profile) as dst:
        dst.write(score, 1)
    print('    -> %s' % os.path.basename(out_file))

# Also write the growing-season mean as a diagnostic layer
for crop in ['maize', 'groundnut', 'cotton', 'sorghum', 'rice', 'coconut']:
    gs_mean = growing_season_means[crop]
    gs_mean[~district_valid] = np.nan
    out_file = os.path.join(temp_dir, 'growing_season_mean_%s_250m.tif' % crop)
    with rasterio.open(out_file, 'w', **profile) as dst:
        dst.write(gs_mean.astype(np.float32), 1)

print('\nDone. Temperature scoring complete.')
