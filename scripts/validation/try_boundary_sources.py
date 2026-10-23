"""Try to download complete Coimbatore district boundary from multiple sources"""
import urllib.request
import json
import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary"

# Source 1: Try Natural Earth admin-1 states/districts
print("=== Source 1: Natural Earth ===")
try:
    url = "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_2_states_provinces.zip"
    print(f"  Downloading: {url}")
    gdf = gpd.read_file(url)
    cb = gdf[(gdf["admin"] == "India") & (gdf["name"] == "Coimbatore")]
    print(f"  Found: {len(cb)} features")
    if len(cb) > 0:
        cb_utm = cb.to_crs(epsg=32643)
        area = cb_utm.geometry.area.sum() / 1e6
        print(f"  Area: {area:,.1f} sq km")
        print(f"  Columns: {list(cb.columns)}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 2: Try Survey of India via DataGOV
print("\n=== Source 2: DataGOV India ===")
try:
    # Try a known working SoI district boundary dataset
    url = "https://download.geosalescloud.s3.ap-south-1.amazonaws.com/Survey+of+India+Administrative+Boundaries/India_District.zip"
    print(f"  Downloading: {url}")
    gdf = gpd.read_file(url)
    cb = gdf[gdf["NAME_2"] == "Coimbatore"]
    if len(cb) == 0:
        cb = gdf[gdf["DISTRICT"] == "Coimbatore"]
    print(f"  Found: {len(cb)} features")
    if len(cb) > 0:
        cb_utm = cb.to_crs(epsg=32643)
        area = cb_utm.geometry.area.sum() / 1e6
        print(f"  Area: {area:,.1f} sq km")
except Exception as e:
    print(f"  Failed: {e}")

# Source 3: Try GADM level 2 from direct download
print("\n=== Source 3: GADM alternative (gadm.org download) ===")
try:
    url = "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_IND_json.zip"
    print(f"  Downloading (this is large): {url}")
    import zipfile, io, os, tempfile
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    print(f"  Downloaded {len(data)} bytes")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        # Find district level file
        names = [n for n in zf.namelist() if "2" in n and n.endswith(".json")]
        print(f"  District files: {names}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 4: Try OSM via Nominatim (not Overpass)
print("\n=== Source 4: Nominatim search ===")
try:
    url = "https://nominatim.openstreetmap.org/search?q=Coimbatore+district+Tamil+Nadu&format=json&polygon_geojson=1&limit=5"
    req = urllib.request.Request(url, headers={"User-Agent": "CropSuitabilityProject/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        results = json.loads(resp.read())
    for r in results:
        print(f"  Result: {r.get('display_name', 'N/A')[:80]}")
        if r.get("geojson"):
            print(f"    GeoJSON type: {r['geojson']['type']}")
except Exception as e:
    print(f"  Failed: {e}")
