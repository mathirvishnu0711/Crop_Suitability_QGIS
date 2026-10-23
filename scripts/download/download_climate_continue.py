"""Continue downloading CHIRPS annual data and NASA POWER"""
import requests
import json
import time
from pathlib import Path
from datetime import datetime
import pandas as pd

climate_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate")
metadata_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\metadata")

# Continue CHIRPS download
print("=" * 60)
print("CONTINUING CHIRPS DOWNLOAD")
print("=" * 60)

chirps_dir = climate_dir / "chirps_annual"
chirps_dir.mkdir(parents=True, exist_ok=True)

downloaded_chirps = []
for year in range(2015, 2025):
    filename = "chirps-v2.0.{}.tif".format(year)
    output = chirps_dir / filename
    
    if output.exists() and output.stat().st_size > 1000:
        print("Already exists: {} ({:.1f} MB)".format(filename, output.stat().st_size / 1e6))
        downloaded_chirps.append(str(output))
        continue
    
    url = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_annual/tifs/{}".format(filename)
    
    try:
        print("Downloading: {}".format(filename))
        response = requests.get(url, timeout=120, stream=True)
        
        if response.status_code == 200:
            with open(output, 'wb') as f:
                f.write(response.content)
            print("  Downloaded: {:.1f} MB".format(len(response.content) / 1e6))
            downloaded_chirps.append(str(output))
        else:
            print("  Failed: HTTP {}".format(response.status_code))
    except Exception as e:
        print("  Error: {}".format(e))
    
    time.sleep(0.5)

print("\nCHIRPS files: {}".format(len(downloaded_chirps)))

# NASA POWER data
print("\n" + "=" * 60)
print("DOWNLOADING NASA POWER DATA")
print("=" * 60)

nasa_dir = climate_dir / "nasa_power"
nasa_dir.mkdir(parents=True, exist_ok=True)

lat, lon = 11.15, 76.95
variables = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR"]

# Monthly data 2015-2024
url = "https://power.larc.nasa.gov/api/temporal/monthly/point?parameters={}&community=AG&longitude={}&latitude={}&start=201501&end=202412&format=JSON".format(",".join(variables), lon, lat)

print("Requesting NASA POWER monthly data...")
try:
    response = requests.get(url, timeout=120)
    print("Status: {}".format(response.status_code))
    
    if response.status_code == 200:
        data = response.json()
        json_file = nasa_dir / "nasa_power_monthly.json"
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2)
        print("Saved JSON: {}".format(json_file))
        
        # Convert to CSV
        params = data.get("properties", {}).get("parameter", {})
        if params:
            first_var = list(params.keys())[0]
            dates = [d for d in params[first_var].keys() if d != "ANN"]
            
            csv_data = {"date": dates}
            for var in variables:
                if var in params:
                    csv_data[var] = [params[var].get(d, None) for d in dates]
            
            df = pd.DataFrame(csv_data)
            csv_file = nasa_dir / "nasa_power_monthly.csv"
            df.to_csv(csv_file, index=False)
            print("Saved CSV: {} ({} records)".format(csv_file, len(df)))
    else:
        print("Error: {}".format(response.text[:300]))
except Exception as e:
    print("Error: {}".format(e))

# Save summary metadata
summary = {
    "dataset": "Climate Data - Coimbatore",
    "download_date": datetime.now().isoformat(),
    "chirps": {
        "files": len(downloaded_chirps),
        "years": "2015-2024",
        "resolution": "0.05 degrees (~5.5km)"
    },
    "nasa_power": {
        "variables": variables,
        "years": "2015-2024",
        "resolution": "0.5 x 0.625 degrees (~50km)"
    },
    "status": "DOWNLOADED"
}

with open(metadata_dir / "climate_summary.json", 'w') as f:
    json.dump(summary, f, indent=2)

print("\n=== CLIMATE DOWNLOAD COMPLETE ===")
