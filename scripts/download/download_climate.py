"""
Download Climate Data for Coimbatore District
Sources:
- CHIRPS (Climate Hazards Group InfraRed Precipitation with Station data)
  -> precipitation, 0.05° resolution, 1981-present
- NASA POWER (Prediction Of Worldwide Energy Resources)
  -> temperature, precipitation, solar radiation
- ERA5-Land (if CDS API key available)

CHIRPS is preferred for rainfall due to its high quality and long record.
NASA POWER is excellent for temperature and additional climate variables.
"""
import os
import sys
import json
import time
import requests
from pathlib import Path
from datetime import datetime
from io import BytesIO

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utilities.core import (
    PROJECT_ROOT, RAW_DIR, LOGS_DIR,
    COIMBATORE_BBOX, setup_logging, save_validation_report, file_already_downloaded
)

logger = setup_logging("download_climate", LOGS_DIR)
CLIMATE_DIR = RAW_DIR / "climate"

# ============================================================
# CHIRPS Rainfall Data
# ============================================================
CHIRPS_BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/"

def download_chirps_monthly(year, month):
    """
    Download CHIRPS monthly precipitation data.
    
    Source: https://data.chc.ucsb.edu/products/CHIRPS-2.0/
    Format: GeoTIFF, 0.05° resolution (~5.5km)
    Coverage: Global land areas, 1981-present
    """
    filename = f"chirps-v2.0.{year}.{month:02d}.tif"
    url = f"{CHIRPS_BASE_URL}global_monthly/tifs/{year}/{filename}"
    
    output_file = CLIMATE_DIR / "chirps" / filename
    
    if file_already_downloaded(output_file, min_size_kb=100):
        logger.info(f"Already downloaded: {filename}")
        return output_file
    
    try:
        logger.info(f"Downloading CHIRPS: {filename}")
        response = requests.get(url, timeout=60, stream=True)
        
        if response.status_code == 200:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'wb') as f:
                f.write(response.content)
            logger.info(f"Downloaded: {filename} ({len(response.content) / 1e6:.2f} MB)")
            return output_file
        else:
            logger.warning(f"Failed to download {filename}: HTTP {response.status_code}")
            
    except Exception as e:
        logger.error(f"Failed to download {filename}: {e}")
    
    return None

def download_chirps_annual():
    """
    Download CHIRPS annual precipitation data.
    These are smaller files covering full years.
    """
    logger.info("Downloading CHIRPS annual precipitation data...")
    
    output_dir = CLIMATE_DIR / "chirps_annual"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # CHIRPS annual sums
    downloaded = []
    
    # Download recent years (2015-2024)
    for year in range(2015, 2025):
        filename = f"chirps-v2.0.{year}.tif"
        url = f"{CHIRPS_BASE_URL}global_annual/tifs/{filename}"
        output_file = output_dir / filename
        
        if file_already_downloaded(output_file, min_size_kb=1000):
            logger.info(f"Already downloaded: {filename}")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading CHIRPS annual: {filename}")
            response = requests.get(url, timeout=60, stream=True)
            
            if response.status_code == 200:
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                downloaded.append(output_file)
                logger.info(f"Downloaded: {filename}")
            else:
                logger.warning(f"Failed: {filename} (HTTP {response.status_code})")
                
        except Exception as e:
            logger.error(f"Failed: {filename} - {e}")
        
        time.sleep(0.5)  # Rate limiting
    
    return downloaded

# ============================================================
# NASA POWER Temperature and Climate Data
# ============================================================
NASA_POWER_BASE_URL = "https://power.larc.nasa.gov/api/temporal/"

