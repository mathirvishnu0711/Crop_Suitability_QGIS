"""Download WorldCereal data for Coimbatore using openEO API"""
import urllib.request
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Coimbatore bounding box (EPSG:4326)
# From our grid: xmin=680750, ymin=1130250, xmax=751000, ymax=1261750 (EPSG:32643)
# Approximate lat/lon: 10.2°N-11.4°N, 76.3°E-77.0°E
bbox = {
    "west": 76.3,
    "south": 10.2,
    "east": 77.0,
    "north": 11.4
}

print(f'Coimbatore bounding box: {bbox}')
print()

# Try to access openEO API
openeo_url = "https://openeofed.dataspace.copernicus.eu"
print(f'Connecting to openEO at {openeo_url}...')

try:
    # List available collections
    req = urllib.request.Request(f"{openeo_url}/collections")
    with urllib.request.urlopen(req, timeout=15) as response:
        data = json.loads(response.read().decode())
        collections = [c['id'] for c in data.get('collections', [])]
        worldcereal_cols = [c for c in collections if 'WORLDCEREAL' in c.upper()]
        print(f'WorldCereal collections found: {worldcereal_cols}')
except Exception as e:
    print(f'Error connecting to openEO: {e}')
    print()
    print('Falling back to Zenodo direct download...')

# Try Zenodo download for temporary crops
print()
print('Attempting Zenodo download for WorldCereal temporary crops...')
zenodo_url = "https://zenodo.org/records/7875105"
try:
    req = urllib.request.Request(f"{zenodo_url}")
    with urllib.request.urlopen(req, timeout=15) as response:
        data = json.loads(response.read().decode())
        files = data.get('files', [])
        print(f'Total files in record: {len(files)}')
        
        # Find the smallest relevant file
        relevant_files = []
        for f in files:
            name = f.get('key', '')
            size = f.get('size', 0)
            if 'tc-annual' in name and 'classification' in name:
                relevant_files.append((name, size))
                print(f'  Found: {name} ({size/1024/1024:.1f} MB)')
        
        if relevant_files:
            # Sort by size
            relevant_files.sort(key=lambda x: x[1])
            smallest = relevant_files[0]
            print(f'\nSmallest file: {smallest[0]} ({smallest[1]/1024/1024:.1f} MB)')
            print('This file contains all AEZs as separate GeoTIFFs inside a ZIP.')
            print('We need AEZ 11047 for Coimbatore.')
            
except Exception as e:
    print(f'Error: {e}')
