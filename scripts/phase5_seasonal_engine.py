"""
PHASE 5 - SEASONAL + CURRENT-YEAR SUITABILITY AND PLANTING-WINDOW ENGINE
==========================================================================
"""

import os, json, time, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.warp import reproject, Resampling
import requests

warnings.filterwarnings('ignore')
t0 = time.time()

BASE = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
REC_DIR = PROCESSED / "recommendations"
CLIM_DIR = PROCESSED / "climate" / "current_year"
RAW_CHIRPS = RAW / "climate" / "chirps_monthly_cropped"
RAW_NASA = RAW / "climate" / "nasa_power"
KNOWLEDGE = BASE / "data" / "knowledge"
REPORTS = BASE / "reports"

COLS, ROWS = 281, 526
XMIN, XMAX = 680750.0, 751000.0
YMIN, YMAX = 1130250.0, 1261750.0
TRANSFORM = from_bounds(XMIN, YMIN, XMAX, YMAX, COLS, ROWS)
RASTER_CRS = CRS.from_epsg(32643)

print("=" * 70)
print("PHASE 5 - SEASONAL + CURRENT-YEAR SUITABILITY")
print("=" * 70)

# =========================================================================
# SECTION 1: CROP CALENDAR VALIDATION
# =========================================================================
print("\n--- 1. CROP CALENDAR VALIDATION ---")

cal_df = pd.read_csv(RAW / "crop_calendar" / "crop_calendar_coimbatore.csv")
crops_of_interest = ["Rice", "Maize", "Cotton", "Groundnut", "Jowar (Sorghum)", "Coconut"]
cal_valid = cal_df[cal_df["crop"].isin(crops_of_interest)].copy()

month_map = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12
}

def parse_month(m):
    if pd.isna(m): return None
    m = str(m).strip()
    if "-" in m:
        return [month_map.get(p.strip()) for p in m.split("-") if p.strip() in month_map]
    return [month_map[m]] if m in month_map else None

cal_valid["sowing_months_nums"] = cal_valid["sowing_start"].apply(parse_month)
cal_valid["harvest_months_nums"] = cal_valid["harvest_month"].apply(parse_month)

validated_rows = []
for _, row in cal_valid.iterrows():
    crop = row["crop"].lower().replace("jowar (sorghum)", "sorghum")
    validated_rows.append({
        "crop": crop, "season": row["season"],
        "sowing_months": row["sowing_months_nums"],
        "sowing_start": row["sowing_start"], "sowing_end": row["sowing_end"],
        "crop_duration_days": row["crop_duration_days"],
        "duration_min": row["duration_min"], "duration_max": row["duration_max"],
        "harvest_months": row["harvest_months_nums"],
        "temp_min_c": row["temp_min_c"], "temp_max_c": row["temp_max_c"],
        "rainfall_min_mm": row["rainfall_min_mm"], "rainfall_max_mm": row["rainfall_max_mm"],
        "ph_range": row["ph_range"], "source": row["source"],
        "notes": row["notes"], "coimbatore_relevance": row["coimbatore_relevance"]
    })

crop_cal = pd.DataFrame(validated_rows)
crop_cal.to_csv(KNOWLEDGE / "crop_calendar_validated.csv", index=False)
print(f"Validated entries: {len(crop_cal)}")
for crop in sorted(crop_cal["crop"].unique()):
    seasons = crop_cal[crop_cal["crop"] == crop]["season"].tolist()
    print(f"  {crop}: {seasons}")

# =========================================================================
# SECTION 2: CHIRPS 2026 DATA ACQUISITION
# =========================================================================
print("\n--- 2. CHIRPS 2026 DATA ACQUISITION ---")

chirps_2026_dir = RAW / "climate" / "chirps_2026_cogs"
chirps_2026_dir.mkdir(parents=True, exist_ok=True)

chirps_months_available = {
    1: "2026-01", 2: "2026-02", 3: "2026-03", 4: "2026-04",
    5: "2026-05", 6: "2026-06", 7: "2026-07", 8: "2026-08"
}
CHIRPS_COG_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/cogs/"

downloaded = []
for month_num, month_label in chirps_months_available.items():
    cog_name = f"chirps-v2.0.2026.{month_num:02d}.cog"
    cog_path = chirps_2026_dir / cog_name
    if cog_path.exists():
        print(f"  {month_label}: exists ({cog_path.stat().st_size / 1e6:.1f} MB)")
        downloaded.append(month_num)
        continue
    url = CHIRPS_COG_URL + cog_name
    print(f"  {month_label}: downloading...")
    try:
        r = requests.get(url, timeout=120)
        if r.status_code == 200:
            with open(cog_path, 'wb') as f:
                f.write(r.content)
            print(f"    Saved: {cog_path.stat().st_size / 1e6:.1f} MB")
            downloaded.append(month_num)
        else:
            print(f"    HTTP {r.status_code} - skipping")
    except Exception as e:
        print(f"    Error: {e}")

print(f"CHIRPS 2026: {len(downloaded)}/8 months available")

# =========================================================================
# SECTION 3: NASA POWER 2026 DATA
# =========================================================================
print("\n--- 3. NASA POWER 2026 DATA ---")

