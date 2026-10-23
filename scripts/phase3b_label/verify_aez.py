"""Verify WorldCereal AEZ for Coimbatore"""
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_labels\worldcereal\WorldCereal_AEZ.geojson', 'r') as f:
    aez = json.load(f)

coimbatore_lon, coimbatore_lat = 76.95, 11.0

print('AEZs containing Coimbatore (76.95E, 11.0N):')
print()

for feat in aez['features']:
    props = feat['properties']
    aez_id = props.get('aez_id', 'unknown')
    geom = feat['geometry']
    
    if geom['type'] == 'Polygon':
        coords = geom['coordinates'][0]
        lons = [c[0] for c in coords]
        lats = [c[1] for c in coords]
        
        if min(lons) <= coimbatore_lon <= max(lons) and min(lats) <= coimbatore_lat <= max(lats):
            print(f'AEZ ID: {aez_id}')
            print(f'  tc-annual: SOS={props.get("tc-annual_sos")}, EOS={props.get("tc-annual_eos")}')
            print(f'  tc-wintercereals: SOS={props.get("tc-wintercereals_sos")}, EOS={props.get("tc-wintercereals_eos")}')
            print(f'  tc-maize-main: SOS={props.get("tc-maize-main_sos")}, EOS={props.get("tc-maize-main_eos")}')
            print(f'  tc-maize-second: SOS={props.get("tc-maize-second_sos")}, EOS={props.get("tc-maize-second_eos")}')
            print(f'  tc-springcereals: SOS={props.get("tc-springcereals_sos")}, EOS={props.get("tc-springcereals_eos")}')
            print(f'  Bounding box: lon [{min(lons):.2f}, {max(lons):.2f}], lat [{min(lats):.2f}, {max(lats):.2f}]')
            print()
