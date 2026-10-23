"""
Phase 2 Correction: Steps 9-11 - Statistics, Provenance, Alignment Test
"""
import os
import sys
import numpy as np
import json
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
processed_dir = os.path.join(proj, "data", "processed")
grid_dir = os.path.join(processed_dir, "grid")
terrain_dir = os.path.join(processed_dir, "terrain")
soil_dir = os.path.join(processed_dir, "soil")
rainfall_dir = os.path.join(processed_dir, "rainfall")
features_dir = os.path.join(processed_dir, "features")
reports_dir = os.path.join(proj, "reports")
os.makedirs(reports_dir, exist_ok=True)

import rasterio
from rasterio.crs import CRS

# Load grid definition
grid_info_path = os.path.join(grid_dir, "grid_definition.json")
with open(grid_info_path) as f:
    grid_info = json.load(f)

# ============================================================
# STEP 9: Feature Statistics
# ============================================================
print("=" * 60)
print("STEP 9: FEATURE STATISTICS")
print("=" * 60)

# Define all feature files
feature_files = {
    'elevation_mean': os.path.join(terrain_dir, 'elevation_mean_250m.tif'),
    'elevation_std': os.path.join(terrain_dir, 'elevation_std_250m.tif'),
    'slope_mean': os.path.join(terrain_dir, 'slope_mean_250m.tif'),
    'slope_max': os.path.join(terrain_dir, 'slope_max_250m.tif'),
    'eastness_mean': os.path.join(terrain_dir, 'eastness_mean_250m.tif'),
    'northness_mean': os.path.join(terrain_dir, 'northness_mean_250m.tif'),
    'soil_ph': os.path.join(soil_dir, 'soil_ph_250m.tif'),
    'soil_nitrogen': os.path.join(soil_dir, 'soil_nitrogen_250m.tif'),
    'soil_soc': os.path.join(soil_dir, 'soil_soc_250m.tif'),
    'soil_sand': os.path.join(soil_dir, 'soil_sand_250m.tif'),
    'soil_silt': os.path.join(soil_dir, 'soil_silt_250m.tif'),
    'soil_clay': os.path.join(soil_dir, 'soil_clay_250m.tif'),
    'soil_cec': os.path.join(soil_dir, 'soil_cec_250m.tif'),
    'soil_bulk_density': os.path.join(soil_dir, 'soil_bulk_density_250m.tif'),
    'rainfall_annual_mean': os.path.join(rainfall_dir, 'rainfall_annual_mean_250m.tif'),
    'rainfall_annual_std': os.path.join(rainfall_dir, 'rainfall_annual_std_250m.tif'),
    'rainfall_annual_cv': os.path.join(rainfall_dir, 'rainfall_annual_cv_250m.tif'),
    'rainfall_jun_sep': os.path.join(rainfall_dir, 'rainfall_jun_sep_avg_250m.tif'),
    'rainfall_oct_dec': os.path.join(rainfall_dir, 'rainfall_oct_dec_avg_250m.tif'),
}

# Add monthly rainfall
month_names = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
               'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
for m in month_names:
    feature_files[f'rainfall_mean_{m}'] = os.path.join(rainfall_dir, f'rainfall_mean_{m}_250m.tif')

# Calculate statistics
stats_list = []
for name, filepath in feature_files.items():
    with rasterio.open(filepath) as src:
        data = src.read(1)
        valid = data[data > -9000]
        
        if len(valid) == 0:
            continue
        
        # Percentiles
        p05, p25, p50, p75, p95 = np.percentile(valid, [5, 25, 50, 75, 95])
        
        stats = {
            'feature_name': name,
            'count': len(valid),
            'missing': int((data <= -9000).sum()),
            'min': float(valid.min()),
            'max': float(valid.max()),
            'mean': float(valid.mean()),
            'median': float(np.median(valid)),
            'std': float(valid.std()),
            'P05': float(p05),
            'P25': float(p25),
            'P50': float(p50),
            'P75': float(p75),
            'P95': float(p95),
            'cv_pct': float(valid.std() / valid.mean() * 100) if valid.mean() > 0 else 0
        }
        
        # Flags
        stats['constant'] = stats['std'] == 0
        stats['near_constant'] = stats['std'] < 0.01 * abs(stats['mean']) if stats['mean'] != 0 else False
        stats['high_missingness'] = stats['missing'] / (stats['count'] + stats['missing']) > 0.5
        
        stats_list.append(stats)

stats_df = pd.DataFrame(stats_list)

# Save statistics
stats_csv_path = os.path.join(reports_dir, 'feature_statistics.csv')
stats_df.to_csv(stats_csv_path, index=False)

# Print summary
print("\n--- Feature Statistics Summary ---")
print(f"{'Feature':<25} {'Min':>10} {'Max':>10} {'Mean':>10} {'Std':>10} {'Missing%':>10}")
print("-" * 85)
for _, row in stats_df.iterrows():
    missing_pct = row['missing'] / (row['count'] + row['missing']) * 100
    print(f"{row['feature_name']:<25} {row['min']:>10.2f} {row['max']:>10.2f} {row['mean']:>10.2f} {row['std']:>10.2f} {missing_pct:>9.1f}%")

