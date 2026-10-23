"""Try to download Coimbatore boundary from alternative sources"""
import requests
import json
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "boundary"

print("=" * 70)
print("TRYING ALTERNATIVE BOUNDARY SOURCES")
print("=" * 70)

# 1. Try OpenStreetMap Overpass API for Coimbatore district
print("\n--- 1. OpenStreetMap Overpass API ---")

# Query for Coimbatore district administrative boundary
overpass_query = """
[out:json][timeout:120];
relation["admin_level"="6"]["name:en"="Coimbatore"]["boundary"="administrative"];
out body;
>;
out skel qt;
"""

try:
    print("Querying Overpass API for Coimbatore district...")
    response = requests.post(
        "http://overpass-api.de/api/interpreter",
        data={"data": overpass_query},
        timeout=180
    )
    print("Status: {}".format(response.status_code))
    
    if response.status_code == 200:
        data = response.json()
        elements = data.get("elements", [])
        print("Elements received: {}".format(len(elements)))
        
        # Parse nodes and ways
        nodes = {}
        ways = {}
        relations = []
        
        for elem in elements:
            if elem["type"] == "node":
                nodes[elem["id"]] = (elem["lon"], elem["lat"])
            elif elem["type"] == "way":
                ways[elem["id"]] = elem.get("nodes", [])
            elif elem["type"] == "relation":
                relations.append(elem)
        
        print("Nodes: {}".format(len(nodes)))
        print("Ways: {}".format(len(ways)))
        print("Relations: {}".format(len(relations)))
        
        # Find the district relation
        for rel in relations:
            tags = rel.get("tags", {})
            if tags.get("name:en", "").lower() == "coimbatore" or tags.get("name", "").lower() == "coimbatore":
                print("\nFound Coimbatore relation: {}".format(rel["id"]))
                print("Tags: {}".format(json.dumps(tags, indent=2)[:500]))
                
                # Extract outer ways
                outer_ways = []
                for member in rel.get("members", []):
                    if member["type"] == "way" and member["role"] == "outer":
                        outer_ways.append(member["ref"])
                
                print("Outer ways: {}".format(len(outer_ways)))
                
                # Build polygon coordinates
                coords = []
                for way_id in outer_ways:
                    if way_id in ways:
                        for node_id in ways[way_id]:
                            if node_id in nodes:
                                coords.append(nodes[node_id])
                
                if coords:
                    # Close polygon
                    if coords[0] != coords[-1]:
                        coords.append(coords[0])
                    
                    print("Total coordinates: {}".format(len(coords)))
                    
                    # Create GeoJSON
                    geojson = {
                        "type": "FeatureCollection",
                        "features": [{
                            "type": "Feature",
                            "properties": {
                                "name": tags.get("name", "Coimbatore"),
                                "name_en": tags.get("name:en", "Coimbatore"),
                                "admin_level": tags.get("admin_level", "6"),
                                "boundary": tags.get("boundary", "administrative"),
                                "source": "OpenStreetMap",
                                "osm_relation_id": rel["id"]
                            },
                            "geometry": {
                                "type": "Polygon",
                                "coordinates": [coords]
                            }
                        }]
                    }
                    
                    # Save
                    output_file = RAW_DIR / "coimbatore_osm_boundary.geojson"
                    with open(output_file, 'w') as f:
                        json.dump(geojson, f, indent=2)
                    
                    print("\nSaved OSM boundary: {}".format(output_file))
                    
                    # Calculate area
                    import geopandas as gpd
                    gdf = gpd.read_file(output_file)
                    gdf_utm = gdf.to_crs(epsg=32643)
                    area = gdf_utm.geometry.area.sum() / 1e6
                    print("OSM boundary area: {:.1f} sq km".format(area))
                    
                    # Bounding box
                    bounds = gdf.total_bounds
                    print("Bounding box: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
                        bounds[0], bounds[1], bounds[2], bounds[3]))
                
                break
    else:
        print("Error: {}".format(response.text[:500]))
        
except Exception as e:
    print("Overpass API failed: {}".format(e))

# 2. Try to get from other sources
print("\n--- 2. Other sources ---")
# Try fetching from data.gov.in or other open data portals
print("Note: Most Indian government GIS portals require authentication")
print("For this project, we will document the GADM limitation and proceed")

print("\n" + "=" * 70)
print("BOUNDARY SOURCE COMPARISON SUMMARY")
print("=" * 70)
print("GADM 4.1: 3,820 sq km (3 taluks - incomplete)")
print("OSM: TBD (checking above)")
print("Official: 4,723 sq km (11 taluks)")
print("\nRecommendation: Use the more complete boundary if available")
