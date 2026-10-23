import os
import urllib.request
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

raw_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\temperature'

# Try multiple URL patterns
url_patterns = [
    'https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_30s_{var}_{month:02d}.tif',
    'https://biogeo.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_30s_{var}_{month:02d}.tif',
    'https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_30s_tavg_{month:02d}.tif',
]

variables = ['tavg', 'tmin', 'tmax']
months = list(range(1, 13))

# Test with just tavg January first
test_var = 'tavg'
test_month = 1

for pattern in url_patterns:
    url = pattern.format(var=test_var, month=test_month)
    dest = os.path.join(raw_dir, f'wc2.1_30s_{test_var}_{test_month:02d}.tif')
    if os.path.exists(dest):
        print(f'Already exists: {os.path.basename(dest)}')
        break
    print(f'Testing: {url}')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=30)
        data = resp.read(1024)  # Read just 1KB to test
        print(f'  OK - content type: {resp.headers.get("Content-Type")}')
        print(f'  First bytes: {data[:50]}')
        break
    except Exception as e:
        print(f'  FAILED: {e}')
