"""Try to download crop statistics from data.gov.in API"""
import urllib.request
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

# data.gov.in API endpoint for the crop production dataset
# Dataset ID: 4f02fefc-791e-42ef-b2c8-867d44e3229d (from URL pattern)
print("=== data.gov.in API ===")

# Try the OGD API
api_urls = [
    "https://data.gov.in/backend/dms/v1/ogdpv2in/getdata?filters%5Bgroup%5D=4f02fefc-791e-42ef-b2c8-867d44e3229d&offset=0&limit=10",
    "https://data.gov.in/backend/dms/v1/resources?filters%5Bgroup%5D=4f02fefc-791e-42ef-b2c8-867d44e3229d&offset=0&limit=10",
    "https://data.gov.in/ogdpv2in/getdata?filters%5Bgroup%5D=4f02fefc-791e-42ef-b2c8-867d44e3229d",
]

for url in api_urls:
    print(f"\nTrying: {url[:100]}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            print(f"  Status: {resp.status}")
            if isinstance(data, dict):
                print(f"  Keys: {list(data.keys())[:10]}")
                if "records" in data:
                    print(f"  Records: {len(data['records'])}")
                if "results" in data:
                    print(f"  Results: {len(data['results'])}")
            elif isinstance(data, list):
                print(f"  Items: {len(data)}")
            break
    except Exception as e:
        print(f"  Error: {e}")

# Try searching for Coimbatore in a known dataset
print("\n=== Searching for Tamil Nadu crop data ===")
search_urls = [
    "https://data.gov.in/backend/dms/v1/ogdpv2in/getdata?offset=0&limit=5&filters%5Btitle%5D=crop+production",
    "https://data.gov.in/backend/dms/v1/resources?offset=0&limit=10",
]

for url in search_urls:
    print(f"\nTrying: {url[:100]}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            if isinstance(data, dict) and "records" in data:
                for rec in data["records"][:3]:
                    title = rec.get("title", "N/A")
                    rid = rec.get("id", "N/A")
                    print(f"  {title[:80]} (id={rid})")
            break
    except Exception as e:
        print(f"  Error: {e}")
