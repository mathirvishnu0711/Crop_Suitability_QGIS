"""Download Copernicus DEM from OpenTopography bulk S3 bucket"""
import boto3
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
dem_dir = os.path.join(proj, "data", "raw", "terrain", "copernicus_glo30")
os.makedirs(dem_dir, exist_ok=True)

# OpenTopography S3 credentials for bulk download
endpoint_url = "https://opentopography.s3.sdsc.edu"
access_key = "raster"
secret_key = "raster-1B7Kvi"
bucket_name = "raster"

print("=== Connecting to OpenTopography S3 bucket ===")
try:
    s3 = boto3.client(
        's3',
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name='us-east-1'
    )
    
    # List some COP30 files to find the right naming convention
    print("\nListing COP30 files...")
    response = s3.list_objects_v2(
        Bucket=bucket_name,
        Prefix="COP30/",
        MaxKeys=20
    )
    
    if 'Contents' in response:
        print(f"Found {response['KeyCount']} files:")
        for obj in response['Contents'][:10]:
            print(f"  {obj['Key']}")
    else:
        print("No files found with COP30/ prefix")
        
        # Try alternative prefix
        print("\nTrying alternative prefixes...")
        for prefix in ["COP30", "cop30", "copernicus", "DEM/COP30"]:
            try:
                response = s3.list_objects_v2(
                    Bucket=bucket_name,
                    Prefix=prefix,
                    MaxKeys=5
                )
                if 'Contents' in response and response['KeyCount'] > 0:
                    print(f"  Found files with prefix '{prefix}':")
                    for obj in response['Contents'][:3]:
                        print(f"    {obj['Key']}")
            except:
                pass
                
except Exception as e:
    print(f"Error: {e}")
    print("\nTrying alternative approach with curl...")

# Alternative: Try direct HTTP download with different URL patterns
print("\n=== Trying direct HTTP download ===")
import urllib.request

# OpenTopography bulk download patterns
tile_patterns = [
    f"{endpoint_url}/raster/COP30/Copernicus_DSM_GLO-30_N10E076.tif",
    f"{endpoint_url}/raster/COP30/N10E076/Copernicus_DSM_GLO-30_N10E076.tif",
    f"{endpoint_url}/raster/COP30/GLO-30/N10E076.tif",
]

for url in tile_patterns:
    print(f"\nTrying: {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read(1000)
            print(f"  Status: {resp.status}, Size: {resp.headers.get('Content-Length', 'unknown')}")
            if len(data) > 100:
                print(f"  First bytes: {data[:50]}")
    except Exception as e:
        print(f"  Error: {e}")
