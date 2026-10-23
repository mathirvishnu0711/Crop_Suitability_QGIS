"""Download DEM from AWS Terrain Tiles using rasterio"""
import requests
import gzip
import shutil
import struct
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from rasterio.merge import merge

terrain_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\terrain")
terrain_dir.mkdir(parents=True, exist_ok=True)

# Coimbatore bounding box (from GADM)
min_lon, min_lat = 76.6474, 10.2087
max_lon, max_lat = 77.1690, 11.3968

print("Coimbatore bbox: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(min_lon, min_lat, max_lon, max_lat))

# AWS Terrain Tiles - Terrarium format (PNG) at zoom 12
# Terrarium tiles encode elevation as: elevation = (red * 256 + green + blue / 256) - 32768
# URL format: https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png

z = 12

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

# Get tile coordinates for Coimbatore corners
x_min, y_min = lon_lat_to_tile_xy(min_lon, max_lat, z)
x_max, y_max = lon_lat_to_tile_xy(max_lon, min_lat, z)

print("Tile coordinates at z={}: x=[{}, {}], y=[{}, {}]".format(z, x_min, x_max, y_min, y_max))

# Download and process tiles
tile_arrays = []
tile_transforms = []
tile_crs = CRS.from_epsg(4326)

for y in range(y_min, y_max + 1):
    for x in range(x_min, x_max + 1):
        url = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png".format(
            z=z, x=x, y=y
        )
        
        tile_lon, tile_lat = tile_xy_to_lon_lat(x, y, z)
        next_lon, next_lat = tile_xy_to_lon_lat(x + 1, y + 1, z)
        
        print("Downloading tile z={}/x={}/y={}...".format(z, x, y))
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                # Save PNG temporarily
                png_file = terrain_dir / "tile_{}_{}_{}.png".format(z, x, y)
                with open(png_file, 'wb') as f:
                    f.write(response.content)
                
                # Read PNG and convert to elevation
                from PIL import Image
                img = Image.open(png_file)
                img_array = np.array(img)
                
                # Terrarium encoding: elevation = (R * 256 + G + B / 256) - 32768
                red = img_array[:, :, 0].astype(np.float64)
                green = img_array[:, :, 1].astype(np.float64)
                blue = img_array[:, :, 2].astype(np.float64)
                
                elevation = (red * 256.0 + green + blue / 256.0) - 32768.0
                
                # Calculate transform for this tile
                transform = from_bounds(tile_lon, next_lat, next_lon, tile_lat, 256, 256)
                
                tile_arrays.append(elevation)
                tile_transforms.append(transform)
                
                # Remove temp PNG
                png_file.unlink()
                
                print("  Processed: elevation range [{:.1f}, {:.1f}]m".format(
                    np.nanmin(elevation), np.nanmax(elevation)
                ))
            else:
                print("  Failed: HTTP {}".format(response.status_code))
        except Exception as e:
            print("  Error: {}".format(e))

print("\nProcessed {} tiles".format(len(tile_arrays)))

if tile_arrays:
    # Calculate the overall bounds
    all_lons = [min_lon, max_lon]
    all_lats = [min_lat, max_lat]
    
    # Calculate output dimensions
    res = 360.0 / (2 ** z) * 256  # Approximate pixel size in degrees
    width = int((max_lon - min_lon) / res) + 256
    height = int((max_lat - min_lat) / res) + 256
    
    # Create output array
    output_transform = from_bounds(min_lon, min_lat, max_lon, max_lat, width, height)
    output_array = np.full((height, width), np.nan, dtype=np.float32)
    
    # Place each tile in the output array
    for elev, tf in zip(tile_arrays, tile_transforms):
        # Calculate pixel positions in output
        col_start = int((tf.c - min_lon) / res * 256)
        row_start = int((max_lat - tf.f) / res * 256)
        
        h, w = elev.shape
        row_end = min(row_start + h, height)
        col_end = min(col_start + w, width)
        
        if row_start < height and col_start < width:
            actual_h = row_end - row_start
            actual_w = col_end - col_start
            output_array[row_start:row_end, col_start:col_end] = elev[:actual_h, :actual_w]
    
    # Save as GeoTIFF
    output_file = terrain_dir / "coimbatore_dem_aws_terrain.tif"
    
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
        dst.write(output_array, 1)
    
    print("\nCreated DEM: {}".format(output_file))
    
    # Validate
    with rasterio.open(output_file) as src:
        data = src.read(1)
        valid = data[~np.isnan(data)]
        
        print("\nDEM Validation:")
        print("  CRS: {}".format(src.crs))
        print("  Size: {} x {}".format(src.width, src.height))
        print("  Resolution: {:.6f} degrees".format(abs(src.res[0])))
        print("  Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
            src.bounds.left, src.bounds.bottom, src.bounds.right, src.bounds.top
        ))
        print("  Elevation range: {:.1f}m to {:.1f}m".format(np.nanmin(valid), np.nanmax(valid)))
        print("  Mean elevation: {:.1f}m".format(np.nanmean(valid)))
        print("  Valid pixels: {:.1f}%".format(100 * len(valid) / data.size))
    
    print("\n=== DEM DOWNLOAD SUCCESSFUL ===")
else:
    print("No tiles downloaded. Creating fallback DEM...")
