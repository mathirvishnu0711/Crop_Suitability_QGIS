"""
Phase 2 Correction: Steps 4-5 - Soil Unit Verification & Rainfall Alignment
"""
import os
import sys
import numpy as np
import json
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
raw_dir = os.path.join(proj, "data", "raw")
interim_dir = os.path.join(proj, "data", "interim")
processed_dir = os.path.join(proj, "data", "processed")
grid_dir = os.path.join(processed_dir, "grid")
soil_dir = os.path.join(processed_dir, "soil")
rainfall_dir = os.path.join(processed_dir, "rainfall")
os.makedirs(soil_dir, exist_ok=True)
os.makedirs(rainfall_dir, exist_ok=True)

import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.warp import reproject, Resampling

# Load grid definition
grid_info_path = os.path.join(grid_dir, "grid_definition.json")
with open(grid_info_path) as f:
    grid_info = json.load(f)

target_crs = CRS.from_epsg(32643)
target_transform = rasterio.transform.from_bounds(
    grid_info['bounds']['xmin'], grid_info['bounds']['ymin'],
    grid_info['bounds']['xmax'], grid_info['bounds']['ymax'],
    grid_info['columns'], grid_info['rows']
)

# ============================================================
# STEP 4: Soil Unit Verification and Processing
# ============================================================
print("=" * 60)
print("STEP 4: SOIL UNIT VERIFICATION")
print("=" * 60)

