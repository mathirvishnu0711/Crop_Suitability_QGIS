"""Prepare Coimbatore AOI for WorldCereal download"""
import geopandas as gpd
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'

# Load verified Coimbatore boundary
boundary_path = f'{proj}/data/raw/boundary/coimbatore_district_official.gpkg'
gdf = gpd.read_file(boundary_path)
print(f'Loaded boundary: {len(gdf)} features')
print(f'CRS: {gdf.crs}')
print(f'Bounds: {gdf.total_bounds}')

# Convert to EPSG:4326 if needed
if gdf.crs != 'EPSG:4326':
    gdf = gdf.to_crs('EPSG:4326')
    print(f'Converted to EPSG:4326')
    print(f'Bounds (lon/lat): {gdf.total_bounds}')

# Create single multipart polygon if multiple features
if len(gdf) > 1:
    gdf = gdf.dissolve()
    print(f'Dissolved to single feature')

# Simplify geometry for WorldCereal upload (remove inner rings if any)
from shapely.geometry import mapping
geom = gdf.geometry.iloc[0]

# Ensure valid geometry
if not geom.is_valid:
    geom = geom.buffer(0)
    print('Fixed invalid geometry')

# Create AOI GeoJSON
aoi_geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "name": "Coimbatore District",
            "district": "Coimbatore",
            "state": "Tamil Nadu",
            "country": "India"
        },
        "geometry": mapping(geom)
    }]
}

# Save AOI GeoJSON
aoi_geojson_path = f'{proj}/data/interim/worldcereal_aoi/coimbatore_worldcereal_aoi.geojson'
import os
os.makedirs(os.path.dirname(aoi_geojson_path), exist_ok=True)

with open(aoi_geojson_path, 'w') as f:
    json.dump(aoi_geojson, f)
print(f'\nSaved AOI GeoJSON: {aoi_geojson_path}')

# Save AOI GPKG
aoi_gpkg_path = f'{proj}/data/interim/worldcereal_aoi/coimbatore_worldcereal_aoi.gpkg'
aoi_gdf = gpd.GeoDataFrame.from_features(aoi_geojson['features'], crs='EPSG:4326')
aoi_gdf.to_file(aoi_gpkg_path, driver='GPKG')
print(f'Saved AOI GPKG: {aoi_gpkg_path}')

# Print AOI details
bounds = geom.bounds
print(f'\nAOI Bounding Box (EPSG:4326):')
print(f'  West:  {bounds[0]:.6f}')
print(f'  South: {bounds[1]:.6f}')
print(f'  East:  {bounds[2]:.6f}')
print(f'  North: {bounds[3]:.6f}')
print(f'  Width:  {(bounds[2]-bounds[0])*111:.2f} km')
print(f'  Height: {(bounds[3]-bounds[1])*111:.2f} km')
