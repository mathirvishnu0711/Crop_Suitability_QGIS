"""Download NASA POWER climate data with corrected date format"""
import requests
import json
import pandas as pd
from pathlib import Path
from datetime import datetime

climate_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\nasa_power")
climate_dir.mkdir(parents=True, exist_ok=True)

metadata_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\metadata")
metadata_dir.mkdir(parents=True, exist_ok=True)

lat, lon = 11.15, 76.95
variables = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "RH2M", "ALLSKY_SFC_SW_DWN"]

# NASA POWER requires YYYYMM format without quotes
# Let's try different date formats
date_formats = [
    ("20150101", "20241231"),  # YYYYMMDD
    ("201501", "202412"),      # YYYYMM
    ("2015", "2024"),          # YYYY
]

for start, end in date_formats:
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point?parameters={}&community=AG&longitude={}&latitude={}&start={}&end={}&format=JSON".format(
        ",".join(variables), lon, lat, start, end
    )
    
    print("Trying dates: {} to {}".format(start, end))
    print("URL: {}".format(url[:150]))
    
    try:
        response = requests.get(url, timeout=120)
        print("Status: {}".format(response.status_code))
        
        if response.status_code == 200:
            data = response.json()
            
            # Save JSON
            json_file = climate_dir / "nasa_power_monthly.json"
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            print("Saved JSON: {}".format(json_file))
            
            # Convert to CSV
            params = data.get("properties", {}).get("parameter", {})
            if params:
                first_var = list(params.keys())[0]
                dates = sorted([d for d in params[first_var].keys() if d != "ANN"])
                
                csv_data = {"date": dates}
                for var in variables:
                    if var in params:
                        csv_data[var] = [params[var].get(d, None) for d in dates]
                
                df = pd.DataFrame(csv_data)
                csv_file = climate_dir / "nasa_power_monthly.csv"
                df.to_csv(csv_file, index=False)
                print("Saved CSV: {} ({} records)".format(csv_file.name, len(df)))
                print("Date range: {} to {}".format(df['date'].min(), df['date'].max()))
                
                # Save metadata
                meta = {
                    "dataset": "NASA POWER Monthly Climate",
                    "provider": "NASA POWER",
                    "url": "https://power.larc.nasa.gov/",
                    "location": {"lat": lat, "lon": lon},
                    "variables": variables,
                    "resolution": "0.5 x 0.625 degrees",
                    "temporal_range": "{} to {}".format(df['date'].min(), df['date'].max()),
                    "records": len(df),
                    "download_date": datetime.now().isoformat(),
                    "status": "DOWNLOADED"
                }
                with open(metadata_dir / "climate_metadata.json", 'w') as f:
                    json.dump(meta, f, indent=2)
                print("Metadata saved.")
            
            break
        else:
            print("Error: {}".format(response.text[:300]))
    except Exception as e:
        print("Error: {}".format(e))
    
    print()

print("\n=== NASA POWER DOWNLOAD COMPLETE ===")
