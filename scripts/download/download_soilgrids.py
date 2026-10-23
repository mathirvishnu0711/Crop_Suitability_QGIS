"""
Download Soil Data from SoilGrids (ISRIC World Soil Information)
Source: https://soilgrids.org

SoilGrids provides global soil property predictions at 250m resolution.
Properties include pH, organic carbon, nitrogen, texture (sand/silt/clay),
and other soil characteristics.

API: REST API (no authentication required for basic queries)
Reference: https://rest.soilgrids.org/
"""
import os
import sys
import json
import time
import requests
from pathlib import Path
from datetime import datetime

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
import geopandas as gpd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utilities.core import (
    PROJECT_ROOT, RAW_DIR, LOGS_DIR,
    COIMBATORE_BBOX, setup_logging, save_validation_report, file_already_downloaded
)

logger = setup_logging("download_soilgrids", LOGS_DIR)
SOIL_DIR = RAW_DIR / "soil"

# SoilGrids properties to download
# Format: (property_code, description, units)
SOIL_PROPERTIES = [
    ("phh2o", "Soil pH", "pH units"),
    ("nitrogen", "Total Nitrogen", "g/kg"),
    ("soc", "Soil Organic Carbon", "dg/kg"),
    ("sand", "Sand content", "g/kg"),
    "silt": "Silt content",
    "clay": "Clay content",
    "cec": "Cation Exchange Capacity",
    "bulkdensity": "Bulk Density",
    "cfvo": "Coarse Fragments",
    "texturesubclass": "Texture Subclass",
]

# Simplified property list for this project
TARGET_PROPERTIES = [
    ("phh2o", "Soil pH", "pH units"),
    ("nitrogen", "Total Nitrogen", "g/kg"),
    ("soc", "Soil Organic Carbon", "dg/kg"),
    ("sand", "Sand content", "g/kg"),
    ("silt", "Silt content", "g/kg"),
    ("clay", "Clay content", "g/kg"),
    ("cec", "Cation Exchange Capacity", "cmol/kg"),
    ("bdod", "Bulk Density", "cg/cm³"),
]

SOIL_DEPTHS = [
    ("0-5cm", "0-5"),
    ("5-15cm", "5-15"),
    ("15-30cm", "15-30"),
    ("30-60cm", "30-60"),
    ("60-100cm", "60-100"),
    ("100-200cm", "100-200"),
]

SOIL_VALUES = ["Q0.05", "Q0.5", "Q0.85"]  # Lower, median, upper quantiles

def build_soilgrids_url(property_code, depth_range, quantile="Q0.5"):
    """
    Build SoilGrids REST API URL.
    
    API endpoint: https://rest.soilgrids.org/soilgrids/v2.0/properties/query
    """
    base_url = "https://rest.soilgrids.org/soilgrids/v2.0/properties/query"
    
    # Coimbatore bounding box
    coords = f"{COIMBATORE_BBOX['min_lon']},{COIMBATORE_BBOX['min_lat']},{COIMBATORE_BBOX['max_lon']},{COIMBATORE_BBOX['max_lat']}"
    
    url = f"{base_url}?property={property_code}&depth={depth_range}&value={quantile}&lon={COIMBATORE_BBOX['min_lon']}&lat={COIMBATORE_BBOX['min_lat']}&lon={COIMBATORE_BBOX['max_lon']}&lat={COIMBATORE_BBOX['max_lat']}"
    
    return url

