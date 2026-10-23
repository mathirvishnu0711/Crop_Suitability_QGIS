"""Try different Overpass query for Coimbatore boundary"""
import requests
import json
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "boundary"

# Try different query formats
queries = [
    # Query 1: Simple relation search
    """
    [out:json][timeout:180];
    area["name:en"="Tamil Nadu"]["admin_level"="4"]->.tn;
    (
      relation["admin_level"="6"]["name:en"="Coimbatore"](area.tn);
      relation["admin_level"="6"]["name"="Coimbatore District"](area.tn);
      relation["admin_level"="6"]["name"="கோயம்புத்தூர்"](area.tn);
    );
    out body;
    """,
    # Query 2: Direct search
    """
    [out:json][timeout:180];
    relation["type"="boundary"]["boundary"="administrative"]["name"~"Coimbatore"]["admin_level"="6"];
    out body;
    """,
    # Query 3: Search by name containing Coimbatore
    """
    [out:json][timeout:180];
    (
      relation["boundary"="administrative"]["name"~"Coimbatore"]["admin_level"="6"];
      relation["boundary"="administrative"]["name"~"Coimbatore"]["admin_level"="5"];
    );
    out body;
    """,
]

for i, query in enumerate(queries, 1):
    print("\n--- Query {} ---".format(i))
    print("Query preview: {}".format(query.strip()[:100]))
    
    try:
        response = requests.post(
            "http://overpass-api.de/api/interpreter",
            data={"data": query},
            timeout=180
        )
        print("Status: {}".format(response.status_code))
        
        if response.status_code == 200:
            data = response.json()
            elements = data.get("elements", [])
            print("Elements: {}".format(len(elements)))
            
            # Find relations
            relations = [e for e in elements if e["type"] == "relation"]
            print("Relations: {}".format(len(relations)))
            
            for rel in relations:
                tags = rel.get("tags", {})
                name = tags.get("name", tags.get("name:en", "Unknown"))
                print("  - {} (id: {})".format(name, rel["id"]))
                print("    Tags: {}".format(json.dumps(tags, indent=0)[:200]))
            
            if relations:
                print("\nFound {} relation(s). Will process first one.".format(len(relations)))
                break
        else:
            print("Error response: {}".format(response.text[:200]))
            
    except Exception as e:
        print("Error: {}".format(e))

# If we found relations, process the first one
if 'relations' in dir() and relations:
    rel = relations[0]
    print("\n--- Processing relation {} ---".format(rel["id"]))
    
    # Get full geometry
    full_query = """
    [out:json][timeout:180];
    relation({});
    out body;
    >;
    out skel qt;
    """.format(rel["id"])
    
    try:
        response = requests.post(
            "http://overpass-api.de/api/interpreter",
            data={"data": full_query},
            timeout=180
        )
        
        if response.status_code == 200:
            data = response.json()
            elements = data.get("elements", [])
            print("Full geometry elements: {}".format(len(elements)))
            
            # Parse nodes and ways
            nodes = {}
            ways = {}
            
            for elem in elements:
                if elem["type"] == "node":
                    nodes[elem["id"]] = (elem["lon"], elem["lat"])
                elif elem["type"] == "way":
                    ways[elem["id"]] = elem.get("nodes", [])
            
            # Get outer ways from relation
            outer_ways = []
            for member in rel.get("members", []):
                if member["type"] == "way" and member["role"] == "outer":
                    outer_ways.append(member["ref"])
            
            print("Outer ways: {}".format(len(outer_ways)))
            
            # Build polygon
            coords = []
            for way_id in outer_ways:
                if way_id in ways:
                    for node_id in ways[way_id]:
                        if node_id in nodes:
                            coords.append(nodes[node_id])
            
            if coords:
                if coords[0] != coords[-1]:
                    coords.append(coords[0])
                
                print("Coordinates: {}".format(len(coords)))
                
                # Create GeoJSON
                tags = rel.get("tags", {})
                geojson = {
                    "type": "FeatureCollection",
                    "features": [{
                        "type": "Feature",
                        "properties": {
                            "name": tags.get("name", "Coimbatore"),
                            "name_en": tags.get("name:en", "Coimbatore"),
                            "admin_level": tags.get("admin_level", "6"),
                            "source": "OpenStreetMap",
                            "osm_id": rel["id"]
                        },
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": [coords]
                        }
                    }]
                }
                
                output_file = RAW_DIR / "coimbatore_osm_boundary.geojson"
                with open(output_file, 'w') as f:
                    json.dump(geojson, f, indent=2)
                
                print("\nSaved: {}".format(output_file))
                
                # Calculate area
                import geopandas as gpd
                gdf = gpd.read_file(output_file)
                gdf_utm = gdf.to_crs(epsg=32643)
                area = gdf_utm.geometry.area.sum() / 1e6
                print("Area: {:.1f} sq km".format(area))
                
                bounds = gdf.total_bounds
                print("Bounds: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(
                    bounds[0], bounds[1], bounds[2], bounds[3]))
        else:
            print("Full query failed: {}".format(response.status_code))
            
    except Exception as e:
        print("Error: {}".format(e))
else:
    print("\nNo relations found from any query.")
