"""Check GADM for all Coimbatore features"""
import geopandas as gpd
import fiona
import sys
sys.stdout.reconfigure(encoding='utf-8')

gpkg = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary\gadm41_IND.gpkg"
layers = fiona.listlayers(gpkg)
print("GPKG layers:", layers)

# Read district level (level 2)
gdf = gpd.read_file(gpkg, layer="ADM_ADM_2")
print(f"\nDistrict layer (level 2): {len(gdf)} total features")

# Filter for Coimbatore
cb = gdf[gdf["NAME_2"] == "Coimbatore"]
print(f"Coimbatore district features: {len(cb)}")
for _, row in cb.iterrows():
    print(f"  GID: {row['GID_2']}, NAME: {row['NAME_2']}, TYPE: {row['TYPE_2']}")

# Calculate district polygon area
cb_utm = cb.to_crs(epsg=32643)
area = cb_utm.geometry.area.sum() / 1e6
print(f"\nDistrict polygon area (UTM 43N): {area:,.1f} sq km")

# Read taluk level (level 3)
gdf_t = gpd.read_file(gpkg, layer="ADM_ADM_3")
cb_taluk = gdf_t[gdf_t["NAME_2"] == "Coimbatore"]
print(f"\nCoimbatore taluks (level 3): {len(cb_taluk)}")
cb_taluk_utm = cb_taluk.to_crs(epsg=32643)
for i, (_, row) in enumerate(cb_taluk_utm.iterrows()):
    taluk_area = row.geometry.area / 1e6
    print(f"  {row['NAME_3']:25s} ({row['TYPE_3']:15s}) - {taluk_area:,.1f} sq km")

# Total taluk area
taluk_area = cb_taluk_utm.geometry.area.sum() / 1e6
print(f"\nTotal taluk area: {taluk_area:,.1f} sq km")

# Compare
print(f"\nDistrict polygon area:  {area:,.1f} sq km")
print(f"Sum of taluk areas:     {taluk_area:,.1f} sq km")
print(f"Difference:             {area - taluk_area:,.1f} sq km")
print(f"Official area:          ~4,723 sq km")