def download_soil_property_grid(property_code, property_name, depth_name, depth_range):
    """
    Download a soil property as a raster grid for Coimbatore.
    
    SoilGrids provides point queries and also has a tile-based download.
    For spatial analysis, we need the raster data.
    """
    output_file = SOIL_DIR / f"soilgrids_{property_code}_{depth_name.replace('-','_')}.tif"
    
    if file_already_downloaded(output_file, min_size_kb=100):
        logger.info(f"Already downloaded: {output_file}")
        return output_file
    
    # SoilGrids v2.0 provides global tiles
    # We can access them via the tile server
    # Format: /soilgrids/v2.0/properties/{property}/maps/{quantile}/
    
    # Alternative: Use the SoilGrids raster tile download
    # The tiles are available at specific URLs
    
    quantile = "Q0.5"  # median prediction
    
    # Build tile URL for the region
    # SoilGrids provides tiles at specific resolutions
    # We'll download the global tile and clip it
    
    tile_url = f"https://maps.isric.org/mapserv?map=/map/soilgrids.map&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGE={property_code}_{depth_name.replace('-','_')}_{quantile}&FORMAT=GeoTIFF&CRS=EPSG:4326&BBOX={COIMBATORE_BBOX['min_lat']},{COIMBATORE_BBOX['min_lon']},{COIMBATORE_BBOX['max_lat']},{COIMBATORE_BBOX['max_lon']}&WIDTH=1000&HEIGHT=1000"
    
    logger.info(f"Downloading {property_name} ({depth_name})...")
    
    try:
        response = requests.get(tile_url, timeout=60, stream=True)
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'tiff' in content_type.lower() or 'geotiff' in content_type.lower() or len(response.content) > 10000:
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Downloaded: {output_file} ({len(response.content) / 1e6:.2f} MB)")
                return output_file
            else:
                logger.warning(f"Response not a GeoTIFF: {content_type}")
        else:
            logger.warning(f"Download failed: HTTP {response.status_code}")
            
    except Exception as e:
        logger.error(f"Download failed: {e}")
    
    return None

def download_soilgrids_properties():
    """
    Download soil properties from SoilGrids REST API.
    
    SoilGrids provides point queries and raster tiles.
    For this project, we'll try the raster tile download first.
    """
    logger.info("Downloading soil properties from SoilGrids...")
    
    downloaded = {}
    
    for prop_code, prop_name, units in TARGET_PROPERTIES:
        logger.info(f"\n--- {prop_name} ({prop_code}) ---")
        
        # Download 0-5cm depth first (most relevant for crops)
        depth_name = "0-5cm"
        depth_range = "0-5cm"
        
        filepath = download_soil_property_grid(
            prop_code, prop_name, depth_name, depth_range
        )
        
        if filepath:
            downloaded[prop_code] = {
                "name": prop_name,
                "depth": depth_name,
                "units": units,
                "filepath": str(filepath)
            }
        
        # Be respectful to the API
        time.sleep(1)
    
    return downloaded

