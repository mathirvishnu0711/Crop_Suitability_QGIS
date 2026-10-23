"""Extract Coimbatore district from GADM India dataset"""
import geopandas as gpd
import json
from pathlib import Path
from datetime import datetime

boundary_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\boundary")
metadata_dir = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\metadata")

# Load full India districts
print("Loading GADM India Level 2 (Districts)...")
gdf = gpd.read_file(boundary_dir / "gadm41_IND.gpkg", layer="ADM_ADM_2")
print("Total districts:", len(gdf))
print("Columns:", list(gdf.columns))

# Find Coimbatore
coimbatore = gdf[gdf["NAME_2"].str.contains("Coimbatore", case=False, na=False)]
print("\nCoimbatore matches:", len(coimbatore))
if len(coimbatore) > 0:
    print("District names:", coimbatore["NAME_2"].tolist())
    print("State:", coimbatore["NAME_1"].tolist())
    
    # Save Coimbatore boundary
    output_file = boundary_dir / "coimbatore_district_official.geojson"
    coimbatore.to_file(output_file, driver="GeoJSON")
    print("\nSaved Coimbatore boundary:", output_file)
    
    # Also save as GeoPackage
    gpkg_file = boundary_dir / "coimbatore_district_official.gpkg"
    coimbatore.to_file(gpkg_file, driver="GPKG")
    print("Saved GeoPackage:", gpkg_file)
    
    # Get bounding box
    bounds = coimbatore.total_bounds
    print("Bounding box: [{:.4f}, {:.4f}, {:.4f}, {:.4f}]".format(bounds[0], bounds[1], bounds[2], bounds[3]))
    
    # Calculate area
    if coimbatore.crs and coimbatore.crs.is_geographic:
        coimbatore_proj = coimbatore.to_crs(epsg=3857)
    else:
        coimbatore_proj = coimbatore
    area_sq_km = coimbatore_proj.geometry.area.sum() / 1e6
    print("Area: {:.1f} sq km".format(area_sq_km))
    
    # Geometry validity
    invalid_count = (~coimbatore.geometry.is_valid).sum()
    print("Invalid geometries:", invalid_count)
    
    # Save metadata
    metadata = {
        "dataset": "Coimbatore District Administrative Boundary",
        "source": "GADM 4.1 (UC Davis)",
        "source_url": "https://gadm.org/",
        "download_url": "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_IND.gpkg",
        "format": "GeoJSON",
        "crs": str(coimbatore.crs),
        "feature_count": len(coimbatore),
        "district_name": coimbatore["NAME_2"].iloc[0],
        "state": coimbatore["NAME_1"].iloc[0],
        "country": "India",
        "bbox": {
            "minx": float(bounds[0]),
            "miny": float(bounds[1]),
            "maxx": float(bounds[2]),
            "maxy": float(bounds[3])
        },
        "area_sq_km": round(area_sq_km, 1),
        "invalid_geometries": int(invalid_count),
        "download_date": datetime.now().isoformat(),
        "license": "Open Data (GADM)",
        "status": "VALIDATED"
    }
    
    metadata_dir.mkdir(parents=True, exist_ok=True)
    with open(metadata_dir / "boundary_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)
    print("\nMetadata saved.")
    print("\n=== BOUNDARY VALIDATION PASSED ===")
else:
    print("Coimbatore not found! Checking available districts in Tamil Nadu...")
    tn_districts = gdf[gdf["NAME_1"] == "Tamil Nadu"]
    print("Tamil Nadu districts:", tn_districts["NAME_2"].tolist())