nasa_api_url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
nasa_params = {
    "parameters": "T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,RH2M,ALLSKY_SFC_SW_DWN",
    "community": "AG", "longitude": 76.96, "latitude": 11.02,
    "start": 2026, "end": 2026
}
print("  Querying NASA POWER API for 2026...")
try:
    resp = requests.get(nasa_api_url, params=nasa_params, timeout=30)
    nasa_resp = resp.json()
    params = nasa_resp["properties"]["parameter"]
    nasa_2026 = {}
    for month_key, val in params["T2M"].items():
        m = int(month_key[-2:])
        if val != -999.0:
            nasa_2026[m] = {
                "temp_mean": val,
                "temp_max": params["T2M_MAX"][month_key],
                "temp_min": params["T2M_MIN"][month_key],
                "precip_mm_day": params["PRECTOTCORR"][month_key],
                "rh": params["RH2M"][month_key],
                "solar": params["ALLSKY_SFC_SW_DWN"].get(month_key, -999),
            }
    print(f"  NASA POWER 2026: {len(nasa_2026)} months available")
    for m in sorted(nasa_2026.keys()):
        d = nasa_2026[m]
        print(f"    {m:02d}: T={d['temp_mean']:.1f}C, P={d['precip_mm_day']:.1f}mm/day")
except Exception as e:
    print(f"  NASA POWER API error: {e}")
    nasa_2026 = {}

# =========================================================================
# SECTION 4: CLIMATOLOGY BASELINE (CHIRPS 2015-2024)
# Use existing cropped files (14x27 native) and upscale to master grid
# =========================================================================
print("\n--- 4. CLIMATOLOGY BASELINE COMPUTATION ---")

clim_years = range(2015, 2025)
clim_dir = PROCESSED / "climate" / "chirps_monthly_cropped"  # 14x27 native resolution files

print("  Computing 10-year CHIRPS climatology (2015-2024)...")
climatology = np.zeros((12, ROWS, COLS), dtype=np.float32)
clim_counts = np.zeros(12, dtype=int)

for year in clim_years:
    for month in range(1, 13):
        path = clim_dir / f"chirps-v2.0.{year}.{month:02d}.tif"
        if path.exists():
            with rasterio.open(path) as src:
                data = src.read(1).astype(np.float32)
                # Upscale from native (e.g. 14x27) to master grid (526x281)
                if data.shape != (ROWS, COLS):
                    from scipy.ndimage import zoom as scipy_zoom
                    zoom_y = ROWS / data.shape[0]
                    zoom_x = COLS / data.shape[1]
                    data = scipy_zoom(data, (zoom_y, zoom_x), order=1).astype(np.float32)
                climatology[month - 1] += data
                clim_counts[month - 1] += 1

for m in range(12):
    if clim_counts[m] > 0:
        climatology[m] /= clim_counts[m]

clim_out = CLIM_DIR / "chirps_climatology_2015_2024.tif"
with rasterio.open(clim_out, 'w', driver='GTiff', height=ROWS, width=COLS, count=12,
    dtype='float32', crs=RASTER_CRS, transform=TRANSFORM, nodata=-999) as dst:
    for band_idx in range(12):
        dst.write(climatology[band_idx], band_idx + 1)

print(f"  Climatology saved: {clim_out}")
print(f"  Months with data: {clim_counts.tolist()}")

# =========================================================================
# SECTION 5: ALIGN CHIRPS 2026 TO MASTER GRID
# =========================================================================
print("\n--- 5. ALIGN CHIRPS 2026 TO MASTER GRID ---")

chirps_2026_aligned = {}
for month_num in downloaded:
    cog_path = chirps_2026_dir / f"chirps-v2.0.2026.{month_num:02d}.cog"
    out_path = CLIM_DIR / f"rainfall_2026_{month_num:02d}_250m.tif"
    try:
        with rasterio.open(cog_path) as src:
            data = src.read(1)
            kwargs = dict(driver='GTiff', height=ROWS, width=COLS, count=1,
                dtype='float32', crs=RASTER_CRS, transform=TRANSFORM)
            reprojected = np.zeros((ROWS, COLS), dtype=np.float32)
            reproject(source=data.astype(np.float32), destination=reprojected,
                src_transform=src.transform, src_crs=src.crs,
                dst_transform=TRANSFORM, dst_crs=RASTER_CRS,
                resampling=Resampling.bilinear)
            with rasterio.open(out_path, 'w', **kwargs) as dst:
                dst.write(reprojected, 1)
            chirps_2026_aligned[month_num] = reprojected
            v = reprojected[reprojected > 0]
            print(f"  {month_num:02d}/2026: mean={np.mean(v):.1f}mm, shape={reprojected.shape}")
    except Exception as e:
        print(f"  {month_num:02d}/2026: error - {e}")

# =========================================================================
# SECTION 6: COMPUTE RAINFALL ANOMALIES
# =========================================================================
print("\n--- 6. RAINFALL ANOMALIES ---")

for month_num, data_2d in chirps_2026_aligned.items():
    clim_month = climatology[month_num - 1]
    anomaly = np.zeros((ROWS, COLS), dtype=np.float32)
    valid = (data_2d > 0) & (clim_month > 0)
    anomaly[valid] = data_2d[valid] - clim_month[valid]

    out_abs = CLIM_DIR / f"rainfall_anomaly_2026_{month_num:02d}_abs.tif"
    with rasterio.open(out_abs, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
        dtype='float32', crs=RASTER_CRS, transform=TRANSFORM, nodata=-999) as dst:
        dst.write(anomaly, 1)

    pct_anomaly = np.zeros((ROWS, COLS), dtype=np.float32)
    valid_pct = (data_2d > 0) & (clim_month > 5)
    if np.any(valid_pct):
        pct_anomaly[valid_pct] = ((data_2d[valid_pct] - clim_month[valid_pct]) / clim_month[valid_pct]) * 100

    out_pct = CLIM_DIR / f"rainfall_anomaly_2026_{month_num:02d}_pct.tif"
    with rasterio.open(out_pct, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
        dtype='float32', crs=RASTER_CRS, transform=TRANSFORM, nodata=-999) as dst:
        dst.write(pct_anomaly, 1)

    mean_abs = np.mean(anomaly[valid]) if np.any(valid) else 0
    mean_pct = np.mean(pct_anomaly[valid_pct]) if np.any(valid_pct) else 0
    print(f"  {month_num:02d}/2026: anomaly={mean_abs:+.1f}mm, pct={mean_pct:+.0f}%")

