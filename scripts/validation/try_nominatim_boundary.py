"""Get Coimbatore boundary from Nominatim and try other approaches"""
import urllib.request
import json
import geopandas as gpd
from shapely.geometry import shape
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary"

# Source 1: Nominatim with polygon_geojson
print("=== Source 1: Nominatim polygon ===")
try:
    url = "https://nominatim.openstreetmap.org/search?q=Coimbatore+district+Tamil+Nadu&format=json&polygon_geojson=1&limit=5"
    req = urllib.request.Request(url, headers={"User-Agent": "CropSuitabilityProject/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        results = json.loads(resp.read())
    for i, r in enumerate(results):
        display = r.get("display_name", "N/A")
        geojson = r.get("geojson")
        if geojson:
            geom = shape(geojson)
            # Calculate area roughly
            gdf_temp = gpd.GeoDataFrame(geometry=[geom], crs="EPSG:4326")
            area = gdf_temp.to_crs(epsg=32643).geometry.area.sum() / 1e6
            print(f"  Result {i}: {display[:100]}")
            print(f"    Type: {geojson['type']}, Area: {area:,.1f} sq km")
            if 3000 < area < 6000:
                print(f"    *** LIKELY COMPLETE - saving ***")
                gdf = gpd.GeoDataFrame(
                    [{"NAME_1": "Tamil Nadu", "NAME_2": "Coimbatore", "SOURCE": "Nominatim", "area_sqkm": area}],
                    geometry=[geom], crs="EPSG:4326"
                )
                outpath = f"{proj}/coimbatore_district_nominatim.geojson"
                gdf.to_file(outpath, driver="GeoJSON")
                print(f"    Saved to: {outpath}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 2: Try GADM API
print("\n=== Source 2: GADM API ===")
try:
    url = "https://geodata.ucdavis.edu/gadm/api/r264? country=IND& adm=2& name=Coimbatore"
    print(f"  Trying: {url}")
except:
    pass

# Source 3: Direct GADM download for India only
print("\n=== Source 3: GADM direct gpkg ===")
try:
    # Try the correct URL
    url = "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_IND.gpkg.zip"
    print(f"  Trying: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(f"  Status: {resp.status}")
except Exception as e:
    print(f"  Failed: {e}")

# Source 4: Check if we can use QGIS to download
print("\n=== Source 4: Will use QGIS MCP if available ===")
