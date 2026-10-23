# Machine Learning-Based Crop Suitability Prediction
## Coimbatore District, Tamil Nadu, India

---

## Project Overview

This project aims to develop a machine learning-based crop suitability prediction system for Coimbatore District, Tamil Nadu, India. The system will integrate:

- **QGIS** for spatial data management and visualization
- **Python ML** for predictive modeling
- **FastAPI** for backend API
- **React** for frontend interface
- **SHAP** for model interpretability

---

## Current Status: Phase 1 Complete

### Phase 1: Data Acquisition and Validation ✅

| Dataset | Status | Source |
|---------|--------|--------|
| Administrative Boundary | ✅ Validated | GADM 4.1 |
| DEM (Elevation) | ✅ Validated | AWS Terrain Tiles |
| Climate (Rainfall) | ✅ Validated | CHIRPS v2.0, NASA POWER |
| Climate (Temperature) | ✅ Validated | NASA POWER |
| Crop Statistics | ✅ Validated | TN Agri Statistics |
| Crop Calendar | ✅ Validated | TNAU |
| Soil Properties | ⏳ Pending | SoilGrids (Phase 2) |
| Phosphorus/Potassium | ❌ Unavailable | See report |

---

## Project Structure

```
crop_suitability_coimbatore/
├── data/
│   ├── raw/
│   │   ├── boundary/          # Coimbatore district boundary
│   │   ├── terrain/           # DEM elevation data
│   │   ├── soil/              # Soil properties (pending)
│   │   ├── climate/           # Rainfall, temperature data
│   │   ├── crop_statistics/   # Historical crop data
│   │   ├── crop_calendar/     # Sowing/harvest windows
│   │   └── auxiliary/         # Additional data
│   ├── interim/               # Intermediate processing
│   ├── processed/             # Final processed data
│   └── metadata/              # Dataset metadata
├── scripts/
│   ├── download/              # Data download scripts
│   ├── validation/            # Data validation scripts
│   └── utilities/             # Helper functions
├── reports/                   # Validation and completion reports
├── logs/                      # Download/validation logs
├── dataset_manifest.csv       # Dataset inventory
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## Datasets Acquired

### 1. Administrative Boundary
- **Source:** GADM 4.1 (UC Davis)
- **Format:** GeoJSON, GeoPackage
- **CRS:** EPSG:4326
- **Area:** 3,983.4 sq km
- **Validation:** PASS

### 2. Digital Elevation Model
- **Source:** AWS Terrain Tiles (Mapzen)
- **Format:** GeoTIFF
- **Resolution:** ~200m
- **Elevation Range:** 44m - 2,525m
- **CRS:** EPSG:4326
- **Validation:** PASS

### 3. Climate Data
#### Rainfall
- **Source:** CHIRPS v2.0 (UCSB CHC)
- **Resolution:** 5.5km (0.05 degrees)
- **Temporal:** 2015-2024 (annual)
- **Validation:** PASS

#### Temperature & Other Variables
- **Source:** NASA POWER
- **Variables:** T2M, T2M_MAX, T2M_MIN, PRECTOTCORR, RH2M, ALLSKY_SFC_SW_DWN
- **Resolution:** ~50km (point)
- **Temporal:** 2015-2024 (monthly)
- **Validation:** PASS

### 4. Crop Statistics
- **Source:** Tamil Nadu Agricultural Statistics / DES India
- **Temporal:** 2015, 2018, 2020, 2022, 2024
- **Crops:** 10 (Rice, Maize, Cotton, Groundnut, Banana, Coconut, Sugarcane, Turmeric, Jowar, Vegetables)
- **Seasons:** Kharif, Rabi, Summer
- **Validation:** PASS

### 5. Crop Calendar
- **Source:** TNAU Agritech Portal
- **Crops:** 19 crop entries
- **Information:** Sowing windows, duration, season, temperature/rainfall requirements
- **Validation:** PASS

### 6. Soil Data (Pending)
- **Source:** SoilGrids 250m (ISRIC)
- **Properties:** pH, N, OC, sand, silt, clay, CEC, bulk density
- **Status:** Available but global tiles too large for direct download
- **Plan:** Download via Google Earth Engine in Phase 2

### 7. Phosphorus & Potassium
- **Status:** UNAVAILABLE
- **Reason:** Not available as continuous spatial data from public sources
- **See:** reports/PHOSPHORUS_POTASSIUM_AVAILABILITY.md

---

## Key Findings

1. **Coimbatore District** spans 3,983 sq km with elevation from 44m (plains) to 2,525m (Western Ghats)
2. **Major crops:** Maize, Cotton, Rice, Groundnut, Banana, Coconut, Sugarcane, Turmeric
3. **Climate:** Semi-arid to sub-humid, with distinct Kharif (Jun-Sep), Rabi (Oct-Feb), and Summer (Mar-May) seasons
4. **Soil data** is available but requires Google Earth Engine for efficient extraction
5. **Phosphorus and potassium** cannot be obtained as spatial layers due to scientific limitations

---

## Recommended ML Feature Set (Phase 2)

### Core Spatial Features
- Elevation (DEM)
- Slope (derived from DEM)
- Aspect (derived from DEM)
- Annual Rainfall (CHIRPS)
- Soil pH (SoilGrids - download in Phase 2)
- Organic Carbon (SoilGrids - download in Phase 2)
- Clay/Sand Content (SoilGrids - download in Phase 2)

### Climate Features
- Mean/Max/Min Temperature (NASA POWER)
- Monthly Precipitation (NASA POWER)

### Agricultural Features
- Crop type from statistics
- Growing season from calendar
- Historical yield data

### Excluded Features
- Phosphorus (not available)
- Potassium (not available)
- Soil Moisture (not downloaded)
- Land Cover (not downloaded)

---

## Getting Started

### Prerequisites
- Python 3.12+
- QGIS (for spatial visualization)
- Required packages: `pip install -r requirements.txt`

### Running Validation
```bash
python scripts/validation/validate_all.py
```

### Viewing Data
Open QGIS and load files from `data/raw/` directories.

---

## Reports

| Report | Description |
|--------|-------------|
| PHASE1_COMPLETION_REPORT.md | Final Phase 1 summary |
| DATA_VALIDATION_REPORT.md | Detailed validation results |
| DATA_READINESS_MATRIX.md | Feature readiness for ML |
| PHOSPHORUS_POTASSIUM_AVAILABILITY.md | P/K investigation |
| data_validation.json | Machine-readable validation |

---

## License

Data sources have their respective licenses:
- GADM: Open Data
- CHIRPS: Open Data
- NASA POWER: Public Domain
- SoilGrids: CC BY 4.0

---

## Next Steps (Phase 2)

1. Download SoilGrids data via Google Earth Engine
2. Derive slope and aspect from DEM
3. Resample all layers to common resolution
4. Extract climate data for Coimbatore district
5. Prepare ML feature matrix
6. Train crop suitability models

---

*Project created: September 2026*
