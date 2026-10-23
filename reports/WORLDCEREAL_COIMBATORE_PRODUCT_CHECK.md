# WorldCereal Coimbatore Product Check

## AEZ Verification

**AEZ ID**: 11047
**AEZ Name**: Southern India - Tropical Maize Zone
**Bounding Box**: lon [76.81, 83.82], lat [4.43, 13.57]
**Overlap with Coimbatore**: Full district contained within AEZ

## Available Products

| Product | Season | SOS | EOS | Availability |
|---------|--------|-----|-----|--------------|
| tc-annual | Annual | 299 | 298 | Available |
| tc-wintercereals | Winter cereals | 72 | 298 | Available |
| tc-maize-main | Main maize | 298 | 142 | Available |
| tc-maize-second | Second maize | 137 (May 17) | 285 (Oct 12) | Available |
| tc-springcereals | Spring cereals | N/A | N/A | Not defined |

## Recommended Products

### Primary Target: tc-maize-second
- **Season**: May 17 - October 12, 2021
- **Native Resolution**: ~10m
- **CRS**: EPSG:4326
- **Classification**: 0=no data, 1=no maize, 2=maize
- **Confidence**: 0-100 (probability of maize)

### Supporting Product: tc-annual
- **Season**: Annual 2021
- **Purpose**: Temporary crop extent mask
- **Classification**: 0=no data, 1=no temporary crop, 2=temporary crop

## Source URLs

- WorldCereal Hub: https://hub.esa-worldcereal.org/
- Zenodo (global): https://zenodo.org/record/8279147
- Documentation: https://worldcereal.github.io/worldcereal-documentation/

## Notes

- Coimbatore is in the tropical maize zone
- Second maize season (May-Oct) is the main maize season for this region
- Both tc-maize-second and tc-annual are available for 2021
- Products are 10m resolution, suitable for 250m aggregation
