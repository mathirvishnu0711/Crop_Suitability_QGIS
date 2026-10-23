"""Try to download crop statistics from data.gov.in"""
import urllib.request
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

# data.gov.in resource API for crop production statistics
# The dataset ID is f4435c3b-96be-4002-9839-aa3897dc732b
print("=== Trying data.gov.in resource download ===")

# Try the direct resource download
urls_to_try = [
    # Try the OGD API v3
    "https://data.gov.in/backend/dms/v1/ogdpv2in/getdata?filters%5Bgroup%5D=f4435c3b-96be-4002-9839-aa3897dc732b&offset=0&limit=5",
    # Try the resource API
    "https://data.gov.in/backend/dms/v1/resources/f4435c3b-96be-4002-9839-aa3897dc732b",
    # Try search
    "https://data.gov.in/backend/dms/v1/ogdpv2in/getdata?offset=0&limit=3&filters%5Btitle%5D=season+wise+crop+production",
]

for url in urls_to_try:
    print(f"\nTrying: {url[:120]}...")
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
            if isinstance(data, dict):
                print(f"  Keys: {list(data.keys())[:10]}")
                if "records" in data:
                    print(f"  Records count: {len(data.get('records', []))}")
                    if data["records"]:
                        print(f"  First record keys: {list(data['records'][0].keys())[:10]}")
                if "result" in data:
                    result = data["result"]
                    if isinstance(result, dict):
                        print(f"  Result keys: {list(result.keys())[:10]}")
            print("  SUCCESS")
            break
    except Exception as e:
        print(f"  Error: {e}")

# Also try the TN OGD platform
print("\n\n=== Trying Tamil Nadu OGD ===")
tn_urls = [
    "https://tn.data.gov.in/backend/dms/v1/ogdpv2in/getdata?offset=0&limit=5",
    "https://tn.data.gov.in/backend/dms/v1/resources?offset=0&limit=5",
]

for url in tn_urls:
    print(f"\nTrying: {url[:100]}...")
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
            print(f"  Status: {resp.status}")
            if isinstance(data, dict):
                print(f"  Keys: {list(data.keys())[:10]}")
            break
    except Exception as e:
        print(f"  Error: {e}")
