import os
import urllib.request
import sys

sys.stdout.reconfigure(encoding='utf-8')

raw_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\temperature'

base_url = 'https://geodata.ucdavis.edu/climate/worldclim/2_1/base'

# Try 2.5 minute resolution first (~60x smaller than 30s)
variables = {
    'tavg': 'Monthly Mean Temperature',
    'tmin': 'Monthly Minimum Temperature',
    'tmax': 'Monthly Maximum Temperature',
}

# Try 2.5m first, then 5m, then 10m
resolutions = ['2.5m', '5m', '10m', '30s']

for res in resolutions:
    for var_code, var_name in variables.items():
        zip_name = f'wc2.1_{res}_{var_code}.zip'
        zip_path = os.path.join(raw_dir, zip_name)
        url = f'{base_url}/{zip_name}'
        
        if os.path.exists(zip_path):
            print(f'Already exists: {zip_name}')
            continue
        
        print(f'Testing {zip_name}...')
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            resp = urllib.request.urlopen(req, timeout=15)
            size = resp.headers.get('Content-Length', 'unknown')
            print(f'  Available: {size} bytes ({int(size)/(1024*1024):.1f} MB)')
        except Exception as e:
            print(f'  Not available: {e}')
