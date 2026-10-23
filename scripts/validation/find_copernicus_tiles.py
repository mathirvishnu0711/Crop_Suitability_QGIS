"""Try to find the correct Copernicus DEM tile naming"""
import urllib.request
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")

# Try to list bucket with different prefixes
bucket = "copernicus-dem-30m"

# List some files to understand the naming pattern
prefixes = [
    "Copernicus_DSM_GLO-30_N10",
    "COP30/",
    "GLO-30/",
    "N10E076",
    "n10e076",
]

print("=== Searching for correct tile naming ===")
for prefix in prefixes:
    url = f"https://{bucket}.s3.amazonaws.com/?prefix={prefix}&max-keys=10"
    print(f"\nPrefix: {prefix}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode('utf-8')
            # Extract keys from XML response
            import re
            keys = re.findall(r'<Key>(.*?)</Key>', content)
            if keys:
                print(f"  Found {len(keys)} files:")
                for k in keys[:5]:
                    print(f"    {k}")
            else:
                print("  No files found")
    except Exception as e:
        print(f"  Error: {e}")

# Try the Sinergise STAC catalog
print("\n\n=== Checking STAC catalog ===")
stac_url = "https://earth-search.aws.element84.com/v1/collections/copernicus-dem-glo-30"
try:
    req = urllib.request.Request(stac_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = __import__('json').loads(resp.read())
        print(f"Collection: {data.get('id', 'unknown')}")
        print(f"Description: {data.get('description', 'N/A')[:100]}")
except Exception as e:
    print(f"Error: {e}")
