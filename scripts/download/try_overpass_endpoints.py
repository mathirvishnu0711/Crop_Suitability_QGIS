"""Try alternative Overpass endpoints for Coimbatore boundary"""
import requests
import json

# Alternative Overpass endpoints
endpoints = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "http://overpass-api.de/api/interpreter",
]

query = """
[out:json][timeout:180];
relation["boundary"="administrative"]["name"~"Coimbatore"]["admin_level"="6"];
out body;
"""

for endpoint in endpoints:
    print("Trying: {}".format(endpoint[:60]))
    try:
        response = requests.post(endpoint, data={"data": query}, timeout=60)
        print("  Status: {}".format(response.status_code))
        if response.status_code == 200:
            data = response.json()
            elements = data.get("elements", [])
            print("  Elements: {}".format(len(elements)))
            relations = [e for e in elements if e["type"] == "relation"]
            print("  Relations: {}".format(len(relations)))
            if relations:
                for rel in relations:
                    name = rel.get("tags", {}).get("name", "Unknown")
                    print("    - {} (id: {})".format(name, rel["id"]))
                break
        else:
            print("  Error: {}".format(response.text[:100]))
    except Exception as e:
        print("  Exception: {}".format(str(e)[:80]))
