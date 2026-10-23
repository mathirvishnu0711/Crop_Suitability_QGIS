"""Download WorldCereal temporary crops for AEZ 11047 (Coimbatore)"""
import urllib.request
import zipfile
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
out_dir = os.path.join(proj, 'data', 'raw', 'crop_labels', 'worldcereal')

# Download the temporary crops classification (contains all AEZs)
# This is the smallest relevant file
url = 'https://zenodo.org/records/7875105/files/WorldCereal_2021_tc-annual_temporarycrops_classification.zip'
local_zip = os.path.join(out_dir, 'WorldCereal_2021_tc-annual_temporarycrops_classification.zip')

print(f'Downloading temporary crops classification...')
print(f'URL: {url}')
print(f'This may take a while (file is ~15 GB)...')

try:
    # Download with progress
    def progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            percent = min(100, downloaded * 100 / total_size)
            if block_num % 100 == 0:  # Print every ~10MB
                print(f'  Downloaded: {downloaded/1024/1024:.1f} MB ({percent:.1f}%)')
    
    urllib.request.urlretrieve(url, local_zip, reporthook=progress)
    print('Download complete!')
    
    # List contents of the ZIP
    print(f'\nContents of ZIP:')
    with zipfile.ZipFile(local_zip, 'r') as zf:
        for name in zf.namelist():
            if '11047' in name:
                info = zf.getinfo(name)
                print(f'  MATCH: {name} ({info.file_size/1024/1024:.1f} MB)')
            else:
                print(f'  {name}')
    
except Exception as e:
    print(f'Error: {e}')
