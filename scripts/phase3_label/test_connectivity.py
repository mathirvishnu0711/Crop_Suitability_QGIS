"""Test connectivity to various data sources"""
import urllib.request
import sys
sys.stdout.reconfigure(encoding='utf-8')

sources = [
    ("Harvard Dataverse", "https://dataverse.harvard.edu/"),
    ("Zenodo", "https://zenodo.org/"),
    ("Source.coop", "https://opendata.source.coop/"),
    ("Copernicus Dataspace", "https://dataspace.copernicus.eu/"),
]

for name, url in sources:
    print(f'Testing {name}...')
    try:
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req, timeout=10) as response:
            print(f'  OK (status {response.status})')
    except Exception as e:
        print(f'  FAILED: {e}')
    print()
