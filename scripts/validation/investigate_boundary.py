"""Investigate GADM boundary vs official boundary discrepancy"""
import geopandas as gpd
import json
from pathlib import Path
import requests

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"

print("=" * 70)
print("BOUNDARY DISCREPANCY INVESTIGATION")
print("=" * 70)

# 1. Check GADM Level 3 (sub-district/taluk) data
print("\n--- 1. Checking GADM Level 3 (Taluk) data ---")
gpkg_file = RAW_DIR / "boundary" / "gadm41_IND.gpkg"

try:
    # Load taluk-level data
    gdf_taluk = gpd.read_file(gpkg_file, layer="ADM_ADM_3")
    print("Total features (taluk level): {}".format(len(gdf_taluk)))
    
    # Find Coimbatore taluks
    # First find the parent district
    coimbatore_mask = gdf_taluk["NAME_1"] == "Tamil Nadu"
    tn_taluks = gdf_taluk[coimbatore_mask]
    
    # Find taluks that belong to Coimbatore district
    # Check NAME_2 for Coimbatore
    cb_taluk_mask = tn_taluks["NAME_2"].str.contains("Coimbatore", case=False, na=False)
    cb_taluks = tn_taluks[cb_taluk_mask]
    
    print("\nTaluks in Coimbatore district (GADM): {}".format(len(cb_taluks)))
    for _, row in cb_taluks.iterrows():
        print("  - {} (GID: {})".format(row["NAME_3"], row["GID_3"]))
    
    # Calculate area of Coimbatore taluks combined
    if len(cb_taluks) > 0:
        cb_taluk_utm = cb_taluks.to_crs(epsg=32643)
        total_area = cb_taluk_utm.geometry.area.sum() / 1e6
        print("\nTotal area of Coimbatore taluks (GADM): {:.1f} sq km".format(total_area))
        
        # Individual taluk areas
        print("\nIndividual taluk areas:")
        for _, row in cb_taluks.iterrows():
            taluk_gdf = gpd.GeoDataFrame([row], crs=cb_taluks.crs)
            taluk_utm = taluk_gdf.to_crs(epsg=32643)
            area = taluk_utm.geometry.area.sum() / 1e6
            print("  {}: {:.1f} sq km".format(row["NAME_3"], area))
    
except Exception as e:
    print("Error loading taluk data: {}".format(e))

# 2. Compare with official list of taluks
print("\n--- 2. Official Coimbatore taluks (from government sources) ---")
print("According to coimbatore.nic.in:")
print("  Revenue Divisions: 3")
print("  Taluks: 11")
print("  Villages: 295")
print("\nOfficial taluks (from Wikipedia/Census):")
official_taluks = [
    "Annur", "Coimbatore North", "Coimbatore South", 
    "Kinathukadavu", "Madukkarai", "Mettupalayam",
    "Perur", "Pollachi", "Sulur", "Valparai", "Anamalai"
]
for t in official_taluks:
    print("  - {}".format(t))

# 3. Check what GADM is missing
print("\n--- 3. Analysis ---")
print("GADM 4.1 Coimbatore area: 3,820 sq km")
print("Official Coimbatore area: 4,723 sq km")
print("Discrepancy: 903 sq km (19.1%)")
print("\nPossible explanations:")
print("  1. GADM may use older boundary (pre-2008 tiruppur separation)")
print("  2. GADM may miss some taluks or use different taluk definitions")
print("  3. Area calculation methodology differences")
print("  4. GADM may use simplified geometry")

# 4. Try to download Census of India 2011 district boundary
print("\n--- 4. Attempting to download Census/official boundary ---")

# Try datameet which hosts cleaned Census boundaries
datameet_urls = [
    "https://raw.githubusercontent.com/datameet/maps/master/District/2011_Districts.shp",
    "https://raw.githubusercontent.com/datameet/maps/master/District/districts.shp",
]

for url in datameet_urls:
    try:
        print("Trying: {}".format(url[:80]))
        r = requests.head(url, timeout=10)
        print("  Status: {}".format(r.status_code))
    except Exception as e:
        print("  Error: {}".format(str(e)[:50]))

# 5. Save investigation results
print("\n--- 5. Saving investigation results ---")
investigation = {
    "gadm_area_sq_km": 3820.0,
    "official_area_sq_km": 4723,
    "discrepancy_sq_km": 903.0,
    "discrepancy_pct": 19.1,
    "official_taluks_count": 11,
    "official_taluks": official_taluks,
    "gadm_taluk_count": len(cb_taluks) if 'cb_taluks' in dir() else 0,
    "analysis": [
        "GADM 4.1 boundary area (3,820 sq km) is 19.1% smaller than official area (4,723 sq km)",
        "Official Coimbatore District has 11 taluks as per government sources",
        "GADM may be using an older or simplified boundary definition",
        "The discrepancy is significant and should be documented",
        "For this project, we will use the GADM boundary but document the limitation",
        "Alternative: Download Census 2011 boundary from datameet or Census portal"
    ],
    "recommendation": "Use GADM boundary with documented area discrepancy"
}

with open(REPORTS_DIR / "boundary_discrepancy_analysis.json", 'w') as f:
    json.dump(investigation, f, indent=2)

print("Investigation saved to: boundary_discrepancy_analysis.json")
