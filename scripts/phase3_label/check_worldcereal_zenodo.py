"""Check WorldCereal Zenodo files for AEZ 11047 (Coimbatore)"""
import urllib.request
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

url = 'https://zenodo.org/api/records/7875105'
print('Fetching Zenodo record metadata...')
try:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
    
    files = data.get('files', [])
    print(f'Total files in record: {len(files)}')
    print()
    
    # Find files for AEZ 11047
    aez_files = [f for f in files if '11047' in f.get('key', '')]
    print(f'Files for AEZ 11047 (Coimbatore region): {len(aez_files)}')
    for f in aez_files:
        size_mb = f['size'] / 1024 / 1024
        print(f'  {f["key"]} ({size_mb:.1f} MB)')
    print()
    
    # Also show file naming patterns
    print('All file name patterns (first 20):')
    for f in files[:20]:
        print(f'  {f["key"]}')
    
except Exception as e:
    print(f'Error: {e}')
