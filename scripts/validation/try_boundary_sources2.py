"""Try more boundary sources for Coimbatore district"""
import urllib.request
import json
import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary"

# Source 1: GADM GPKG for India only (smaller download)
print("=== Source 1: GADM GPKG India ===")
try:
    url = "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_IND_gpkg.zip"
    print(f"  Downloading: {url}")
    import zipfile, io
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    print(f"  Downloaded {len(data):,} bytes")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        # Find the gpkg file
        gpkg_files = [n for n in zf.namelist() if n.endswith('.gpkg')]
        print(f"  GPKG files: {gpkg_files}")
        # Extract
        for name in gpkg_files:
            zf.extract(name, proj)
            print(f"  Extracted: {name}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 2: Try level2 extraction from the new GPKG
print("\n=== Source 2: Check new GPKG ===")
import os
for root, dirs, files in os.walk(proj):
    for f in files:
        if f.endswith('.gpkg') and 'gadm41_IND' in f:
            gpkg_path = os.path.join(root, f)
            print(f"  Found: {gpkg_path}")
            try:
                import fiona
                layers = fiona.listlayers(gpkg_path)
                print(f"  Layers: {layers}")
                for layer in layers:
                    gdf = gpd.read_file(gpkg_path, layer=layer)
                    if 'Coimbatore' in str(gdf.get('NAME_2', '')):
                        cb = gdf[gdf['NAME_2'] == 'Coimbatore']
                        print(f"  {layer}: Coimbatore features = {len(cb)}")
            except Exception as e:
                print(f"  Error: {e}")

# Source 3: Try data.gov.in API for district boundaries
print("\n=== Source 3: data.gov.in API ===")
try:
    # This is the Survey of India district level dataset on data.gov.in
    url = "https://data.gov.in/backend/dmspublic/v1/resources?filters%5Bgroup%5D=71b9a1c0-a2c1-406d-9795-a584030b073b&offset=0&limit=10"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        results = json.loads(resp.read())
    if results.get("records"):
        for rec in results["records"][:5]:
            print(f"  Resource: {rec.get('title', 'N/A')[:80]}")
            if rec.get("file"):
                print(f"    URL: {rec['file'][:120]}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 4: Try a direct geospatial API for Indian districts
print("\n=== Source 4: Download from PyQGIS known sources ===")
try:
    # Try FAO GAUL (Global Administrative Unit Layers)
    url = "https://data.apps.fao.org/map/gsrv/gsrv1/admin2?f=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
    # Search for Coimbatore
    features = data.get("features", [])
    cb = [f for f in features if "Coimbatore" in str(f.get("properties", {}))]
    print(f"  GAUL results: {len(cb)}")
except Exception as e:
    print(f"  Failed: {e}")