# =========================================================================
# SECTION 7: TEMPERATURE CLIMATOLOGY FROM NASA POWER
# =========================================================================
print("\n--- 7. TEMPERATURE CLIMATOLOGY ---")

nasa_historical = pd.read_csv(RAW_NASA / "nasa_power_monthly.csv")
nasa_hist_10yr = nasa_historical[
    (nasa_historical["date"] >= 201501) & (nasa_historical["date"] <= 202412)
].copy()

temp_clim = {}
for m in range(1, 13):
    month_data = nasa_hist_10yr[(nasa_hist_10yr["date"] % 100) == m]
    if len(month_data) > 0:
        temp_clim[m] = {
            "temp_mean": float(month_data["T2M"].mean()),
            "temp_max": float(month_data["T2M_MAX"].mean()),
            "temp_min": float(month_data["T2M_MIN"].mean()),
            "precip_mm_day": float(month_data["PRECTOTCORR"].mean()),
        }

print("  NASA POWER temperature climatology (2015-2024):")
for m in range(1, 13):
    if m in temp_clim:
        d = temp_clim[m]
        print(f"    {m:02d}: T={d['temp_mean']:.1f}C, Tmax={d['temp_max']:.1f}C, Tmin={d['temp_min']:.1f}C")

print("\n  2026 temperature anomalies:")
for m in sorted(nasa_2026.keys()):
    if m in temp_clim:
        anom = nasa_2026[m]["temp_mean"] - temp_clim[m]["temp_mean"]
        print(f"    {m:02d}: {nasa_2026[m]['temp_mean']:.1f}C vs {temp_clim[m]['temp_mean']:.1f}C (anomaly: {anom:+.1f}C)")

# =========================================================================
# SECTION 8: PLANTING WINDOWS DATA
# =========================================================================
print("\n--- 8. BUILDING PLANTING WINDOW DATA ---")

planting_windows = {
    "maize": {
        "kharif": {"start": 6, "end": 7, "duration_days": [80, 110], "harvest_months": [9, 10]},
        "rabi": {"start": 10, "end": 11, "duration_days": [75, 100], "harvest_months": [1, 2]},
        "summer": {"start": 2, "end": 3, "duration_days": [70, 90], "harvest_months": [5, 6]},
        "rainfall_req": [400, 1200], "temp_optimal": [18, 33], "temp_min": 10, "temp_max": 47,
    },
    "groundnut": {
        "kharif": {"start": 6, "end": 7, "duration_days": [90, 120], "harvest_months": [9, 10]},
        "rabi": {"start": 10, "end": 11, "duration_days": [85, 110], "harvest_months": [1, 2]},
        "rainfall_req": [350, 1000], "temp_optimal": [20, 30], "temp_min": 10, "temp_max": 45,
    },
    "cotton": {
        "kharif": {"start": 6, "end": 7, "duration_days": [150, 180], "harvest_months": [11, 12, 1]},
        "rabi": {"start": 10, "end": 11, "duration_days": [120, 150], "harvest_months": [2, 3]},
        "rainfall_req": [500, 1400], "temp_optimal": [22, 32], "temp_min": 10, "temp_max": 36,
    },
    "sorghum": {
        "kharif": {"start": 7, "end": 7, "duration_days": [90, 120], "harvest_months": [9, 10]},
        "rainfall_req": [300, 1000], "temp_optimal": [25, 34], "temp_min": 8, "temp_max": 40,
    },
    "rice": {
        "kharif": {"start": 6, "end": 7, "duration_days": [120, 150], "harvest_months": [10, 11]},
        "rabi": {"start": 10, "end": 11, "duration_days": [110, 140], "harvest_months": [2, 3]},
        "rainfall_req": [800, 2000], "temp_optimal": [20, 35], "temp_min": 12, "temp_max": 38,
    },
    "coconut": {
        "perennial": {"start": 6, "end": 9, "duration_days": [3650, 3650],
                       "harvest_months": list(range(1, 13))},
        "rainfall_req": [900, 3000], "temp_optimal": [22, 32], "temp_min": 15, "temp_max": 38,
    }
}

with open(KNOWLEDGE / "planting_windows.json", 'w') as f:
    json.dump(planting_windows, f, indent=2)
print(f"  Planting windows saved")

# =========================================================================
# SECTION 9: MONTHLY PLANTING SUITABILITY ENGINE
# =========================================================================
print("\n--- 9. MONTHLY PLANTING SUITABILITY ENGINE ---")