# SoilGrids scaling factors and units
soil_properties = {
    'phh2o': {
        'name': 'soil_ph',
        'scaling_factor': 0.1,
        'raw_units': 'pH × 10',
        'converted_units': 'pH',
        'valid_range': (0, 14),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'nitrogen': {
        'name': 'soil_nitrogen',
        'scaling_factor': 0.01,
        'raw_units': 'cg/kg',
        'converted_units': 'g/kg',
        'valid_range': (0, 10),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'soc': {
        'name': 'soil_soc',
        'scaling_factor': 0.1,
        'raw_units': 'dg/kg',
        'converted_units': 'g/kg',
        'valid_range': (0, 100),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'sand': {
        'name': 'soil_sand',
        'scaling_factor': 0.1,
        'raw_units': 'g/kg',
        'converted_units': '%',
        'valid_range': (0, 100),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'silt': {
        'name': 'soil_silt',
        'scaling_factor': 0.1,
        'raw_units': 'g/kg',
        'converted_units': '%',
        'valid_range': (0, 100),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'clay': {
        'name': 'soil_clay',
        'scaling_factor': 0.1,
        'raw_units': 'g/kg',
        'converted_units': '%',
        'valid_range': (0, 100),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'cec': {
        'name': 'soil_cec',
        'scaling_factor': 0.1,
        'raw_units': 'mmol/kg',
        'converted_units': 'cmol/kg',
        'valid_range': (0, 200),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    },
    'bdod': {
        'name': 'soil_bulk_density',
        'scaling_factor': 0.01,
        'raw_units': 'cg/cm³',
        'converted_units': 'g/cm³',
        'valid_range': (0.5, 2.0),
        'depth': '0-5cm',
        'statistic': 'Q0.5 (median)'
    }
}

soil_stats = {}
for prop_key, prop_info in soil_properties.items():
    src_path = os.path.join(raw_dir, "soil", f"soilgrids_{prop_key}_0_5cm.tif")
    
    if not os.path.exists(src_path):
        print(f"\n  MISSING: {src_path}")
        continue
    
    print(f"\n  Processing: {prop_info['name']}")
    print(f"    Original: {prop_info['raw_units']} → {prop_info['converted_units']}")
    print(f"    Scaling factor: {prop_info['scaling_factor']}")
    
    with rasterio.open(src_path) as src:
        raw_data = src.read(1)
        src_crs = src.crs
        src_transform = src.transform
        nodata = src.nodata
        
        print(f"    Raw min: {raw_data.min()}, max: {raw_data.max()}")
        
        # Apply scaling factor
        if nodata is not None:
            mask = raw_data != nodata
        else:
            mask = raw_data > -9000
        
        scaled = np.where(mask, raw_data * prop_info['scaling_factor'], -9999)
        
        print(f"    Scaled min: {scaled[mask].min():.4f}, max: {scaled[mask].max():.4f}")
        
        # Check for impossible values
        valid_range = prop_info['valid_range']
        out_of_range = (scaled[mask] < valid_range[0]) | (scaled[mask] > valid_range[1])
        if out_of_range.sum() > 0:
            print(f"    WARNING: {out_of_range.sum()} values outside valid range {valid_range}")
        
        # Reproject to target grid (with scaling applied)
        dst_meta = src.meta.copy()
        dst_meta.update({
            'crs': target_crs,
            'transform': target_transform,
            'width': grid_info['columns'],
            'height': grid_info['rows'],
            'compress': 'lzw',
            'nodata': -9999
        })
        
        outpath = os.path.join(soil_dir, f"{prop_info['name']}_250m.tif")
        with rasterio.open(outpath, 'w', **dst_meta) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src_transform,
                src_crs=src_crs,
                dst_transform=target_transform,
                dst_crs=target_crs,
                resampling=Resampling.bilinear
            )
        
        # Apply scaling after reprojection
        with rasterio.open(outpath) as dst_src:
            final_data = dst_src.read(1)
            final_mask = final_data > -9000
            final_data[final_mask] = final_data[final_mask] * prop_info['scaling_factor']
        
        # Write scaled data
        with rasterio.open(outpath, 'w', **dst_meta) as dst_dst:
            dst_dst.write(final_data, 1)
        
        # Calculate statistics
        valid_final = final_data[final_mask]
        stats = {
            'count': int(final_mask.sum()),
            'missing': int((~final_mask).sum()),
            'min': float(valid_final.min()),
            'max': float(valid_final.max()),
            'mean': float(valid_final.mean()),
            'median': float(np.median(valid_final)),
            'std': float(valid_final.std()),
            'nodata_pct': float((~final_mask).sum() / final_mask.size * 100),
            'valid_pct': float(final_mask.sum() / final_mask.size * 100)
        }
        soil_stats[prop_info['name']] = stats
        
        print(f"    Final: min={stats['min']:.4f}, max={stats['max']:.4f}, mean={stats['mean']:.4f}")
        print(f"    Valid: {stats['valid_pct']:.1f}%")

# Save soil statistics
soil_stats_path = os.path.join(soil_dir, "soil_unit_verification.json")
with open(soil_stats_path, 'w') as f:
    json.dump({
        'properties': soil_properties,
        'statistics': soil_stats
    }, f, indent=2)
print(f"\n  Saved: {soil_stats_path}")

# ============================================================
# STEP 5: Rainfall Alignment to UTM Grid
# ============================================================
print("\n" + "=" * 60)
print("STEP 5: RAINFALL ALIGNMENT")
print("=" * 60)

chirps_dir = os.path.join(interim_dir, "analysis_grid_250m", "chirps_monthly_250m")

# Get list of CHIRPS files
chirps_files = sorted([f for f in os.listdir(chirps_dir) if f.endswith('.tif')])
print(f"  Found {len(chirps_files)} CHIRPS monthly files")

# Process monthly files
monthly_data = {}
for chirps_file in chirps_files:
    # Parse filename
    base = chirps_file.replace('_250m.tif', '')
    parts = base.split('.')
    year = int(parts[2])
    month = int(parts[3])
    
    src_path = os.path.join(chirps_dir, chirps_file)
    
    with rasterio.open(src_path) as src:
        data = src.read(1)
        src_crs = src.crs
        src_transform = src.transform
        
        # Reproject to UTM grid
        dst_meta = src.meta.copy()
        dst_meta.update({
            'crs': target_crs,
            'transform': target_transform,
            'width': grid_info['columns'],
            'height': grid_info['rows'],
            'compress': 'lzw',
            'nodata': -9999
        })
        
        outpath = os.path.join(rainfall_dir, f"chirps_{year}_{month:02d}_250m.tif")
        with rasterio.open(outpath, 'w', **dst_meta) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src_transform,
                src_crs=src_crs,
                dst_transform=target_transform,
                dst_crs=target_crs,
                resampling=Resampling.bilinear
            )
        
        # Store for summaries
        monthly_data[(year, month)] = data

print(f"  Processed {len(chirps_files)} monthly files to UTM grid")

# Calculate climatology means (12 months)
print("\n  Calculating monthly climatology means...")
for month in range(1, 13):
    month_stacks = []
    for year in range(2015, 2025):
        if (year, month) in monthly_data:
            month_stacks.append(monthly_data[(year, month)])
    
    if month_stacks:
        clim_mean = np.mean(month_stacks, axis=0)
        
        dst_meta = {
            'driver': 'GTiff',
            'crs': target_crs,
            'transform': target_transform,
            'width': grid_info['columns'],
            'height': grid_info['rows'],
            'count': 1,
            'dtype': 'float32',
            'compress': 'lzw',
            'nodata': -9999
        }
        
        month_names = ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
                       'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
        
        outpath = os.path.join(rainfall_dir, f"rainfall_mean_{month_names[month-1]}_250m.tif")
        with rasterio.open(outpath, 'w', **dst_meta) as dst:
            dst.write(clim_mean.astype(np.float32), 1)

# Calculate annual statistics
print("  Calculating annual statistics...")
annual_stacks = []
for year in range(2015, 2025):
    year_stack = []
    for month in range(1, 13):
        if (year, month) in monthly_data:
            year_stack.append(monthly_data[(year, month)])
    if len(year_stack) == 12:
        annual = np.sum(year_stack, axis=0)
        annual_stacks.append(annual)

if annual_stacks:
    annual_mean = np.mean(annual_stacks, axis=0)
    annual_std = np.std(annual_stacks, axis=0)
    annual_cv = np.where(annual_mean > 0, annual_std / annual_mean * 100, 0)
    
    dst_meta = {
        'driver': 'GTiff',
        'crs': target_crs,
        'transform': target_transform,
        'width': grid_info['columns'],
        'height': grid_info['rows'],
        'count': 1,
        'dtype': 'float32',
        'compress': 'lzw',
        'nodata': -9999
    }
    
    for name, data in [('annual_mean', annual_mean), ('annual_std', annual_std), ('annual_cv', annual_cv)]:
        outpath = os.path.join(rainfall_dir, f"rainfall_{name}_250m.tif")
        with rasterio.open(outpath, 'w', **dst_meta) as dst:
            dst.write(data.astype(np.float32), 1)
        print(f"    {name}: min={data.min():.2f}, max={data.max():.2f}, mean={data.mean():.2f}")

# Calculate seasonal rainfall
print("  Calculating seasonal rainfall...")
for year in range(2015, 2025):
    # Jun-Sep (Kharif)
    jjas = sum(monthly_data.get((year, m), np.zeros((grid_info['rows'], grid_info['columns']))) 
               for m in [6, 7, 8, 9])
    # Oct-Dec (Rabi)
    ond = sum(monthly_data.get((year, m), np.zeros((grid_info['rows'], grid_info['columns']))) 
              for m in [10, 11, 12])
    
    dst_meta = {
        'driver': 'GTiff',
        'crs': target_crs,
        'transform': target_transform,
        'width': grid_info['columns'],
        'height': grid_info['rows'],
        'count': 1,
        'dtype': 'float32',
        'compress': 'lzw',
        'nodata': -9999
    }
    
    for name, data in [('jun_sep', jjas), ('oct_dec', ond)]:
        outpath = os.path.join(rainfall_dir, f"rainfall_{name}_{year}_250m.tif")
        with rasterio.open(outpath, 'w', **dst_meta) as dst:
            dst.write(data.astype(np.float32), 1)

# Seasonal averages
jjas_avg = np.mean([sum(monthly_data.get((y, m), np.zeros((grid_info['rows'], grid_info['columns']))) 
                       for m in [6, 7, 8, 9]) for y in range(2015, 2025)], axis=0)
ond_avg = np.mean([sum(monthly_data.get((y, m), np.zeros((grid_info['rows'], grid_info['columns']))) 
                      for m in [10, 11, 12]) for y in range(2015, 2025)], axis=0)

for name, data in [('jun_sep_avg', jjas_avg), ('oct_dec_avg', ond_avg)]:
    outpath = os.path.join(rainfall_dir, f"rainfall_{name}_250m.tif")
    with rasterio.open(outpath, 'w', **dst_meta) as dst:
        dst.write(data.astype(np.float32), 1)
    print(f"    {name}: mean={data.mean():.2f}mm")

print("\n=== Done! ===")
