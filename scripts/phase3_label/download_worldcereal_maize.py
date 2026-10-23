"""Download WorldCereal maize classification from Zenodo (smaller file)"""
import urllib.request
import zipfile
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'
out_dir = os.path.join(proj, 'data', 'raw', 'crop_labels', 'worldcereal')

# Try the maize-second (tropical) classification
url = 'https://zenodo.org/records/7875105/files/WorldCereal_2021_tc-maize-second_maize_classification.zip'
local_zip = os.path.join(out_dir, 'WorldCereal_2021_tc-maize-second_maize_classification.zip')

print(f'Downloading from: {url}')
print()

try:
    print('Starting download...')
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=60) as response:
        total_size = int(response.headers.get('Content-Length', 0))
        print(f'Expected size: {total_size/1024/1024:.1f} MB')
        
        downloaded = 0
        chunk_size = 1024 * 1024
        
        with open(local_zip, 'wb') as f:
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if downloaded % (5 * 1024 * 1024) == 0:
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
