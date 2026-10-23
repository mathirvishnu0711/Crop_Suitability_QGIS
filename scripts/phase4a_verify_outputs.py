import os, sys
sys.stdout.reconfigure(encoding='utf-8')
proj = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore'

def chk(path, label):
    exists = os.path.exists(path)
    size = os.path.getsize(path) if exists else 0
    status = "OK" if exists else "MISSING"
    print(f"  [{status:7s}] {label}" + (f" ({size//1024} KB)" if exists else ""))

print("=== KNOWLEDGE BASE ===")
chk(f"{proj}/data/knowledge/crop_requirements.csv", "crop_requirements.csv")
chk(f"{proj}/data/knowledge/crop_requirements.json", "crop_requirements.json")

print("\n=== SUITABILITY RASTERS ===")
sd = f"{proj}/data/processed/suitability"
for c in ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]:
    chk(f"{sd}/{c}_agronomic_suitability_250m.tif", f"{c}_agronomic_suitability_250m.tif")
chk(f"{sd}/best_crop_agronomic_250m.tif", "best_crop_agronomic_250m.tif")
chk(f"{sd}/best_crop_legend.csv", "best_crop_legend.csv")
chk(f"{sd}/crop_suitability_rankings_250m.parquet", "crop_suitability_rankings_250m.parquet")
chk(f"{sd}/sensitivity_analysis.csv", "sensitivity_analysis.csv")

print("\n=== COMPONENT RASTERS (MAIZE) ===")
for comp in ["ph", "rainfall", "texture", "slope"]:
    chk(f"{sd}/maize_{comp}_score_250m.tif", f"maize_{comp}_score_250m.tif")

print("\n=== REPORTS ===")
for r in ["CROP_REQUIREMENT_PROVENANCE.md", "REQUIREMENT_FEATURE_MAPPING.md",
          "SUITABILITY_WEIGHTING_METHOD.md", "SUITABILITY_CLASSIFICATION_METHOD.md",
          "MAIZE_AGRONOMIC_VS_OBSERVED.md", "SUITABILITY_SENSITIVITY_ANALYSIS.md"]:
    chk(f"{proj}/reports/{r}", r)

print("\n=== SCRIPTS ===")
chk(f"{proj}/scripts/validation/validate_crop_knowledge_base.py", "validate_crop_knowledge_base.py")
chk(f"{proj}/scripts/phase4a_click_location_engine.py", "phase4a_click_location_engine.py")
chk(f"{proj}/scripts/phase4a_suitability_engine.py", "phase4a_suitability_engine.py")