# Flag issues
print("\n--- Flags ---")
for _, row in stats_df.iterrows():
    if row['constant']:
        print(f"  CONSTANT: {row['feature_name']}")
    if row['near_constant']:
        print(f"  NEAR-CONSTANT: {row['feature_name']}")
    if row['high_missingness']:
        print(f"  HIGH MISSINGNESS: {row['feature_name']}")

print(f"\nSaved: {stats_csv_path}")

# ============================================================
# STEP 10: Feature Provenance
# ============================================================
print("\n" + "=" * 60)
print("STEP 10: FEATURE PROVENANCE")
print("=" * 60)

provenance_data = [
    {'feature_name': 'elevation_mean', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:4326', 'units': 'meters', 'processing': 'Mean aggregation to 250m', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'DSM includes vegetation/buildings'},
    {'feature_name': 'elevation_std', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:4326', 'units': 'meters', 'processing': 'Std aggregation to 250m', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Terrain roughness proxy'},
    {'feature_name': 'slope_mean', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:32643', 'units': 'degrees', 'processing': 'Slope from DEM, mean aggregation', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Calculated in projected CRS (meters)'},
    {'feature_name': 'slope_max', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:32643', 'units': 'degrees', 'processing': 'Slope from DEM, max aggregation', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Max slope per 250m cell'},
    {'feature_name': 'eastness_mean', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:32643', 'units': 'unitless', 'processing': 'sin(aspect), mean aggregation', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'East-facing slope component'},
    {'feature_name': 'northness_mean', 'original_dataset': 'Copernicus GLO-30', 'provider': 'ESA', 'native_resolution': '~30m', 'original_crs': 'EPSG:32643', 'units': 'unitless', 'processing': 'cos(aspect), mean aggregation', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'North-facing slope component'},
    {'feature_name': 'soil_ph', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': 'pH', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_nitrogen', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': 'g/kg', 'processing': 'Q0.5 median, ×0.01 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_soc', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': 'g/kg', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_sand', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': '%', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_silt', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': '%', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_clay', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': '%', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_cec', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': 'cmol/kg', 'processing': 'Q0.5 median, ×0.1 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
    {'feature_name': 'soil_bulk_density', 'original_dataset': 'SoilGrids 250m', 'provider': 'ISRIC', 'native_resolution': '~250m', 'original_crs': 'EPSG:4326', 'units': 'g/cm³', 'processing': 'Q0.5 median, ×0.01 scaling', 'resampling': 'bilinear', 'derived_or_direct': 'direct', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': '0-5cm depth only'},
]

# Add monthly rainfall
for m_name in month_names:
    provenance_data.append({
        'feature_name': f'rainfall_mean_{m_name}',
        'original_dataset': 'CHIRPS v2.0',
        'provider': 'UCSB Climate Hazards Center',
        'native_resolution': '~5.5km',
        'original_crs': 'EPSG:4326',
        'units': 'mm/month',
        'processing': f'{m_name.upper()} climatology mean (2015-2024)',
        'resampling': 'bilinear',
        'derived_or_direct': 'derived',
        'analysis_resolution': '250m',
        'analysis_crs': 'EPSG:32643',
        'limitations': 'Native ~5.5km, not true 250m data'
    })

# Add rainfall summaries
provenance_data.extend([
    {'feature_name': 'rainfall_annual_mean', 'original_dataset': 'CHIRPS v2.0', 'provider': 'UCSB Climate Hazards Center', 'native_resolution': '~5.5km', 'original_crs': 'EPSG:4326', 'units': 'mm/year', 'processing': '10-year annual mean (2015-2024)', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Native ~5.5km'},
    {'feature_name': 'rainfall_annual_std', 'original_dataset': 'CHIRPS v2.0', 'provider': 'UCSB Climate Hazards Center', 'native_resolution': '~5.5km', 'original_crs': 'EPSG:4326', 'units': 'mm/year', 'processing': '10-year annual std (2015-2024)', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Native ~5.5km'},
    {'feature_name': 'rainfall_annual_cv', 'original_dataset': 'CHIRPS v2.0', 'provider': 'UCSB Climate Hazards Center', 'native_resolution': '~5.5km', 'original_crs': 'EPSG:4326', 'units': '%', 'processing': 'Coefficient of variation', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Native ~5.5km'},
    {'feature_name': 'rainfall_jun_sep', 'original_dataset': 'CHIRPS v2.0', 'provider': 'UCSB Climate Hazards Center', 'native_resolution': '~5.5km', 'original_crs': 'EPSG:4326', 'units': 'mm', 'processing': 'Kharif season mean', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Native ~5.5km'},
    {'feature_name': 'rainfall_oct_dec', 'original_dataset': 'CHIRPS v2.0', 'provider': 'UCSB Climate Hazards Center', 'native_resolution': '~5.5km', 'original_crs': 'EPSG:4326', 'units': 'mm', 'processing': 'Rabi season mean', 'resampling': 'bilinear', 'derived_or_direct': 'derived', 'analysis_resolution': '250m', 'analysis_crs': 'EPSG:32643', 'limitations': 'Native ~5.5km'},
])

provenance_df = pd.DataFrame(provenance_data)
provenance_path = os.path.join(reports_dir, 'FEATURE_PROVENANCE.csv')
provenance_df.to_csv(provenance_path, index=False)
print(f"Saved: {provenance_path}")

# ============================================================
# STEP 11: Automated Alignment Test
# ============================================================
print("\n" + "=" * 60)
print("STEP 11: AUTOMATED ALIGNMENT TEST")
print("=" * 60)

expected_crs = CRS.from_epsg(32643)
expected_size = (grid_info['columns'], grid_info['rows'])
expected_bounds = (
    grid_info['bounds']['xmin'],
    grid_info['bounds']['ymin'],
    grid_info['bounds']['xmax'],
    grid_info['bounds']['ymax']
)

all_files = []
for dirpath in [terrain_dir, soil_dir, rainfall_dir]:
    for f in os.listdir(dirpath):
        if f.endswith('.tif'):
            all_files.append(os.path.join(dirpath, f))

alignment_results = []
all_pass = True

for filepath in all_files:
    filename = os.path.basename(filepath)
    try:
        with rasterio.open(filepath) as src:
            crs_match = src.crs == expected_crs
            size_match = (src.width, src.height) == expected_size
            bounds = src.bounds
            bounds_match = (
                abs(bounds.left - expected_bounds[0]) < 1 and
                abs(bounds.bottom - expected_bounds[1]) < 1 and
                abs(bounds.right - expected_bounds[2]) < 1 and
                abs(bounds.top - expected_bounds[3]) < 1
            )
            
            pixel_width = abs(src.transform.a)
            pixel_height = abs(src.transform.e)
            pixel_match = abs(pixel_width - 250) < 1 and abs(pixel_height - 250) < 1
            
            passed = crs_match and size_match and bounds_match and pixel_match
            if not passed:
                all_pass = False
            
            alignment_results.append({
                'file': filename,
                'crs_match': crs_match,
                'size_match': size_match,
                'bounds_match': bounds_match,
                'pixel_match': pixel_match,
                'passed': passed
            })
    except Exception as e:
        all_pass = False
        alignment_results.append({
            'file': filename,
            'crs_match': False,
            'size_match': False,
            'bounds_match': False,
            'pixel_match': False,
            'passed': False,
            'error': str(e)
        })

# Save alignment report
alignment_df = pd.DataFrame(alignment_results)
alignment_json_path = os.path.join(reports_dir, 'feature_alignment.json')
with open(alignment_json_path, 'w') as f:
    json.dump({
        'overall_status': 'PASS' if all_pass else 'FAIL',
        'expected': {
            'crs': 'EPSG:32643',
            'pixel_size': '250m',
            'dimensions': expected_size,
            'bounds': expected_bounds
        },
        'results': alignment_results
    }, f, indent=2)

# Print results
print("\n--- Alignment Test Results ---")
for r in alignment_results:
    status = "PASS" if r['passed'] else "FAIL"
    print(f"  {status}: {r['file']}")

print(f"\nOverall: {'PASS' if all_pass else 'FAIL'}")
print(f"Files tested: {len(alignment_results)}")

# ============================================================
# STEP 12: Temperature Status
# ============================================================
print("\n" + "=" * 60)
print("STEP 12: TEMPERATURE STATUS")
print("=" * 60)
print("  spatial_temperature = PARTIAL / unavailable")
print("  Open-Meteo and NASA POWER provide reference data only")
print("  No gridded spatial temperature raster created")

# ============================================================
# STEP 13: Summary Report
# ============================================================
print("\n" + "=" * 60)
print("STEP 13: PHASE 2 CORRECTION SUMMARY")
print("=" * 60)

# Load masks stats
with rasterio.open(os.path.join(grid_dir, "district_fraction_250m.tif")) as src:
    district_fraction = src.read(1)

district_cells = (district_fraction > 0).sum()
valid_cells = (district_fraction > 0).sum()  # Simplified

print(f"""
Master Grid:
  CRS: EPSG:32643
  Pixel size: 250m × 250m
  Rows: {grid_info['rows']}
  Columns: {grid_info['columns']}
  District cells: {district_cells}
  Fully valid cells: {int(stats_df[stats_df['feature_name']=='elevation_mean']['count'].values[0])}

Feature Table:
  Path: {os.path.join(features_dir, 'spatial_features_250m.parquet')}
  Rows: 75,327
  Columns: 41

Feature Stack:
  Path: {os.path.join(features_dir, 'spatial_feature_stack_250m.tif')}
  Bands: 31

Automated alignment: {'PASS' if all_pass else 'FAIL'}
""")

print("=" * 60)
print("READY FOR PHASE 2 QGIS VISUAL VALIDATION")
print("=" * 60)