CURRENT_MONTH = 9  # September 2026
CURRENT_YEAR = 2026
MONTH_NAMES = ["", "January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
MONTH_ABBR = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
print(f"  Current month: September 2026 (month {CURRENT_MONTH})")
print(f"  Observed CHIRPS months: {len(chirps_2026_aligned)} (Jan-Aug 2026)")
print(f"  Observed NASA months: {len(nasa_2026)} (Jan-Jul 2026)")

suit_dir = PROCESSED / "suitability_5component"
if not suit_dir.exists():
    suit_dir = PROCESSED / "suitability"
print(f"  Suitability dir: {suit_dir} (exists={suit_dir.exists()})")
crop_list = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]

def load_crop_suitability(crop):
    for pattern in [f"{crop}_suitability_5component.tif", f"{crop}_agronomic_suitability_250m.tif", f"{crop}_suitability.tif"]:
        path = suit_dir / pattern
        if path.exists():
            try:
                with rasterio.open(path) as src:
                    data = src.read(1).astype(np.float32)
                    if data.shape != (ROWS, COLS):
                        from scipy.ndimage import zoom as scipy_zoom
                        zy, zx = ROWS / data.shape[0], COLS / data.shape[1]
                        data = scipy_zoom(data, (zy, zx), order=1).astype(np.float32)
                    return data
            except Exception as e:
                print(f"    Error loading {path.name}: {e}")
                return None
    print(f"    No suitability file found for {crop} in {suit_dir}")
    return None

def rainfall_suitability_for_month(crop, month_num):
    pw = planting_windows[crop]
    rf_min, rf_max = pw["rainfall_req"]
    if month_num in chirps_2026_aligned:
        rf_monthly = chirps_2026_aligned[month_num].copy()
        label = "OBSERVED"
    elif month_num in temp_clim:
        rf_monthly = np.full((ROWS, COLS), temp_clim[month_num]["precip_mm_day"] * 30, dtype=np.float32)
        label = "CLIMATOLOGY"
    else:
        return np.full((ROWS, COLS), 0.5, dtype=np.float32), "INSUFFICIENT_DATA"
    score = np.zeros((ROWS, COLS), dtype=np.float32)
    in_range = (rf_monthly >= rf_min) & (rf_monthly <= rf_max)
    score[in_range] = 1.0
    below = rf_monthly < rf_min
    if np.any(below):
        score[below] = np.clip(rf_monthly[below] / max(rf_min, 0.1), 0, 1)
    above = rf_monthly > rf_max
    if np.any(above):
        score[above] = np.clip(1.0 - (rf_monthly[above] - rf_max) / max(rf_max, 0.1), 0, 1)
    return score, label

def temperature_suitability_for_month(crop, month_num):
    pw = planting_windows[crop]
    t_opt_min, t_opt_max = pw["temp_optimal"]
    t_min_abs, t_max_abs = pw["temp_min"], pw["temp_max"]
    if month_num in nasa_2026:
        t_mean = nasa_2026[month_num]["temp_mean"]
        label = "OBSERVED"
    elif month_num in temp_clim:
        t_mean = temp_clim[month_num]["temp_mean"]
        label = "CLIMATOLOGY"
    else:
        return 0.5, "INSUFFICIENT_DATA"
    if t_opt_min <= t_mean <= t_opt_max:
        score = 1.0
    elif t_mean < t_opt_min:
        score = max(0.0, min(1.0, (t_mean - t_min_abs) / max(t_opt_min - t_min_abs, 0.1)))
    else:
        score = max(0.0, min(1.0, (t_max_abs - t_mean) / max(t_max_abs - t_opt_max, 0.1)))
    return score, label

def crop_calendar_compatibility(crop, planting_month):
    pw = planting_windows[crop]
    for sn in ["kharif", "rabi", "summer", "perennial"]:
        if sn in pw:
            s = pw[sn]
            start, end = s["start"], s["end"]
            if start <= end:
                if start <= planting_month <= end:
                    return True, sn, start, end
            else:
                if planting_month >= start or planting_month <= end:
                    return True, sn, start, end
    return False, None, None, None

def find_next_planting_window(crop, current_month, current_year=2026):
    """Find the chronologically next valid planting window.
    Returns (start_month, end_month, year, season_name, window_label)."""
    pw = planting_windows[crop]
    for offset in range(1, 13):
        test_month = ((current_month - 1 + offset) % 12) + 1
        test_year = current_year + (1 if test_month <= current_month else 0)
        compat, season, start, end = crop_calendar_compatibility(crop, test_month)
        if compat:
            if start == end:
                label = f"{MONTH_ABBR[start]} {test_year}"
            else:
                label = f"{MONTH_ABBR[start]}-{MONTH_ABBR[end]} {test_year}"
            return start, end, test_year, season, label
    return None, None, None, None, "None"

