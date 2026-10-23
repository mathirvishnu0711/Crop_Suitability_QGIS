"""Download WorldCereal temporary crops classification from Zenodo"""
import urllib.request
import zipfile
import os
import io
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
out_dir = os.path.join(proj, 'data', 'raw', 'crop_labels', 'worldcereal')
os.makedirs(out_dir, exist_ok=True)

# Direct download URL for the temporary crops classification
url = 'https://zenodo.org/records/7875105/files/WorldCereal_2021_tc-annual_temporarycrops_classification.zip'
local_zip = os.path.join(out_dir, 'WorldCereal_2021_tc-annual_temporarycrops_classification.zip')

print(f'Downloading from: {url}')
print(f'Saving to: {local_zip}')
print()

try:
    print('Starting download...')
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=30) as response:
        total_size = int(response.headers.get('Content-Length', 0))
        print(f'Expected size: {total_size/1024/1024:.1f} MB')
        
        # Download in chunks
        downloaded = 0
        chunk_size = 1024 * 1024  # 1MB chunks
        
        with open(local_zip, 'wb') as f:
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if downloaded % (10 * 1024 * 1024) == 0:  # Print every 10MB
                    print(f'  Downloaded: {downloaded/1024/1024:.1f} MB')
        
        print(f'Download complete! Total: {downloaded/1024/1024:.1f} MB')
        
        # List contents and find AEZ 11047
        print()
        print('Checking ZIP contents for AEZ 11047...')
        with zipfile.ZipFile(local_zip, 'r') as zf:
            for name in zf.namelist():
                if '11047' in name:
                    info = zf.getinfo(name)
                    print(f'  FOUND: {name} ({info.file_size/1024/1024:.1f} MB)')
                    
                    # Extract this file
                    print(f'  Extracting...')
                    zf.extract(name, out_dir)
                    print(f'  Extracted to: {os.path.join(out_dir, name)}')
            
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
