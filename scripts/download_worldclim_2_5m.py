import os
import urllib.request
import sys
import zipfile
import time

sys.stdout.reconfigure(encoding='utf-8')

raw_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\temperature'

# Clean up corrupted 30s file
bad_zip = os.path.join(raw_dir, 'wc2.1_30s_tavg.zip')
if os.path.exists(bad_zip):
    os.remove(bad_zip)
    print('Removed corrupted wc2.1_30s_tavg.zip')

# WorldClim 2.1 - 2.5 minute (~5km) - best practical resolution
base_url = 'https://geodata.ucdavis.edu/climate/worldclim/2_1/base'

variables = {
    'tavg': ('wc2.1_2.5m_tavg.zip', 'Monthly Mean Temperature'),
    'tmin': ('wc2.1_2.5m_tmin.zip', 'Monthly Minimum Temperature'),
    'tmax': ('wc2.1_2.5m_tmax.zip', 'Monthly Maximum Temperature'),
}

for var_code, (zip_name, var_name) in variables.items():
    zip_path = os.path.join(raw_dir, zip_name)
    url = f'{base_url}/{zip_name}'
    
    if os.path.exists(zip_path):
        print(f'Already exists: {zip_name}')
        continue
    
    print(f'Downloading {zip_name} ({var_name})...')
    print(f'  URL: {url}')
    start = time.time()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=600)
        data = resp.read()
        elapsed = time.time() - start
        with open(zip_path, 'wb') as f:
            f.write(data)
        size_mb = os.path.getsize(zip_path) / (1024*1024)
        print(f'  Downloaded: {size_mb:.1f} MB in {elapsed:.1f}s')
    except Exception as e:
        elapsed = time.time() - start
        print(f'  FAILED after {elapsed:.1f}s: {e}')
        continue
    
    # Extract
    print(f'  Extracting...')
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            z.extractall(raw_dir)
        print(f'  Extracted.')
    except Exception as e:
        print(f'  Extract FAILED: {e}')

print('\nDone downloading.')