results = []
for crop in crop_list:
    print(f"\n  Processing: {crop}")
    agro_score = load_crop_suitability(crop)
    if agro_score is None:
        print(f"    WARNING: No agronomic suitability raster found")
        continue

    rf_score, rf_label = rainfall_suitability_for_month(crop, CURRENT_MONTH)
    temp_score, temp_label = temperature_suitability_for_month(crop, CURRENT_MONTH)
    calendar_ok, window_name, win_start, win_end = crop_calendar_compatibility(crop, CURRENT_MONTH)
    calendar_factor = 1.0 if calendar_ok else 0.3
    seasonal_score = (0.3 * agro_score + 0.3 * rf_score + 0.2 * temp_score + 0.2 * calendar_factor).astype(np.float32)
    seasonal_score = np.clip(seasonal_score, 0, 1)

    mean_rf = float(np.nanmean(rf_score))
    mean_temp = float(temp_score)
    mean_agro = float(np.nanmean(agro_score))
    mean_seasonal = float(np.nanmean(seasonal_score))

    if mean_rf >= 0.7 and mean_temp >= 0.7 and calendar_ok:
        climate_status = "FAVORABLE"
    elif mean_rf >= 0.5 and mean_temp >= 0.5:
        climate_status = "GENERALLY FAVORABLE"
    elif mean_rf >= 0.3 or mean_temp >= 0.3:
        climate_status = "MARGINAL"
    else:
        climate_status = "UNFAVORABLE"
    if rf_label == "INSUFFICIENT_DATA" or temp_label == "INSUFFICIENT_DATA":
        climate_status = "INSUFFICIENT_DATA"

    nxt_start, nxt_end, nxt_year, nxt_season, nxt_label = find_next_planting_window(crop, CURRENT_MONTH, CURRENT_YEAR)
    completeness = f"{len(chirps_2026_aligned)}/12"

    crop_type = "perennial" if crop == "coconut" else "annual"
    plant_now_eligible = calendar_ok
    if calendar_ok:
        planting_status = "IN_WINDOW"
        current_window_label = f"{MONTH_ABBR[win_start]}-{MONTH_ABBR[win_end]} {CURRENT_YEAR}"
    else:
        planting_status = "OUTSIDE_WINDOW"
        current_window_label = "None"

    results.append({
        "crop": crop, "crop_type": crop_type, "current_month": CURRENT_MONTH,
        "plant_now_eligible": plant_now_eligible, "planting_status": planting_status,
        "calendar_compatible": calendar_ok,
        "current_window": current_window_label,
        "current_window_start": win_start, "current_window_end": win_end,
        "next_window_start_month": nxt_start, "next_window_end_month": nxt_end,
        "next_window_year": nxt_year, "next_window_label": nxt_label,
        "next_season_name": nxt_season,
        "rainfall_score_mean": mean_rf, "rainfall_label": rf_label,
        "temperature_score": mean_temp, "temperature_label": temp_label,
        "agronomic_score_mean": mean_agro, "seasonal_score_mean": mean_seasonal,
        "climate_status": climate_status,
        "evidence_completeness": completeness,
        "observed_months": len(chirps_2026_aligned),
    })

    # Save rasters
    out_rain = CLIM_DIR / f"{crop}_rainfall_score_2026_{CURRENT_MONTH:02d}_250m.tif"
    with rasterio.open(out_rain, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
        dtype='float32', crs=RASTER_CRS, transform=TRANSFORM, nodata=-999) as dst:
        dst.write(rf_score, 1)

    out_season = CLIM_DIR / f"{crop}_seasonal_suitability_2026_250m.tif"
    with rasterio.open(out_season, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
        dtype='float32', crs=RASTER_CRS, transform=TRANSFORM, nodata=-999) as dst:
        dst.write(seasonal_score, 1)

    print(f"    Calendar: {planting_status}, Window: {current_window_label}, Next: {nxt_label}")
    print(f"    RF={mean_rf:.3f}({rf_label}), Temp={mean_temp:.3f}({temp_label})")
    print(f"    Agro={mean_agro:.3f}, Seasonal={mean_seasonal:.3f}, Status={climate_status}")

results_df = pd.DataFrame(results)
results_df.to_csv(REC_DIR / "crop_seasonal_summary_2026.csv", index=False)
print(f"\n  Seasonal summary saved")

# =========================================================================
# SECTION 10: BEST CROP CURRENT SEASON MAP
# =========================================================================
print("\n--- 10. BEST CROP CURRENT SEASON MAP ---")

best_crop_seasonal = np.zeros((ROWS, COLS), dtype=np.uint8)
best_score_seasonal = np.zeros((ROWS, COLS), dtype=np.float32)
crop_code_map = {"maize": 1, "groundnut": 2, "cotton": 3, "sorghum": 4, "rice": 5, "coconut": 6}

for crop in crop_list:
    out_season = CLIM_DIR / f"{crop}_seasonal_suitability_2026_250m.tif"
    if out_season.exists():
        with rasterio.open(out_season) as src:
            seasonal = src.read(1)
        code = crop_code_map[crop]
        better = seasonal > best_score_seasonal
        best_crop_seasonal[better] = code
        best_score_seasonal[better] = seasonal[better]

best_crop_path = REC_DIR / "best_crop_current_season_2026_250m.tif"
with rasterio.open(best_crop_path, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
    dtype='uint8', crs=RASTER_CRS, transform=TRANSFORM, nodata=0) as dst:
    dst.write(best_crop_seasonal, 1)

print(f"  Best crop seasonal map saved")
unique, counts = np.unique(best_crop_seasonal[best_crop_seasonal > 0], return_counts=True)
total_valid = best_crop_seasonal[best_crop_seasonal > 0].size
code_to_name = {v: k for k, v in crop_code_map.items()}
for u, c in zip(unique, counts):
    name = code_to_name.get(u, f"code_{u}")
    print(f"    {name}: {c} cells ({c/total_valid*100:.1f}%)")

# =========================================================================
# SECTION 10B: PLANT-NOW ANNUAL CROP MAP
# =========================================================================
print("\n--- 10B. PLANT-NOW ANNUAL CROP MAP ---")

annual_crops = [c for c in crop_list if c != "coconut"]
annual_eligible = {}
for crop in annual_crops:
    compat, season, start, end = crop_calendar_compatibility(crop, CURRENT_MONTH)
    annual_eligible[crop] = compat
    status = "ELIGIBLE" if compat else "NOT ELIGIBLE"
    print(f"  {crop}: {status}")