def download_soilgrids_global_tile():
    """
    Download a global SoilGrids tile and clip to Coimbatore.
    
    SoilGrids provides global rasters that can be downloaded.
    This is an alternative approach for when the API is slow.
    """
    logger.info("Attempting global tile download from SoilGrids...")
    
    # SoilGrids provides pre-computed global tiles
    # These are available at: https://files.isric.org/soilgrids/latest/data/
    
    # For pH (most common):
    # https://files.isric.org/soilgrids/latest/data/phh2o/
    
    output_file = SOIL_DIR / "soilgrids_phh2o_global.tif"
    
    if file_already_downloaded(output_file, min_size_kb=10000):
        logger.info(f"Already downloaded: {output_file}")
        return output_file
    
    # Try to download the global pH tile
    url = "https://files.isric.org/soilgrids/latest/data/phh2o/phh2o_0-5cm_mean.tif"
    
    try:
        logger.info(f"Downloading global pH tile from: {url}")
        response = requests.get(url, timeout=120, stream=True)
        
        if response.status_code == 200:
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(output_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            pct = (downloaded / total_size) * 100
                            if pct % 20 == 0:
                                logger.info(f"Download progress: {pct:.0f}%")
            
            logger.info(f"Downloaded global tile: {output_file} ({downloaded / 1e6:.1f} MB)")
            return output_file
        else:
            logger.warning(f"Failed to download global tile: HTTP {response.status_code}")
            
    except Exception as e:
        logger.error(f"Global tile download failed: {e}")
    
    return None

def clip_to_coimbatore(tiff_path, output_path):
    """Clip a raster to Coimbatore district extent."""
    try:
        import rasterio.mask
        
        # Load Coimbatore boundary
        boundary_dir = RAW_DIR / "boundary"
        boundary_files = list(boundary_dir.glob("*.gpkg")) + list(boundary_dir.glob("*.geojson"))
        
        if not boundary_files:
            logger.warning("No boundary file found. Using bounding box clip.")
            # Clip by bounding box
            with rasterio.open(tiff_path) as src:
                from rasterio.windows import from_bounds
                window = from_bounds(
                    COIMBATORE_BBOX["min_lon"],
                    COIMBATORE_BBOX["min_lat"],
                    COIMBATORE_BBOX["max_lon"],
                    COIMBATORE_BBOX["max_lat"],
                    src.transform
                )
                data = src.read(1, window=window)
                transform = src.window_transform(window)
                
                with rasterio.open(
                    output_path, 'w',
                    driver='GTiff',
                    height=data.shape[0],
                    width=data.shape[1],
                    count=1,
                    dtype=data.dtype,
                    crs=src.crs,
                    transform=transform,
                    nodata=src.nodata
                ) as dst:
                    dst.write(data, 1)
            
            logger.info(f"Clipped to bounding box: {output_path}")
            return output_path
        
    except Exception as e:
        logger.error(f"Clipping failed: {e}")
    
    return tiff_path

def main():
    """Main download function."""
    logger.info("=" * 60)
    logger.info("DOWNLOADING SOIL DATA FROM SOILGRIDS")
    logger.info("=" * 60)
    
    SOIL_DIR.mkdir(parents=True, exist_ok=True)
    
    # Strategy 1: Try SoilGrids REST API for each property
    logger.info("\n--- Strategy 1: SoilGrids REST API ---")
    downloaded_api = download_soilgrids_properties()
    
    # Strategy 2: Download global tiles if API fails
    if len(downloaded_api) < 3:
        logger.info("\n--- Strategy 2: Global tile download ---")
        global_tile = download_soilgrids_global_tile()
        if global_tile:
            logger.info("Global tile downloaded successfully")
    
    # Generate validation report
    validation = {
        "dataset": "SoilGrids 250m",
        "source": "ISRIC World Soil Information",
        "source_url": "https://soilgrids.org",
        "download_date": datetime.now().isoformat(),
        "properties_downloaded": downloaded_api,
        "total_properties": len(downloaded_api),
        "status": "DOWNLOADED" if downloaded_api else "PARTIAL",
        "notes": [
            "SoilGrids provides global soil property predictions at 250m resolution",
            "Based on machine learning predictions from soil profile data",
            "Properties: pH, nitrogen, organic carbon, sand, silt, clay, CEC, bulk density",
            "Depth intervals: 0-5cm, 5-15cm, 15-30cm, 30-60cm, 60-100cm, 100-200cm",
            "Median (Q0.5) predictions used for this project",
            "CRS: EPSG:4326 (WGS84)",
        ]
    }
    
    save_validation_report(validation, REPORTS_DIR / "soilgrids_validation.json")
    
    # Create metadata for each property
    for prop_code, info in downloaded_api.items():
        metadata = {
            "dataset_name": f"SoilGrids - {info['name']}",
            "category": "soil",
            "variable": prop_code,
            "provider": "ISRIC World Soil Information",
            "source_url": "https://soilgrids.org",
            "local_path": info['filepath'],
            "format": ".tif",
            "crs": "EPSG:4326",
            "spatial_resolution": "250m (approx 0.00225 degrees)",
            "temporal_resolution": "static (based on global model)",
            "temporal_start": "2021",
            "temporal_end": "2021",
            "units": info['units'],
            "depth": info['depth'],
            "coverage": "Global (covering Coimbatore District, Tamil Nadu, India)",
            "license": "CC BY 4.0",
            "status": "DOWNLOADED",
            "access_date": datetime.now().isoformat(),
            "notes": f"SoilGrids prediction for {info['name']} at {info['depth']} depth. Median (Q0.5) prediction."
        }
        
        with open(METADATA_DIR / f"soil_{prop_code}_metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
    
    logger.info(f"\nSoil data download complete!")
    logger.info(f"Properties downloaded: {len(downloaded_api)}")
    for prop, info in downloaded_api.items():
        logger.info(f"  - {info['name']} ({info['depth']}): {info['filepath']}")
    
    return downloaded_api

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\nSoil data downloaded: {len(result)} properties")
        for prop, info in result.items():
            print(f"  {info['name']}: {info['filepath']}")
    else:
        print("\nSoil data download incomplete. See log for details.")