def download_nasa_power_monthly(variables, start_year=2015, end_year=2024):
    """
    Download monthly climate data from NASA POWER API.
    
    Source: https://power.larc.nasa.gov/
    Resolution: 0.5° x 0.625° (~50km)
    Coverage: Global, 1981-present (varies by variable)
    
    Variables:
    - T2M: Temperature at 2m (°C)
    - T2M_MAX: Maximum temperature at 2m (°C)
    - T2M_MIN: Minimum temperature at 2m (°C)
    - PRECTOTCORR: Precipitation (mm/day)
    - ALLSKY_SFC_SW_DWN: Solar radiation (MJ/m²/day)
    - RH2M: Relative humidity at 2m (%)
    - WS2M: Wind speed at 2m (m/s)
    """
    logger.info("Downloading NASA POWER climate data...")
    
    output_dir = CLIMATE_DIR / "nasa_power"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Coimbatore coordinates for point query
    lat = 11.15
    lon = 76.95
    
    # NASA POWER API endpoint
    all_variables = ",".join(variables)
    
    url = (
        f"{NASA_POWER_BASE_URL}monthly/point?"
        f"parameters={all_variables}"
        f"&community=AG"
        f"&longitude={lon}"
        f"&latitude={lat}"
        f"&start={start_year}01"
        f"&end={end_year}12"
        f"&format=JSON"
    )
    
    output_file = output_dir / f"nasa_power_monthly_{start_year}_{end_year}.json"
    
    if file_already_downloaded(output_file, min_size_kb=10):
        logger.info(f"Already downloaded: {output_file}")
        return output_file
    
    try:
        logger.info(f"Requesting NASA POWER data for ({lat}, {lon})")
        logger.info(f"Variables: {all_variables}")
        logger.info(f"Period: {start_year}-{end_year}")
        
        response = requests.get(url, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            with open(output_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Downloaded NASA POWER data: {output_file}")
            
            # Also save as CSV for easier use
            if "properties" in data and "parameter" in data["properties"]:
                params = data["properties"]["parameter"]
                df_data = {}
                for var_name, var_data in params.items():
                    dates = []
                    values = []
                    for date_str, value in var_data.items():
                        if date_str != "ANN":
                            dates.append(date_str)
                            values.append(value)
                    if dates:
                        df_data[f"{var_name}_date"] = dates
                        df_data[var_name] = values
                
                if df_data:
                    df = pd.DataFrame(df_data)
                    csv_file = output_dir / f"nasa_power_monthly_{start_year}_{end_year}.csv"
                    df.to_csv(csv_file, index=False)
                    logger.info(f"Saved CSV: {csv_file}")
            
            return output_file
        else:
            logger.warning(f"NASA POWER request failed: HTTP {response.status_code}")
            
    except Exception as e:
        logger.error(f"NASA POWER download failed: {e}")
    
    return None

def download_nasa_power_daily(variable, start_year=2020, end_year=2024):
    """
    Download daily NASA POWER data for a specific variable.
    Useful for more detailed temporal analysis.
    """
    logger.info(f"Downloading daily NASA POWER data for {variable}...")
    
    output_dir = CLIMATE_DIR / "nasa_power_daily"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    lat = 11.15
    lon = 76.95
    
    url = (
        f"{NASA_POWER_BASE_URL}daily/point?"
        f"parameters={variable}"
        f"&community=AG"
        f"&longitude={lon}"
        f"&latitude={lat}"
        f"&start={start_year}0101"
        f"&end={end_year}1231"
        f"&format=JSON"
    )
    
    output_file = output_dir / f"nasa_power_daily_{variable}_{start_year}_{end_year}.json"
    
    if file_already_downloaded(output_file, min_size_kb=10):
        logger.info(f"Already downloaded: {output_file}")
        return output_file
    
    try:
        response = requests.get(url, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            with open(output_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Downloaded daily data: {output_file}")
            return output_file
            
    except Exception as e:
        logger.error(f"Download failed: {e}")
    
    return None

def create_climate_summary(downloaded_files):
    """Create a summary of downloaded climate data."""
    summary = {
        "download_date": datetime.now().isoformat(),
        "chirps": {
            "status": "DOWNLOADED" if any("chirps" in str(f).lower() for f in downloaded_files) else "NOT_DOWNLOADED",
            "files": [str(f.relative_to(PROJECT_ROOT)) for f in downloaded_files if "chirps" in str(f).lower()]
        },
        "nasa_power": {
            "status": "DOWNLOADED" if any("nasa_power" in str(f).lower() for f in downloaded_files) else "NOT_DOWNLOADED",
            "files": [str(f.relative_to(PROJECT_ROOT)) for f in downloaded_files if "nasa_power" in str(f).lower()]
        },
        "notes": [
            "CHIRPS: 0.05° resolution (~5.5km), 1981-present, best for rainfall",
            "NASA POWER: 0.5° x 0.625° (~50km), 1981-present, good for temperature/radiation",
            "For Coimbatore District, CHIRPS provides higher resolution rainfall data",
            "NASA POWER provides additional variables: temperature, humidity, solar radiation",
            "Both sources are publicly available without authentication"
        ]
    }
    return summary

def main():
    """Main download function."""
    logger.info("=" * 60)
    logger.info("DOWNLOADING CLIMATE DATA FOR COIMBATORE")
    logger.info("=" * 60)
    
    CLIMATE_DIR.mkdir(parents=True, exist_ok=True)
    all_downloaded = []
    
    # ========================================
    # 1. CHIRPS Monthly Rainfall
    # ========================================
    logger.info("\n--- CHIRPS Monthly Rainfall Data ---")
    
    # Download recent years (2015-2024)
    chirps_files = []
    for year in range(2015, 2025):
        for month in range(1, 13):
            filepath = download_chirps_monthly(year, month)
            if filepath:
                chirps_files.append(filepath)
            time.sleep(0.2)  # Rate limiting
    
    all_downloaded.extend(chirps_files)
    logger.info(f"CHIRPS monthly files downloaded: {len(chirps_files)}")
    
    # Also download annual aggregates
    logger.info("\n--- CHIRPS Annual Rainfall Data ---")
    chirps_annual = download_chirps_annual()
    all_downloaded.extend(chirps_annual)
    logger.info(f"CHIRPS annual files downloaded: {len(chirps_annual)}")
    
    # ========================================
    # 2. NASA POWER Monthly Climate
    # ========================================
    logger.info("\n--- NASA POWER Monthly Climate Data ---")
    
    # Variables for crop analysis
    climate_vars = [
        "T2M",           # Temperature at 2m
        "T2M_MAX",       # Maximum temperature
        "T2M_MIN",       # Minimum temperature
        "PRECTOTCORR",   # Precipitation
        "ALLSKY_SFC_SW_DWN",  # Solar radiation
        "RH2M",          # Relative humidity
        "WS2M",          # Wind speed
    ]
    
    nasa_monthly = download_nasa_power_monthly(
        climate_vars, 
        start_year=2015, 
        end_year=2024
    )
    if nasa_monthly:
        all_downloaded.append(nasa_monthly)
    
    # ========================================
    # 3. NASA POWER Daily (recent years)
    # ========================================
    logger.info("\n--- NASA POWER Daily Data ---")
    
    # Download daily temperature and precipitation for recent years
    for var in ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR"]:
        daily_file = download_nasa_power_daily(var, start_year=2020, end_year=2024)
        if daily_file:
            all_downloaded.append(daily_file)
        time.sleep(1)
    
    # ========================================
    # Summary and Validation
    # ========================================
    summary = create_climate_summary(all_downloaded)
    
    validation = {
        "dataset": "Climate Data - Coimbatore",
        "sources": {
            "chirps": {
                "name": "CHIRPS v2.0",
                "provider": "Climate Hazards Center, UC Santa Barbara",
                "url": "https://data.chc.ucsb.edu/products/CHIRPS-2.0/",
                "resolution": "0.05° (~5.5km)",
                "temporal": "1981-present",
                "variable": "Precipitation (mm)",
                "files_downloaded": len(chirps_files)
            },
            "nasa_power": {
                "name": "NASA POWER",
                "provider": "NASA Prediction Of Worldwide Energy Resources",
                "url": "https://power.larc.nasa.gov/",
                "resolution": "0.5° x 0.625° (~50km)",
                "temporal": "1981-present",
                "variables": climate_vars,
                "files_downloaded": 1 if nasa_monthly else 0
            }
        },
        "total_files": len(all_downloaded),
        "download_date": datetime.now().isoformat(),
        "status": "DOWNLOADED" if all_downloaded else "FAILED"
    }
    
    save_validation_report(validation, REPORTS_DIR / "climate_validation.json")
    
    # Save metadata
    metadata = {
        "dataset_name": "Climate Data - Coimbatore District",
        "category": "climate",
        "variables": {
            "precipitation": ["CHIRPS monthly/annual", "NASA POWER PRECTOTCORR"],
            "temperature": ["NASA POWER T2M, T2M_MAX, T2M_MIN"],
            "solar_radiation": ["NASA POWER ALLSKY_SFC_SW_DWN"],
            "humidity": ["NASA POWER RH2M"],
            "wind_speed": ["NASA POWER WS2M"]
        },
        "providers": [
            "Climate Hazards Center, UC Santa Barbara (CHIRPS)",
            "NASA POWER (https://power.larc.nasa.gov/)"
        ],
        "temporal_coverage": "2015-2024 (monthly and daily)",
        "spatial_coverage": "Coimbatore District, Tamil Nadu, India",
        "access_date": datetime.now().isoformat(),
        "notes": summary["notes"]
    }
    
    with open(METADATA_DIR / "climate_metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"\nClimate data download complete!")
    logger.info(f"Total files downloaded: {len(all_downloaded)}")
    
    return all_downloaded

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\nClimate data downloaded: {len(result)} files")
    else:
        print("\nClimate data download incomplete. See log for details.")