any_annual_eligible = any(annual_eligible.values())
print(f"  Any annual crop eligible in September: {any_annual_eligible}")

plant_now_map = np.zeros((ROWS, COLS), dtype=np.uint8)
plant_now_score = np.zeros((ROWS, COLS), dtype=np.float32)

if any_annual_eligible:
    for crop in annual_crops:
        if not annual_eligible[crop]:
            continue
        out_season = CLIM_DIR / f"{crop}_seasonal_suitability_2026_250m.tif"
        if out_season.exists():
            with rasterio.open(out_season) as src:
                seasonal = src.read(1)
            code = crop_code_map[crop]
            better = seasonal > plant_now_score
            plant_now_map[better] = code
            plant_now_score[better] = seasonal[better]
    plant_now_map[plant_now_map == 0] = 0
    print("  Plant-now map: best eligible annual crop per cell")
else:
    plant_now_map[:] = 0
    plant_now_score[:] = -999
    print("  Plant-now map: NO annual crop in planting window (all NoData)")

plant_now_path = REC_DIR / "best_annual_crop_plant_now_2026_09_250m.tif"
with rasterio.open(plant_now_path, 'w', driver='GTiff', height=ROWS, width=COLS, count=1,
    dtype='uint8', crs=RASTER_CRS, transform=TRANSFORM, nodata=0) as dst:
    dst.write(plant_now_map, 1)

if any_annual_eligible:
    unique_pn, counts_pn = np.unique(plant_now_map[plant_now_map > 0], return_counts=True)
    total_pn = np.sum(plant_now_map > 0)
    for u, c in zip(unique_pn, counts_pn):
        name = code_to_name.get(u, f"code_{u}")
        print(f"    {name}: {c} cells ({c/total_pn*100:.1f}%)")
else:
    print("  All cells: NoData (no annual crop currently in sowing window)")

print(f"  Plant-now map saved: {plant_now_path}")

# =========================================================================
# SECTION 11: CLICK-LOCATION ENGINE
# =========================================================================
print("\n--- 11. CLICK-LOCATION ENGINE ---")

def evaluate_crop_planting_month(cell_id, crop, planting_month, planting_year=2026):
    row = cell_id // COLS
    col = cell_id % COLS
    if row >= ROWS or col >= COLS:
        return {"error": "Invalid cell_id"}
    agro = load_crop_suitability(crop)
    agro_val = float(agro[row, col]) if agro is not None else None
    rf_score, rf_label = rainfall_suitability_for_month(crop, planting_month)
    temp_score, temp_label = temperature_suitability_for_month(crop, planting_month)
    calendar_ok, window_name, win_start, win_end = crop_calendar_compatibility(crop, planting_month)
    nxt_start, nxt_end, nxt_year, nxt_season, nxt_label = find_next_planting_window(crop, planting_month, planting_year)
    calendar_factor = 1.0 if calendar_ok else 0.3
    if agro_val is not None:
        seasonal = 0.3 * agro_val + 0.3 * rf_score[row, col] + 0.2 * temp_score + 0.2 * calendar_factor
    else:
        seasonal = 0.3 * rf_score[row, col] + 0.2 * temp_score + 0.2 * calendar_factor

    crop_type = "perennial" if crop == "coconut" else "annual"
    if calendar_ok:
        planting_status = "IN_WINDOW"
        current_window_label = f"{MONTH_ABBR[win_start]}-{MONTH_ABBR[win_end]} {planting_year}"
    else:
        planting_status = "OUTSIDE_WINDOW"
        current_window_label = "None"

    warnings_list = []
    if not calendar_ok:
        warnings_list.append(f"Month {planting_month} outside official windows for {crop}")
    if rf_score[row, col] < 0.3:
        warnings_list.append("Low rainfall suitability")
    if temp_score < 0.3:
        warnings_list.append("Temperature outside optimal range")
    if agro_val is not None and agro_val < 0.5:
        warnings_list.append("Moderate to low long-term agronomic suitability")

    return {
        "cell_id": cell_id, "crop": crop, "crop_type": crop_type,
        "planting_month": planting_month, "month_name": MONTH_ABBR[planting_month],
        "agronomic_suitability": agro_val,
        "rainfall_score": float(rf_score[row, col]), "rainfall_evidence": rf_label,
        "temperature_score": temp_score, "temperature_evidence": temp_label,
        "calendar_compatible": calendar_ok,
        "planting_status": planting_status,
        "current_window": current_window_label,
        "current_window_start": win_start, "current_window_end": win_end,
        "seasonal_score": float(np.clip(seasonal, 0, 1)),
        "next_window_start_month": nxt_start, "next_window_end_month": nxt_end,
        "next_window_year": nxt_year, "next_window_label": nxt_label,
        "next_season_name": nxt_season,
        "warnings": warnings_list,
        "observed_months_2026": len(chirps_2026_aligned),
    }

