"""Try multiple DEM download sources for Coimbatore"""
import requests
from pathlib import Path

terrain_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\terrain")
terrain_dir.mkdir(parents=True, exist_ok=True)

min_lon, min_lat = 76.6474, 10.2087
max_lon, max_lat = 77.1690, 11.3968

print("Coimbatore bbox: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(min_lon, min_lat, max_lon, max_lat))

# Source 1: OpenTopography SRTM
print("\n--- Source 1: OpenTopography SRTM ---")
url = "https://portal.opentopography.org/API/globaldem"
params = {
    "demtype": "SRTMGL1",
    "south": min_lat,
    "north": max_lat,
    "west": min_lon,
    "east": max_lon,
    "outputFormat": "GTiff"
}
try:
    r = requests.get(url, params=params, timeout=60)
    ct = r.headers.get("content-type", "unknown")
    print("Status: {}, Content-Type: {}".format(r.status_code, ct))
    if r.status_code == 200 and len(r.content) > 10000:
        output = terrain_dir / "coimbatore_srtm_dem.tif"
        with open(output, "wb") as f:
            f.write(r.content)
        print("Downloaded: {} ({:.1f} MB)".format(output.name, len(r.content)/1e6))
    else:
        print("Response preview: {}".format(r.text[:300]))
except Exception as e:
    print("Error: {}".format(e))

# Source 2: Try SRTM from USGS (alternative URL pattern)
print("\n--- Source 2: USGS EarthExplorer SRTM ---")
srtm_url = "https://e4ftl01.cr.usgs.gov/MEASURES/SRTMGL1.003/2000.02.11/N11E076.hgt.zip"
try:
    r = requests.get(srtm_url, timeout=30)
    print("Status: {}".format(r.status_code))
    if r.status_code == 200:
        output = terrain_dir / "N11E076.hgt.zip"
        with open(output, "wb") as f:
            f.write(r.content)
        print("Downloaded tile")
except Exception as e:
    print("Error: {}".format(e))

# Source 3: Try ALOS DEM
print("\n--- Source 3: ALOS World 3D ---")
alos_url = "https://search.asf.alaska.edu/queue"
print("ALOS requires login. Skipping.")

print("\nDone checking DEM sources.")
