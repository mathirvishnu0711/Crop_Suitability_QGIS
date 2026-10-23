import os
import urllib.request
import sys
import zipfile
import glob as globmod

sys.stdout.reconfigure(encoding='utf-8')

raw_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\temperature'

# WorldClim 2.1 - 30 arc-seconds (~1km) - corrected URLs
base_url = 'https://geodata.ucdavis.edu/climate/worldclim/2_1/base'

variables = {
    'tavg': 'Monthly Mean Temperature',
    'tmin': 'Monthly Minimum Temperature',
    'tmax': 'Monthly Maximum Temperature',
}

downloaded = []
skipped = []
failed = []

for var_code, var_name in variables.items():
    zip_name = f'wc2.1_30s_{var_code}.zip'
    zip_path = os.path.join(raw_dir, zip_name)
    url = f'{base_url}/{zip_name}'
    
    if os.path.exists(zip_path):
        skipped.append(zip_name)
        print(f'Skipping {zip_name} (already exists)')
        continue
    
    print(f'Downloading {zip_name} ({var_name})...')
    try:
        urllib.request.urlretrieve(url, zip_path)
        size_mb = os.path.getsize(zip_path) / (1024*1024)
        downloaded.append((zip_name, size_mb))
        print(f'  OK ({size_mb:.1f} MB)')
        
        # Extract
        print(f'  Extracting...')
        with zipfile.ZipFile(zip_path, 'r') as z:
            z.extractall(raw_dir)
        print(f'  Extracted.')
    except Exception as e:
        failed.append((zip_name, str(e)))
        print(f'  FAILED: {e}')

print()
print(f'Downloaded: {len(downloaded)}')
print(f'Skipped: {len(skipped)}')
print(f'Failed: {len(failed)}')
if failed:
    for fn, err in failed:
        print(f'  {fn}: {err}')

# List extracted files
tifs = globmod.glob(os.path.join(raw_dir, 'wc2.1_30s_*.tif'))
print(f'\nExtracted TIF files: {len(tifs)}')
for f in sorted(tifs):
    print(f'  {os.path.basename(f)}')