def evaluate_location_full(cell_id, planting_month=9, planting_year=2026):
    """Full location evaluation for all crops."""
    row = cell_id // COLS
    col = cell_id % COLS
    if row >= ROWS or col >= COLS:
        return {"error": "Invalid cell_id"}

    crop_details = []
    annual_eligible_crops = []
    for crop in crop_list:
        res = evaluate_crop_planting_month(cell_id, crop, planting_month, planting_year)
        crop_details.append(res)
        if res["crop_type"] == "annual" and res["plant_now_eligible"] if "plant_now_eligible" in res else res["calendar_compatible"]:
            annual_eligible_crops.append(crop)

    annual_best = None
    if annual_eligible_crops:
        best_score = -1
        for d in crop_details:
            if d["crop"] in annual_eligible_crops and d["seasonal_score"] > best_score:
                best_score = d["seasonal_score"]
                annual_best = d["crop"]

    coconut_detail = next((d for d in crop_details if d["crop"] == "coconut"), None)
    coconut_in_window = coconut_detail["calendar_compatible"] if coconut_detail else False

    return {
        "cell_id": cell_id,
        "long_term_best_crop": None,
        "seasonal_best_crop": None,
        "plant_now": {
            "annual_crop_recommendation": annual_best,
            "annual_crop_available_now": len(annual_eligible_crops) > 0,
            "eligible_annuals": annual_eligible_crops,
            "perennial_option": "coconut" if coconut_in_window else None,
            "perennial_in_window": coconut_in_window,
            "explanation": _build_plant_now_explanation(annual_best, annual_eligible_crops, coconut_in_window, planting_month, planting_year),
        },
        "crop_details": crop_details,
    }

def _build_plant_now_explanation(annual_best, annual_eligibles, coconut_in_window, month, year):
    month_name = MONTH_NAMES[month]
    parts = []
    if annual_best:
        parts.append(f"Best eligible annual: {annual_best} (in sowing window)")
    else:
        parts.append(f"No annual crop in sowing window for {month_name} {year}")
    if coconut_in_window:
        parts.append("Coconut: perennial establishment window active")
    return "; ".join(parts)

# Test cases
print("\n  Test locations:")
test_cases = [
    ("Central plains (cell 1301)", 1301, "maize"),
    ("Western terrain (cell 14114)", 14114, "rice"),
    ("Southern area (cell 7686)", 7686, "coconut"),
]
for name, cid, crop in test_cases:
    res = evaluate_crop_planting_month(cid, crop, CURRENT_MONTH, CURRENT_YEAR)
    print(f"    {name}:")
    print(f"      seasonal={res['seasonal_score']:.3f}, rf={res['rainfall_score']:.3f}, temp={res['temperature_score']:.3f}")
    print(f"      status={res['planting_status']}, window={res['current_window']}, next={res['next_window_label']}")
    for w in res["warnings"]:
        print(f"      WARNING: {w}")

print("\n  Full location evaluations:")
for name, cid, _ in test_cases:
    loc = evaluate_location_full(cid, CURRENT_MONTH, CURRENT_YEAR)
    pn = loc["plant_now"]
    print(f"    {name}:")
    print(f"      Plant-now: {pn['explanation']}")

# =========================================================================
# SECTION 12: FULL OUTPUT TABLE
# =========================================================================
print("\n--- 12. FULL OUTPUT TABLE ---")

output_rows = []
for crop in crop_list:
    agro = load_crop_suitability(crop)
    rf_score, rf_label = rainfall_suitability_for_month(crop, CURRENT_MONTH)
    temp_score, temp_label = temperature_suitability_for_month(crop, CURRENT_MONTH)
    calendar_ok, window_name, win_start, win_end = crop_calendar_compatibility(crop, CURRENT_MONTH)
    nxt_start, nxt_end, nxt_year, nxt_season, nxt_label = find_next_planting_window(crop, CURRENT_MONTH, CURRENT_YEAR)
    cstatus = results_df[results_df["crop"] == crop]["climate_status"].values[0] if len(results_df[results_df["crop"] == crop]) > 0 else "UNKNOWN"
    crop_type = "perennial" if crop == "coconut" else "annual"
    if calendar_ok:
        plant_now = True
        pstatus = "IN_WINDOW"
        cwindow = f"{MONTH_ABBR[win_start]}-{MONTH_ABBR[win_end]} {CURRENT_YEAR}"
    else:
        plant_now = False
        pstatus = "OUTSIDE_WINDOW"
        cwindow = "None"
    for i in range(ROWS * COLS):
        ri, ci = i // COLS, i % COLS
        agro_val = float(agro[ri, ci]) if agro is not None else None
        rf_val = float(rf_score[ri, ci])
        cal_factor = 1.0 if calendar_ok else 0.3
        if agro_val is not None:
            seasonal = 0.3 * agro_val + 0.3 * rf_val + 0.2 * temp_score + 0.2 * cal_factor
        else:
            seasonal = 0.3 * rf_val + 0.2 * temp_score + 0.2 * cal_factor
        output_rows.append({
            "cell_id": i, "crop": crop, "crop_type": crop_type,
            "agronomic_score": agro_val,
            "rainfall_score": rf_val, "rainfall_evidence": rf_label,
            "temperature_score": temp_score, "temperature_evidence": temp_label,
            "seasonal_score": float(np.clip(seasonal, 0, 1)),
            "plant_now_eligible": plant_now,
            "planting_status": pstatus,
            "current_window_status": cwindow,
            "current_window_start": win_start, "current_window_end": win_end,
            "next_window_start_month": nxt_start, "next_window_end_month": nxt_end,
            "next_window_year": nxt_year, "next_season_name": nxt_season,
            "next_window_label": nxt_label,
            "climate_status": cstatus,
            "observed_month_count": len(chirps_2026_aligned),
            "dynamic_evidence_completeness": f"{len(chirps_2026_aligned)}/12",
        })

