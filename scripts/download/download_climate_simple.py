"""Download Climate Data for Coimbatore - Simplified approach"""
import requests
import json
import time
from pathlib import Path
from datetime import datetime
import pandas as pd

climate_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate")
climate_dir.mkdir(parents=True, exist_ok=True)

metadata_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\metadata")
metadata_dir.mkdir(parents=True, exist_ok=True)

# ============================================================
# 1. NASA POWER Monthly Climate Data
# ============================================================
print("=" * 60)
print("DOWNLOADING NASA POWER CLIMATE DATA")
print("=" * 60)

lat = 11.15
lon = 76.95

variables = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "RH2M", "WS2M", "ALLSKY_SFC_SW_DWN"]

nasa_dir = climate_dir / "nasa_power"
nasa_dir.mkdir(parents=True, exist_ok=True)

# Monthly data 2015-2024
url = (
    "https://power.larc.nasa.gov/api/temporal/monthly/point?"
    "parameters={}&community=AG&longitude={}&latitude={}"
    "&start=201501&end=202412&format=JSON"
).format(",".join(variables), lon, lat)

print("Requesting NASA POWER monthly data...")
print("Variables:", variables)
print("Location: ({}, {})".format(lat, lon))
print("Period: 2015-2024")

try:
    response = requests.get(url, timeout=60)
    print("Status: {}".format(response.status_code))
    
    if response.status_code == 200:
        data = response.json()
        
        # Save JSON
        json_file = nasa_dir / "nasa_power_monthly_2015_2024.json"
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2)
        print("Saved JSON: {}".format(json_file))
        
        # Convert to CSV
        if "properties" in data and "parameter" in data["properties"]:
            params = data["properties"]["parameter"]
            
            # Get dates from first variable
            first_var = list(params.keys())[0]
            dates = [d for d in params[first_var].keys() if d != "ANN"]
            
            csv_data = {"date": dates}
            for var_name in variables:
                if var_name in params:
                    values = [params[var_name].get(d, None) for d in dates]
                    csv_data[var_name] = values
            
            df = pd.DataFrame(csv_data)
            csv_file = nasa_dir / "nasa_power_monthly_2015_2024.csv"
            df.to_csv(csv_file, index=False)
            print("Saved CSV: {}".format(csv_file))
            print("Records: {}".format(len(df)))
            print("Variables: {}".format(list(df.columns[1:])))
        else:
            print("Unexpected response structure")
    else:
        print("Error: {}".format(response.text[:500]))
except Exception as e:
    print("Error: {}".format(e))

# ============================================================
# 2. CHIRPS Annual Rainfall Data
# ============================================================
print("\n" + "=" * 60)
print("DOWNLOADING CHIRPS ANNUAL RAINFALL")
print("=" * 60)

chirps_dir = climate_dir / "chirps_annual"
chirps_dir.mkdir(parents=True, exist_ok=True)

# CHIRPS annual data from UCSB CHC
downloaded_chirps = []
for year in range(2015, 2025):
    filename = "chirps-v2.0.{}.tif".format(year)
    url = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_annual/tifs/{}".format(filename)
    output = chirps_dir / filename
    
    if output.exists() and output.stat().st_size > 1000:
        print("Already exists: {}".format(filename))
        downloaded_chirps.append(str(output))
        continue
    
    try:
        print("Downloading: {}".format(filename))
        response = requests.get(url, timeout=60, stream=True)
        
        if response.status_code == 200:
            with open(output, 'wb') as f:
                f.write(response.content)
            size_mb = len(response.content) / 1e6
            print("  Downloaded: {:.1f} MB".format(size_mb))
            downloaded_chirps.append(str(output))
        else:
            print("  Failed: HTTP {}".format(response.status_code))
    except Exception as e:
        print("  Error: {}".format(e))
    
    time.sleep(0.5)

print("\nCHIRPS files downloaded: {}".format(len(downloaded_chirps)))

# ============================================================
# Save metadata
# ============================================================
print("\n" + "=" * 60)
print("SAVING METADATA")
print("=" * 60)

climate_metadata = {
    "dataset_name": "Climate Data - Coimbatore District",
    "category": "climate",
    "sources": {
        "nasa_power": {
            "name": "NASA POWER (Prediction Of Worldwide Energy Resources)",
            "url": "https://power.larc.nasa.gov/",
            "resolution": "0.5 x 0.625 degrees (~50km)",
            "variables": variables,
            "temporal": "2015-2024 monthly",
            "location": {"lat": lat, "lon": lon}
        },
        "chirps": {
            "name": "CHIRPS v2.0 (Climate Hazards Group InfraRed Precipitation with Station data)",
            "url": "https://data.chc.ucsb.edu/products/CHIRPS-2.0/",
            "resolution": "0.05 degrees (~5.5km)",
            "variable": "Precipitation (mm)",
            "temporal": "2015-2024 annual"
        }
    },
    "files_downloaded": {
        "nasa_power_json": str(json_file.relative_to(metadata_dir.parent.parent)) if json_file.exists() else None,
        "nasa_power_csv": str(csv_file.relative_to(metadata_dir.parent.parent)) if csv_file.exists() else None,
        "chirps_files": len(downloaded_chirps)
    },
    "access_date": datetime.now().isoformat(),
    "status": "DOWNLOADED"
}

with open(metadata_dir / "climate_metadata.json", 'w') as f:
    json.dump(climate_metadata, f, indent=2)
print("Metadata saved to: {}".format(metadata_dir / "climate_metadata.json"))

print("\n" + "=" * 60)
print("CLIMATE DATA DOWNLOAD COMPLETE")
print("=" * 60)
