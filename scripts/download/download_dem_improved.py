"""Download better quality DEM for Coimbatore"""
import requests
import json
from pathlib import Path
import rasterio
import numpy as np
from rasterio.transform import from_bounds
from rasterio.crs import CRS

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "terrain"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Coimbatore boundary extent
MIN_LON, MIN_LAT = 76.6474, 10.2087
MAX_LON, MAX_LAT = 77.1690, 11.3968

print("=" * 70)
print("DOWNLOADING IMPROVED DEM")
print("=" * 70)

# Strategy: Download at higher zoom level with proper aspect ratio
# Use zoom 13 instead of 12 for better resolution
# And calculate proper dimensions

z = 13  # Higher zoom = ~30m resolution at equator

def lon_lat_to_tile_xy(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    lat_rad = np.radians(lat)
    y = int((1.0 - np.log(np.tan(lat_rad) + 1.0 / np.cos(lat_rad)) / np.pi) / 2.0 * n)
    return x, y

def tile_xy_to_lon_lat(x, y, z):
    n = 2 ** z
    lon = x / n * 360.0 - 180.0
    lat_rad = np.arctan(np.sinh(np.pi * (1 - 2 * y / n)))
    lat = np.degrees(lat_rad)
    return lon, lat

# Get tile range
x_min, y_min = lon_lat_to_tile_xy(MIN_LON, MAX_LAT, z)
x_max, y_max = lon_lat_to_tile_xy(MAX_LON, MIN_LAT, z)

print("Zoom level: {}".format(z))
print("Tile range: x=[{}, {}], y=[{}, {}]".format(x_min, x_max, y_min, y_max))
print("Number of tiles: {} x {} = {}".format(x_max - x_min + 1, y_max - y_min + 1, 
    (x_max - x_min + 1) * (y_max - y_min + 1)))

# Download tiles
from PIL import Image
import io

tile_size = 512  # Standard terrain tile size
all_tiles = []

for y in range(y_min, y_max + 1):
    for x in range(x_min, x_max + 1):
        url = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png".format(z, x, y)
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                img = Image.open(io.BytesIO(response.content))
                img_array = np.array(img)
                
                # Terrarium encoding
                red = img_array[:, :, 0].astype(np.float64)
                green = img_array[:, :, 1].astype(np.float64)
                blue = img_array[:, :, 2].astype(np.float64)
                elevation = (red * 256.0 + green + blue / 256.0) - 32768.0
                
                tile_lon, tile_lat = tile_xy_to_lon_lat(x, y, z)
                next_lon, next_lat = tile_xy_to_lon_lat(x + 1, y + 1, z)
                
                all_tiles.append({
                    'data': elevation,
                    'x': x, 'y': y,
                    'lon': tile_lon, 'lat': tile_lat,
                    'next_lon': next_lon, 'next_lat': next_lat
                })
                
                print("  Tile ({},{}): elev {:.0f}-{:.0f}m".format(x, y, 
                    np.nanmin(elevation), np.nanmax(elevation)))
            else:
                print("  Tile ({},{}): HTTP {}".format(x, y, response.status_code))
        except Exception as e:
            print("  Tile ({},{}): Error {}".format(x, y, str(e)[:50]))

print("\nDownloaded {} tiles".format(len(all_tiles)))

if all_tiles:
    # Calculate proper output dimensions
    pixel_size_x = 360.0 / (2 ** z)  # degrees per pixel in x
    pixel_size_y = 360.0 / (2 ** z) * np.cos(np.radians((MIN_LAT + MAX_LAT) / 2))  # adjusted for latitude
    
    width = int((MAX_LON - MIN_LON) / pixel_size_x) + tile_size
    height = int((MAX_LAT - MIN_LAT) / pixel_size_y) + tile_size
    
    print("Output dimensions: {} x {} pixels".format(width, height))
    print("Pixel size: {:.6f} x {:.6f} degrees".format(pixel_size_x, pixel_size_y))
    print("Approximate resolution: {:.0f}m x {:.0f}m".format(
        pixel_size_x * 111000 * np.cos(np.radians(11)),
        pixel_size_y * 111000))
    
    # Create output array
    output = np.full((height, width), np.nan, dtype=np.float32)
    output_transform = from_bounds(MIN_LON, MIN_LAT, MAX_LON, MAX_LAT, width, height)
    
    # Place tiles
    for tile in all_tiles:
        col_start = int((tile['lon'] - MIN_LON) / pixel_size_x)
        row_start = int((MAX_LAT - tile['lat']) / pixel_size_y)
        
        h, w = tile['data'].shape
        row_end = min(row_start + h, height)
        col_end = min(col_start + w, width)
        
        if row_start < height and col_start < width:
            actual_h = row_end - row_start
            actual_w = col_end - col_start
            output[row_start:row_end, col_start:col_end] = tile['data'][:actual_h, :actual_w]
    
    # Save
    output_file = RAW_DIR / "coimbatore_dem_improved.tif"
    
    with rasterio.open(
        output_file, 'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype='float32',
        crs=CRS.from_epsg(4326),
        transform=output_transform,
        nodata=np.nan,
        compress='lzw'
    ) as dst:
        dst.write(output, 1)
    
    print("\nSaved DEM: {}".format(output_file))
    
    # Validate
    with rasterio.open(output_file) as src:
        data = src.read(1)
        valid = data[~np.isnan(data)]
        
        print("\n--- DEM Statistics ---")
        print("CRS: {}".format(src.crs))
        print("Size: {} x {}".format(src.width, src.height))
        print("Resolution: {:.6f} x {:.6f} degrees".format(abs(src.res[0]), abs(src.res[1])))
        print("Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
            src.bounds.left, src.bounds.bottom, src.bounds.right, src.bounds.top))
        print("Min: {:.1f} m".format(np.nanmin(valid)))
        print("Max: {:.1f} m".format(np.nanmax(valid)))
        print("Mean: {:.1f} m".format(np.nanmean(valid)))
        print("Median: {:.1f} m".format(np.nanmedian(valid)))
        print("Std: {:.1f} m".format(np.nanstd(valid)))
        print("Valid pixels: {:.1f}%".format(100 * len(valid) / data.size))
        
        # Percentiles
        for p in [1, 5, 25, 50, 75, 95, 99]:
            print("  P{:2d}: {:.1f} m".format(p, np.percentile(valid, p)))
    
    # Save metadata
    meta = {
        "file": str(output_file.name),
        "source": "AWS Terrain Tiles (Terrarium encoding)",
        "zoom_level": z,
        "resolution_m": round(pixel_size_x * 111000 * np.cos(np.radians(11)), 0),
        "crs": "EPSG:4326",
        "size": [width, height],
        "bounds": [MIN_LON, MIN_LAT, MAX_LON, MAX_LAT],
        "statistics": {
            "min": round(float(np.nanmin(valid)), 1),
            "max": round(float(np.nanmax(valid)), 1),
            "mean": round(float(np.nanmean(valid)), 1),
            "median": round(float(np.nanmedian(valid)), 1),
            "std": round(float(np.nanstd(valid)), 1)
        }
    }
    
    with open(REPORTS_DIR / "dem_improved_metadata.json", 'w') as f:
        json.dump(meta, f, indent=2)
    
    print("\nMetadata saved.")
else:
    print("No tiles downloaded!")