output_df = pd.DataFrame(output_rows)
out_path = REC_DIR / "crop_seasonal_recommendations_2026_250m.parquet"
output_df.to_parquet(out_path, index=False)
print(f"  Output table: {len(output_df)} rows")
print(f"  Path: {out_path}")

# =========================================================================
# SECTION 13: AUTOMATED VALIDATION
# =========================================================================
print("\n--- 13. AUTOMATED VALIDATION ---")

errors = []
for col_name in ["agronomic_score", "rainfall_score", "temperature_score", "seasonal_score"]:
    vals = output_df[col_name].dropna()
    if vals.min() < -0.01 or vals.max() > 1.01:
        errors.append(f"{col_name} out of range: [{vals.min():.4f}, {vals.max():.4f}]")

crops_found = set(output_df["crop"].unique())
if crops_found != set(crop_list):
    errors.append(f"Crop mismatch: found={crops_found}, expected={set(crop_list)}")

if len(output_df) != len(crop_list) * ROWS * COLS:
    errors.append(f"Row count: {len(output_df)} vs expected {len(crop_list) * ROWS * COLS}")

for crop in crop_list:
    p = CLIM_DIR / f"{crop}_seasonal_suitability_2026_250m.tif"
    if not p.exists():
        errors.append(f"Missing: {p.name}")

if not best_crop_path.exists():
    errors.append(f"Missing best crop map")
if not plant_now_path.exists():
    errors.append(f"Missing plant-now map")
if not clim_out.exists():
    errors.append(f"Missing climatology")

for m in downloaded:
    p = CLIM_DIR / f"rainfall_anomaly_2026_{m:02d}_abs.tif"
    if not p.exists():
        errors.append(f"Missing anomaly: {p.name}")

# Temporal logic validation for September 2026
print("\n  Temporal logic validation (September 2026):")
expected_windows = {
    "maize": (False, None, "Rabi"),
    "groundnut": (False, None, "Rabi"),
    "cotton": (False, None, "Rabi"),
    "sorghum": (False, None, "Kharif"),
    "rice": (False, None, "Rabi"),
    "coconut": (True, None, "Perennial"),
}
expected_next = {
    "maize": "Oct-Nov 2026",
    "groundnut": "Oct-Nov 2026",
    "cotton": "Oct-Nov 2026",
    "sorghum": "Jul 2027",
    "rice": "Oct-Nov 2026",
    "coconut": "Jun-Sep 2027",
}
for crop in crop_list:
    row = results_df[results_df["crop"] == crop].iloc[0]
    exp_in_window, _, exp_season = expected_windows[crop]
    exp_next = expected_next[crop]
    got_in_window = row["calendar_compatible"]
    got_next = row["next_window_label"]
    crop_type = "perennial" if crop == "coconut" else "annual"

    in_window_ok = got_in_window == exp_in_window
    next_ok = got_next == exp_next
    status = "OK" if (in_window_ok and next_ok) else "FAIL"
    if status == "FAIL":
        errors.append(f"{crop}: expected in_window={exp_in_window}, got={got_in_window}; expected next={exp_next}, got={got_next}")
    print(f"    {crop:10s}: in_window={got_in_window} ({'OK' if in_window_ok else 'FAIL'}), next={got_next} ({'OK' if next_ok else 'FAIL'})")

# Year-rollover check: sorghum next should be 2027 (not 2026)
sorghum_row = results_df[results_df["crop"] == "sorghum"].iloc[0]
if sorghum_row["next_window_year"] != 2027:
    errors.append(f"Sorghum year-rollover: expected 2027, got {sorghum_row['next_window_year']}")
print(f"    Year-rollover (sorghum): {sorghum_row['next_window_year']} ({'OK' if sorghum_row['next_window_year'] == 2027 else 'FAIL'})")

# Plant-now eligibility check: only coconut should be eligible
eligible_crops = set(results_df[results_df["plant_now_eligible"] == True]["crop"].unique())
expected_eligible = {"coconut"}
if eligible_crops != expected_eligible:
    errors.append(f"Plant-now eligible: expected {expected_eligible}, got {eligible_crops}")
print(f"    Plant-now eligible: {eligible_crops} ({'OK' if eligible_crops == expected_eligible else 'FAIL'})")

if errors:
    print("\n  VALIDATION FAILED:")
    for e in errors:
        print(f"    - {e}")
else:
    print("\n  All checks PASSED")

elapsed = time.time() - t0
print(f"\n{'=' * 70}")
print(f"PHASE 5B COMPLETE ({elapsed:.0f}s)")
print(f"{'=' * 70}")
print(f"Reference: September 2026")
print(f"Current year climate:")
print(f"  CHIRPS rainfall: Jan-Aug 2026 ({len(downloaded)} months OBSERVED)")
print(f"  NASA POWER temperature: Jan-Jul 2026 ({len(nasa_2026)} months OBSERVED)")
print(f"  Climatology: 2015-2024 (10 years)")
print(f"Crops: {', '.join(crop_list)}")
print(f"Planting windows:")
for crop in crop_list:
    r = results_df[results_df["crop"] == crop].iloc[0]
    print(f"  {crop:10s}: in_window={r['calendar_compatible']}, next={r['next_window_label']}")
print(f"\nOutputs:")
print(f"  Seasonal rasters: {CLIM_DIR}")
print(f"  Best crop seasonal: {best_crop_path}")
print(f"  Plant-now annual: {plant_now_path}")
print(f"  Output table: {out_path}")
print(f"  Seasonal summary: {REC_DIR / 'crop_seasonal_summary_2026.csv'}")
