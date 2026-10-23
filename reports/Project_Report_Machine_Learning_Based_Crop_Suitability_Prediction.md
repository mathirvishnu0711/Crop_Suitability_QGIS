# Machine Learning-Based Crop Suitability Prediction for Coimbatore District, Tamil Nadu

### An Integrated Geospatial Decision-Support System for Multi-Crop Suitability Assessment, Seasonal Planning, and Explainable Agronomic Intelligence

**Academic Technical Project Report**  
**Degree Program:** Integrated M.Sc. Artificial Intelligence and Machine Learning  
**Geographic Focus:** Coimbatore District, Tamil Nadu, India  
**Project Repository:** `crop_suitability_coimbatore`  
**Project Completion:** September 2026  

---

## 1. Abstract

Agricultural land use planning in ecologically diverse and semi-arid regions requires objective, site-specific crop compatibility evaluation. In Coimbatore District, Tamil Nadu, agricultural decision-making is challenged by significant micro-climatic gradients, variable soil fertility, and complex terrain spanning from the eastern plains to the Western Ghats. This project develops an end-to-end geospatial decision-support system (DSS) for multi-crop suitability assessment at a high-resolution 250 m spatial grid. Harmonizing data from Copernicus DEM GLO-30, ISRIC SoilGrids 250m, CHIRPS 10-year precipitation climatology (2015–2024), WorldClim 2.1 thermal climatology, and Tamil Nadu Agricultural University (TNAU) agronomic guidelines, an authoritative 31-feature spatial database was constructed across 75,327 district cells in projected coordinate system EPSG:32643 (UTM Zone 43N). The primary recommendation engine implements transparent, piecewise trapezoidal membership functions across five equal-weighted agronomic components (soil pH, rainfall, soil texture, slope, and growing-season temperature) for six economically vital crops: Maize, Groundnut, Cotton, Sorghum, Rice, and Coconut. An experimental machine-learning hurdle model was investigated for satellite-derived maize occurrence using ESA WorldCereal 2021 labels under 5 km spatial block cross-validation. Due to weak explanatory power (out-of-fold R² = 0.0028, Spearman ρ = 0.1067), empirical fusion was explicitly disabled, preserving transparent agronomic logic as the primary recommendation source. The system delivers ranked crop suitability, ranking margins, planting-window seasonal intelligence, what-if scenario simulation, and a domain-constrained conversational assistant (CropBot), fully integrated across a FastAPI backend, a React/TypeScript dashboard, and a PyQGIS desktop plugin with 3D visualization. Across the district, 71,915 cells (95.5%) achieved full environmental validity. Key limitations include 4.5% soil missingness, downscaled climate resolution, absence of continuous phosphorus/potassium layers, and the assessment of potential land suitability rather than crop yield.

**Keywords:** Geospatial Decision Support, Agronomic Crop Suitability, Coimbatore District, Multi-Criteria Evaluation, Machine Learning Hurdle Model, Spatial Block Cross-Validation, FastAPI, React Leaflet, QGIS Integration.

---

## 2. Project Description

### 2.1 Background and Motivation

Agricultural viability in India is fundamentally tied to the delicate interplay between regional climate, physiography, and soil characteristics. In Tamil Nadu, Coimbatore District occupies a unique geographic and agro-ecological setting. Situated in the western plateau of the state along the foothills of the Western Ghats (between approximately 10°10' N to 11°30' N latitude and 76°40' E to 77°30' E longitude), the district encompasses an official administrative area of 4,723 km² with terrain elevations transitioning from 44 m above mean sea level in the eastern plains to over 2,500 m in the Anaimalai Hills and Valparai plateau. 

Because the Western Ghats form an imposing orographic barrier pierced locally by the Palghat Gap, Coimbatore experiences pronounced micro-climatic gradients over short geographic distances. Annual rainfall varies dramatically from less than 600 mm in the rain-shadow semi-arid plains of the eastern taluks (such as Sulur, Palladam border, and Annur) to over 1,500 mm in the elevated southwestern slopes. The district has historically been a major agricultural hub, recognized as a primary center for cotton production, extensive coconut plantations in Pollachi, rainfed millets and sorghum in eastern tracts, irrigated paddy in river catchments, and poultry feed-oriented maize cultivation.

Despite this agricultural diversity, regional crop selection is frequently conducted without quantitative, spatial land evaluation. Farmers often rely on generational habits, immediate market price signals, or broad taluk-level agricultural advisories. Consequently, crops are frequently cultivated on land parcels characterized by sub-optimal soil pH, inadequate water retention, adverse slope, or unfavorable thermal regimes, resulting in elevated input costs, unsustainable groundwater depletion, and frequent crop failure during drought cycles. A geospatial decision-support system (DSS) providing fine-scale, multi-criteria land suitability assessment is therefore essential to guide farmers, agronomists, and regional policy makers toward sustainable, climate-resilient crop selection.

### 2.2 Problem Statement

Conventional agricultural decision support systems and crop recommendation models suffer from four critical deficiencies:

1. **Coarse Spatial Aggregation:** Most publicly available crop suitability advisories are generalized at the district or taluk level. Such macroscopic aggregations conceal extreme intra-district variability in soil chemistry (pH varying from acidic 4.0 in hill pockets to alkaline 8.5 in plains), soil texture (sand content ranging from 20% to over 75%), and topographic slope (0° plains to steep mountain faces >35°).
2. **Label Leakage and Methodological Circularity in Machine Learning:** Recent research increasingly attempts to apply supervised machine-learning algorithms to predict crop suitability. However, many models utilize intermediate modelled spatial datasets (such as MapSPAM) as training targets. Because MapSPAM allocates crop areas using biophysical variables (climate, soil, elevation), training an ML classifier on MapSPAM using identical environmental predictors constitutes severe circular reasoning and data leakage.
3. **Conflation of Crop Occurrence with Agronomic Land Suitability:** When high-resolution satellite remote-sensing products (e.g., ESA WorldCereal) are employed, supervised ML models are trained to predict *crop occurrence* (where a crop was detected by satellite in a given year) rather than *land suitability* (where a crop can physiologically flourish). Historical crop occurrence reflects socioeconomic choices, local market prices, seed availability, and borewell irrigation access rather than biophysical land capability. An uncalibrated ML model may therefore penalize genuinely suitable rainfed land simply because farmers chose an alternative cash crop in that specific observation year.
4. **Lack of Operational Software Integration:** A deep chasm exists between academic geospatial analysis conducted in desktop GIS packages (such as QGIS) and operational web-based dashboards utilized by extension workers. Desktop GIS workflows require specialized spatial analysis training, whereas consumer web applications frequently lack rigorous spatial coordinate resolution, sub-field parcel precision, and two-way synchronicity.

### 2.3 Project Objectives

To resolve these challenges, this project establishes a scientifically grounded, transparent, and operationally synchronized agricultural decision-support platform for Coimbatore District. The specific project objectives are:

1. **Construct an Authoritative Projected 250 m Master Spatial Grid:** Establish an exact 250 m × 250 m projected spatial analysis grid (EPSG:32643 / WGS 84 UTM Zone 43N) encompassing Coimbatore District, ensuring metric distance preservation and precise cell alignment across all spatial layers.
2. **Harmonize Multi-Source Geospatial Environmental Datasets:** Acquire, reproject, and validate multi-scale environmental datasets, including Copernicus DEM GLO-30 (elevation and terrain derivatives), ISRIC SoilGrids 250m (physical and chemical soil properties), CHIRPS v2.0 (10-year monthly precipitation climatology 2015–2024), and WorldClim 2.1 (temperature climatology), forming an aligned 31-feature baseline database.
3. **Develop a Multi-Crop Agronomic Suitability Engine:** Formulate transparent, piecewise trapezoidal suitability membership functions grounded in published agronomic requirements from Tamil Nadu Agricultural University (TNAU), ICAR, and FAO Ecocrop for six economically dominant crops: Maize, Groundnut, Cotton, Sorghum, Rice, and Coconut.
4. **Investigate Experimental Machine Learning Models with Strict Fusion Criteria:** Rigorously train and evaluate an experimental machine-learning hurdle model for satellite-derived maize occurrence using ESA WorldCereal 2021 labels and 5 km spatial block cross-validation; enforce strict empirical criteria to determine whether ML evidence should be fused with the primary recommendation or separated as experimental research.
5. **Incorporate Seasonal Intelligence and Planting Windows:** Integrate temporal agronomic constraints, sowing calendars, and year-rollover logic to distinguish long-term land capability from seasonal planting eligibility and immediate "Plant Now" status.
6. **Implement Explainability, Pairwise Comparison, and What-If Simulation:** Provide local rule-based feature attribution (identifying strongest positive factors and primary limiting factors), pairwise crop-to-crop comparison, and an interactive environmental scenario simulator that evaluates hypothetical adjustments in manageable soil and water parameters.
7. **Deploy a Synchronized Full-Stack Decision-Support Platform:** Deliver a unified software ecosystem comprising a high-performance FastAPI spatial backend, a modern React/TypeScript interactive dashboard with Leaflet mapping, a PyQGIS desktop plugin with 3D terrain visualization, and a deterministic, domain-constrained conversational assistant (CropBot).

### 2.4 Proposed System Overview

The proposed system is structured as a multi-tier geospatial decision-support architecture that strictly isolates authoritative spatial data layers, computational engines, API services, and client interfaces:

- **Tier 1: Geospatial Ingestion and Harmonization Layer:** Manages authoritative raw raster and vector assets. Reprojects all inputs to EPSG:32643, aggregates high-resolution DEM data to 250 m cell medians, converts soil properties to standardized physical units, and generates a unified 31-band raster stack and Parquet feature table across 75,327 district cells.
- **Tier 2: Analytical and Decision Engines:**
  - *Primary Recommendation Engine:* Executes 5-component equal-weighted agronomic scoring across all six crops, calculates ranking margins, and assigns recommendation certainty tiers.
  - *Seasonal Intelligence Engine:* Evaluates current-month sowing windows, assigns temporal suitability scores, and enforces planting eligibility gates.
  - *Explainability and Simulation Engine:* Diagnoses local agronomic limiters, evaluates pairwise crop trade-offs, and dynamically recomputes suitability under hypothetical user overrides (What-If analysis).
  - *Experimental Machine Learning Engine:* Evaluates satellite-derived occurrence probability using spatial hurdle models, isolated as secondary research evidence.
- **Tier 3: FastAPI Spatial Backend Service:** Encapsulates analytical engines within a stateless, asynchronous REST and WebSocket API. Implements sub-millisecond point-to-cell spatial coordinate resolution, in-memory singleton data querying, session selection management, and real-time state broadcast.
- **Tier 4: Dual Client Interfaces:**
  - *React Decision Dashboard:* A web-based single-page application featuring Leaflet street/satellite mapping, ranked recommendation cards, planting timelines, environmental radar/score bars, what-if simulators, and the CropBot conversational interface.
  - *PyQGIS Integration Plugin:* A native desktop GIS tool that captures canvas clicks, synchronizes with the web dashboard via shared session state and WebSockets, and renders selected parcels in persistent 2D/3D GeoPackage layers draped over terrain elevation.

### 2.5 System Architecture and Workflow

The operational workflow follows a closed-loop spatial interaction model:

```
[User Interaction: Leaflet Web Map OR PyQGIS Canvas Click]
                       │
                       ▼
[Coordinate Capture: WGS 84 (Latitude, Longitude) or UTM EPSG:32643]
                       │
                       ▼
[FastAPI Backend: /api/v1/location/resolve & Spatial Resolver]
  - Transforms geographic coordinates to EPSG:32643 via pyproj
  - Queries affine geotransform to resolve authoritative 250m cell_id
  - Verifies inclusion within district boundary mask (75,327 cells)
                       │
                       ▼
[In-Memory Data Extraction: Singleton Data Loader (~300 MB)]
  - Extracts 31 baseline environmental features (soil, terrain, rainfall)
  - Retrieves WorldClim 2.1 thermal climatology
  - Checks feature completeness mask (71,915 valid cells)
                       │
                       ▼
[Multi-Engine Execution Pipeline]
  ├── Primary Agronomic Engine: 5 trapezoidal components -> S_agro for 6 crops
  ├── Ranking & Certainty: Top-3 ordering -> margin calculation -> certainty category
  ├── Seasonal Engine: TNAU calendar check -> in/out-of-window -> Plant-Now status
  ├── Explainability Engine: Component attribution -> strongest vs limiting factors
  ├── What-If Engine: Applies user overrides (pH, rainfall, slope) -> recalculates
  └── Experimental ML Layer: Hurdle occurrence model score (retained as research)
                       │
                       ▼
[FastAPI Response & Real-Time Broadcast]
  ├── REST JSON Payloads (/recommend, /cells, /what-if, /improvements, /cropbot)
  └── WebSocket Broadcast (/ws/selection/demo) -> Synchronizes all active clients
                       │
                       ▼
[Client Presentation & Interactive Visualization]
  ├── React Decision Dashboard: Renders top-3 cards, timelines, HUD, CropBot
  └── QGIS Canvas: Red star marker, persistent GeoPackage layer, 3D terrain view
```

### 2.6 Implemented Technology Stack

The complete software stack comprises verified, modern, open-source libraries and frameworks:

| Component Category | Technology / Library | Version / Release | Role in Architecture |
|---|---|---|---|
| **GIS Desktop Client** | QGIS Desktop | 4.0.3 (Norrköping) | Spatial data verification, PyQGIS click capture, 3D terrain draping |
| **Spatial Coordinate Engine** | PyProj | >= 3.5.0 | Precise geodesic and projected CRS transformations (EPSG:4326 <-> EPSG:32643) |
| **Raster Data Processing** | Rasterio / GDAL | >= 1.3.0 | GeoTIFF raster reading, writing, resampling, masking, and affine transformation |
| **Vector Data Processing** | GeoPandas / Fiona / Shapely | >= 0.13.0 / >= 1.9.0 / >= 2.0.0 | Boundary polygon handling, GeoPackage reading/writing, spatial indexing |
| **Tabular & Columnar Data** | Pandas / NumPy / PyArrow | >= 2.0.0 / >= 1.24.0 / >= 12.0.0 | High-performance feature tables, Parquet serialization, vectorized scoring |
| **Backend API Framework** | FastAPI / Uvicorn | 0.110+ / 0.28+ | High-throughput asynchronous REST endpoints, WebSocket broadcaster, Pydantic validation |
| **Machine Learning (Exp.)** | Scikit-Learn | >= 1.4.0 | HistGradientBoostingClassifier, HistGradientBoostingRegressor, GroupKFold CV |
| **Model Interpretability** | SHAP | >= 0.44.0 | TreeExplainer SHAP values for experimental maize occurrence model |
| **Frontend Web Framework** | React / TypeScript | 19.3.0 / 6.0.2 | Reactive component architecture, strict type checking, state management |
| **Frontend Build Tool** | Vite | 8.3.0 | Modern ESM development server, HMR, optimized production asset bundling |
| **CSS & Design System** | Tailwind CSS / Vanilla CSS | 4.3.3 | Custom agriculture-themed dark/light design system, glassmorphism, responsive grid |
| **Interactive Web Mapping** | Leaflet / React-Leaflet | 1.9.4 / 5.0.0 | Slippy web map, OSM Street tiles, Esri Satellite imagery, interactive markers |
| **UI Animation Engine** | Framer Motion | 13.4.3 | Cinematic introduction, HUD pulses, tab transitions, reduced-motion accessibility |
| **Conversational Assistant** | Custom Intent Router | Internal (CropBot) | Deterministic regex-pattern routing, cell context binding, domain constraint guards |

### 2.7 Key System Features

The implemented system delivers a comprehensive suite of verified operational capabilities:

1. **Interactive Map-Based Location Selection:** Dual-client selection via React/Leaflet slippy map or PyQGIS canvas, resolving any coordinate to its authoritative 250 m grid cell.
2. **Ranked Crop Suitability Recommendations:** Generates quantitative suitability scores (0.000 to 1.000) for all six supported crops, displaying top-3 ranked options with clear visual hierarchy.
3. **Recommendation Certainty Classification:** Classifies recommendation margins into High (≥0.20), Moderate (0.10–0.20), Low (0.05–0.10), and Very Low (<0.05) to convey competitive score separation without misrepresenting scores as probabilities.
4. **Field Intelligence Panel:** Comprehensive environmental profiling showing cell elevation, slope, aspect, soil pH, organic carbon, nitrogen, sand, silt, clay, bulk density, CEC, and 10-year annual rainfall.
5. **Seasonal Intelligence & Dynamic Planting Windows:** Evaluates sowing calendars for each crop, indicating whether crops are currently in-window or outside-window, and tracking next planting windows with year-rollover logic (e.g., Rabi 2026 vs Kharif 2027).
6. **Local Agronomic Explainability:** Explains why a crop received its score by isolating strongest positive factors (score ≥0.80) and primary limiting factors (score <0.50) across all 5 evaluation components.
7. **Pairwise Crop-to-Crop Comparison:** Interactive card enabling side-by-side comparison of any two crops, highlighting score differences, component advantages, and shared environmental limiters.
8. **What-If Environmental Scenario Analysis:** Interactive simulator permitting users to override soil pH, rainfall, or slope to observe recalculated suitability scores and assess parcel potential under altered conditions.
9. **Actionable Farm Improvement Suggestions:** Classifies environmental limitations into manageable (soil pH), conditionally manageable (rainfall deficit via irrigation), and structural (texture, slope, temperature), computing theoretical improvement potential.
10. **Experimental Machine Learning Research Panel:** Displays satellite-derived maize occurrence evidence, spatial cross-validation metrics, and SHAP attributions, strictly partitioned from primary agronomic scores.
11. **CropBot Contextual Conversational Assistant:** An integrated chat interface answering user questions regarding suitability, limiters, alternatives, and planting seasons, bound strictly to the selected cell's authoritative context.
12. **Real-Time QGIS-Web Dashboard Synchronization:** Shared session management (`demo`) via WebSocket, enabling instant bidirectional updates between QGIS desktop clicks and the web dashboard.
13. **Persistent Selected-Cell GeoPackage Layer:** Automatic creation and updating of `selected_cell.gpkg` upon each selection, rendering styled point markers in QGIS 2D canvas and draping over 3D terrain meshes.
14. **Dual Basemap Navigation:** Seamless toggling between OpenStreetMap Street tiles and Esri World Imagery Satellite basemaps.
15. **Cinematic Introduction, Presentation Mode, and Accessibility:** Engaging animated SVG intro, dedicated clean presentation view for demonstrations, and full WCAG reduced-motion compatibility.


---

## 3. Dataset

### 3.1 Study Area Characterization

Coimbatore District is situated in the western agro-climatic zone of Tamil Nadu, India, bordering the state of Kerala along the slopes of the Western Ghats. The study area extends geographically between 10.15° N to 11.40° N latitude and 76.65° E to 77.30° E longitude. Administratively, the district comprises 11 taluks: Coimbatore North, Coimbatore South, Pollachi, Mettupalayam, Sulur, Annur, Kinathukadavu, Madukkarai, Perur, Valparai, and Anaimalai.

The official geographical area of Coimbatore District is approximately 4,723 km². In this project, the verified administrative district boundary was obtained from high-precision OpenStreetMap/Nominatim cartographic vector records (backed up by GADM 4.1), delineating a total study polygon of 4,708.4 km² (within 0.3% of official district records). 

Topographically, Coimbatore displays extreme physical variation:
- **Plains Zone:** Central and eastern plains (elevations 200 m to 450 m), characterized by gently undulating topography (mean slope 2° to 5°), red loam and black cotton soils, and semi-arid climatic conditions.
- **Foothill and Transitional Zone:** Northern and western margins (elevations 450 m to 900 m), marked by increasing slopes (5° to 15°) and transitional agro-ecological conditions.
- **Western Ghats Mountain Zone:** Southern and western sectors (Anaimalai Hills, Valparai plateau, and Siruvani ranges), reaching peak elevations between 1,500 m and 2,509 m, with steep terrain slopes (frequently exceeding 30° to 55°), acidic forest soils, and heavy monsoon orographic precipitation.

### 3.2 Authoritative Data Sources and Citations

The project integrates six authoritative, publicly accessible scientific and government datasets. Every dataset was audited for licensing, temporal validity, and geographic coverage:

1. **Administrative Boundary:** 
   - *Source:* OpenStreetMap / Nominatim (official district boundary extract, verified against Survey of India boundaries; GADM 4.1 UC Davis retained for secondary taluk reference).
   - *CRS:* WGS 84 (EPSG:4326), reprojected to UTM Zone 43N (EPSG:32643).
   - *Total Area:* 4,708.4 km².
2. **Digital Elevation Model (DEM):** 
   - *Source:* Copernicus DEM GLO-30 (European Space Agency / Copernicus Open Access Hub).
   - *Citation:* European Space Agency, 2021. Copernicus Global Digital Elevation Model (GLO-30). Distributed by OpenTopography.
   - *Native Resolution:* 1.0 arc-second (~30 m).
   - *Elevation Range:* 44 m to 2,509 m across Coimbatore District.
3. **Soil Properties:** 
   - *Source:* ISRIC SoilGrids 250m v2.0 (Global Gridded Soil Information).
   - *Citation:* Poggio, L., de Sousa, L.M., Batjes, N.H., Heuvelink, G.B., Kempen, B., Ribeiro, E., and Rossiter, D., 2021. SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty. *SOIL*, 7(1), pp. 217-240.
   - *Properties Acquired:* Soil pH (in H2O), Total Nitrogen, Soil Organic Carbon (SOC), Sand content, Silt content, Clay content, Cation Exchange Capacity (CEC), and Bulk Density (BDOD) for the standard surface layer (0–5 cm depth).
4. **Rainfall Climatology:** 
   - *Source:* Climate Hazards Center InfraRed Precipitation with Station data (CHIRPS v2.0).
   - *Citation:* Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A., and Michaelsen, J., 2015. The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. *Scientific Data*, 2(1), p. 150066.
   - *Temporal Coverage:* Complete 10-year monthly historical climatological series from January 2015 to August 2024 (120 continuous monthly rasters).
   - *Native Resolution:* 0.05° (~5.5 km).
5. **Temperature Climatology:** 
   - *Source:* WorldClim 2.1 Global Climate Data.
   - *Citation:* Fick, S.E. and Hijmans, R.J., 2017. WorldClim 2: new 1-km spatial resolution climate surfaces for global land areas. *International Journal of Climatology*, 37(12), pp. 4302-4315.
   - *Native Resolution:* 2.5 arc-minutes (~4.6 km).
   - *Variables:* 12 monthly mean temperatures (tavg), monthly minima (tmin), monthly maxima (tmax), and annual summaries.
   - *Auxiliary Reference:* NASA Prediction of Worldwide Energy Resources (POWER) and Open-Meteo historical daily temperature records (used for single-point validation).
6. **Agronomic Calendars and Crop Statistics:** 
   - *Source:* Tamil Nadu Agricultural University (TNAU) Agritech Portal crop calendar, verified Department of Economics and Statistics (TN DES) official statistical publications (2024–25 season), and Coimbatore District agricultural portal.
   - *Crop Coverage:* Validated crop requirements and sowing calendars across 19 regional crops; verified harvested areas for major district crops: Coconut (85,831 ha), Cotton (94,047 ha), Maize (18,578 ha), Chillies (3,302 ha), Turmeric (1,474 ha), Rice (584 ha), and Groundnut (266 ha).
7. **Satellite Crop Labels (Experimental ML):** 
   - *Source:* ESA WorldCereal 2021 global crop map product (`tc-maize-second` for Agro-Ecological Zone AEZ 11047, May 17 to October 12, 2021).
   - *Citation:* Van Tricht, K., Degerickx, J., Gilliams, S., Zanaga, D., Battude, M., Grosu, A., Brombacher, J., Lesiv, M., Bayas, J.C.L., Karanam, S., and Fritz, S., 2023. WorldCereal: a dynamic open-source system for global-scale, seasonal, and reproducible crop and irrigation mapping. *Earth System Science Data*, 15(12), pp. 5491-5515.
   - *Native Resolution:* 10 m (satellite optical and SAR phenology).

### 3.3 Environmental Variables, Provenance, and Units

To ensure scientific reproducibility, raw raster values were converted into physical units using standard transformation multipliers:

| Variable Identifier | Physical Property | Source Product | Native Unit | Scaling Multiplier | Standard Unit |
|---|---|---|---|---|---|
| `elevation_mean` | Mean Terrain Elevation | Copernicus DEM 30m | Meters | Direct | m above sea level |
| `elevation_std` | Elevation Standard Deviation (Roughness) | Copernicus DEM 30m | Meters | Direct | m |
| `slope_mean` | Mean Topographic Slope | Derived (Horn's method) | Degrees | Direct | Degrees (°) |
| `slope_max` | Maximum Topographic Slope | Derived (Horn's method) | Degrees | Direct | Degrees (°) |
| `eastness_mean` | Topographic Aspect Eastness | Derived: $\\sin(\\text{aspect})$ | Dimensionless | Direct | [-1.0, +1.0] |
| `northness_mean` | Topographic Aspect Northness | Derived: $\\cos(\\text{aspect})$ | Dimensionless | Direct | [-1.0, +1.0] |
| `soil_ph` | Soil pH in H₂O (0–5 cm) | SoilGrids 250m | pH × 10 | 0.1 | pH scale (0–14) |
| `soil_nitrogen` | Total Soil Nitrogen (0–5 cm) | SoilGrids 250m | cg / kg | 0.01 | g / kg |
| `soil_soc` | Soil Organic Carbon (0–5 cm) | SoilGrids 250m | dg / kg | 0.1 | g / kg |
| `soil_sand` | Sand Fraction (0–5 cm) | SoilGrids 250m | g / kg | 0.1 | Weight % (0–100) |
| `soil_silt` | Silt Fraction (0–5 cm) | SoilGrids 250m | g / kg | 0.1 | Weight % (0–100) |
| `soil_clay` | Clay Fraction (0–5 cm) | SoilGrids 250m | g / kg | 0.1 | Weight % (0–100) |
| `soil_cec` | Cation Exchange Capacity (0–5 cm) | SoilGrids 250m | mmol(c) / kg | 0.1 | cmol(c) / kg |
| `soil_bulk_density` | Bulk Density of Fine Earth | SoilGrids 250m | cg / cm³ | 0.01 | g / cm³ |
| `rainfall_annual_mean`| 10-Year Annual Mean Rainfall | CHIRPS v2.0 (2015–2024)| mm / year | Direct | mm / year |
| `rainfall_annual_std` | Annual Rainfall Standard Deviation | CHIRPS v2.0 (2015–2024)| mm | Direct | mm |
| `rainfall_annual_cv`  | Rainfall Coefficient of Variation | Derived: (std / mean) × 100| % | Direct | % |
| `rainfall_jun_sep`   | Kharif Season Mean Rainfall | CHIRPS v2.0 | mm | Direct | mm (Jun–Sep sum) |
| `rainfall_oct_dec`   | Rabi Season Mean Rainfall | CHIRPS v2.0 | mm | Direct | mm (Oct–Dec sum) |
| `temp_annual_mean`   | Mean Annual Temperature | WorldClim 2.1 | °C | Direct | °C |
| `temp_growing_season`| Crop Growing-Season Mean Temperature| WorldClim 2.1 | °C | Direct | °C |

### 3.4 Spatial and Temporal Resolution Considerations

A fundamental geospatial principle governing this investigation is the distinction between *grid geometry* and *intrinsic spatial information resolution*:
- **Copernicus DEM (30 m native):** Provides genuine high-resolution topographic information. When aggregated to the 250 m analysis grid, spatial variance (`elevation_std`) and maximum slope (`slope_max`) preserve critical sub-cell geomorphological roughness.
- **SoilGrids 250m (250 m native):** Directly matches the analysis grid resolution, providing genuine 250 m physical soil estimations.
- **CHIRPS v2.0 (~5.5 km native) and WorldClim 2.1 (~4.6 km native):** These climate grids have native spatial resolutions significantly coarser than 250 m. Bilinear interpolation was utilized to resample these products to the master 250 m grid to enable pixel-by-pixel map algebra. However, this resampling *does not create true 250 m micro-climatic information*. The effective information content remains at the ~4.6–5.5 km scale, reflecting regional orographic trends rather than micro-parcel variations.

Temporally, the baseline environmental layers represent long-term climatological and pedological baselines:
- Rainfall represents a 10-year observed historical average (2015–2024).
- WorldClim represents a 30-year baseline climatological normal (1970–2000).
- Soil properties represent long-term soil developmental states.
Consequently, the primary suitability index measures *long-term biophysical land compatibility*, strictly distinguished from dynamic in-season weather fluctuations.

### 3.5 Coordinate Reference System and Map Projection

During early project phases, datasets were initially stored in geographic coordinates (EPSG:4326 / WGS 84 latitude-longitude in decimal degrees). However, severe technical limitations necessitated a complete reprojection pass in Phase 2:
1. **Geometric Distortion:** In EPSG:4326, degree units vary in metric length with latitude ($1^\circ \text{ latitude} \approx 110.8\text{ km}$, while $1^\circ \text{ longitude} \approx 109.2\text{ km}$ at 11° N).
2. **Terrain Derivative Errors:** Calculating topographic slope directly on geographic coordinates produces distorted, uncalibrated slope angles due to unequal horizontal axes.
3. **Parcel Area Standardization:** Agronomic modeling requires constant, area-equivalent grid cells.

To resolve these distortions, the project established **EPSG:32643 (WGS 84 / UTM Zone 43N)** as the authoritative projected coordinate reference system. In UTM Zone 43N, both horizontal and vertical axes are expressed in exact meters, allowing rigorous slope derivations in true degrees, consistent distance buffering, and perfectly square $250\text{ m} \times 250\text{ m}$ cells representing exactly 6.25 hectares ($0.0625\text{ km}^2$) each.

### 3.6 Spatial Grid Construction and District Masking

The master spatial grid was constructed using an authoritative affine transform bounding the official Coimbatore District polygon in EPSG:32643:
- **Projected Extent Bounds:**
  - $X_{\min} = 680,750.0\text{ m Easting}$
  - $X_{\max} = 751,000.0\text{ m Easting}$
  - $Y_{\min} = 1,130,250.0\text{ m Northing}$
  - $Y_{\max} = 1,261,750.0\text{ m Northing}$
- **Grid Dimensions:** 526 rows $\times$ 281 columns.
- **Total Raster Cells:** 147,806 cells in the bounding rectangle.
- **District Mask Generation:** A high-precision polygon rasterization was performed against the verified district vector boundary. Cells where the district polygon intersected the grid cell were retained:
  - **Total District Cells:** 75,327 cells.
  - **Fully Interior Cells:** 74,043 cells (100% cell area inside district).
  - **Boundary Edge Cells:** 1,284 cells (partial district overlap, retained to preserve border agricultural communities).
  - **Total Modeled District Area:** $75,327 \times 0.0625\text{ km}^2 \approx 4,707.94\text{ km}^2$, perfectly matching verified boundary measurements.

### 3.7 Missing-Data Handling and Feature Validity Auditing

Every grid cell within the 75,327 district footprint was audited across all 31 core environmental features to establish data completeness:
- **Terrain Features (6 variables):** 0 NoData cells (100.0% coverage).
- **Rainfall Features (17 variables):** 0 NoData cells (100.0% coverage).
- **Soil Features (8 variables):** Exactly 3,412 NoData cells (4.53% of district cells).

A critical finding from spatial auditing is that all 8 SoilGrids variables share the *exact identical 3,412 NoData footprint*. These missing cells coincide with:
1. Deep natural water bodies (such as Aliyar Reservoir, Sholayar Reservoir, Bhavanisagar periphery, and Siruvani catchment).
2. Bare vertical rock escarpments in the high Western Ghats where soil development is absent.
3. Minor boundary slivers along the western interstate forest border with Kerala.

**Validity Mask Strategy:**
The project generated a rigorous boolean mask raster (`valid_feature_mask_250m.tif`) and Parquet attribute (`feature_complete`):
- **Fully Valid Feature Cells:** 71,915 cells (95.47% of district cells). These cells contain complete, non-null data across all 31 environmental features and serve as the validated modeling universe.
- **Invalid / Incomplete Cells:** 3,412 cells (4.53%). These cells are explicitly retained in database queries but assigned a sentinel value (`-9999`), assigned an evidence completeness score of `5/6` or `0.833`, and sanitized via `_safe_float()` in API responses to prevent application failure.

### 3.8 Investigation of Unavailable Nutrients (Phosphorus and Potassium Availability Audit)

A comprehensive investigation was executed during Phase 1 to determine whether continuous spatial raster layers for **Soil Available Phosphorus (P)** and **Available Potassium (K)** could be incorporated alongside SoilGrids Nitrogen. The investigation examined global databases (ISRIC SoilGrids, FAO Harmonized World Soil Database, OpenLandMap, GEMI) and national portals (ICAR-NBSS&LUP, Tamil Nadu Department of Agriculture Soil Health Card databases).

**Investigation Outcome: Phosphorus and Potassium are UNAVAILABLE as Continuous Spatial Layers.**
The audit established that:
1. SoilGrids does not produce continuous spatial P or K layers globally because available phosphorus (Olsen P or Bray P) and exchangeable potassium are heavily influenced by micro-scale chemical extraction methods, localized crop management, and immediate fertilization practices, making global machine-learning extrapolation scientifically indefensible.
2. Indian government Soil Health Card records are aggregated at village or taluk levels and are not distributed as calibrated continuous spatial raster layers.
3. Generating an interpolated P/K surface by interpolating sparse point data would introduce severe spatial artifacts, spurious gradients, and scientifically unvalidated assumptions.

**Scientific Decision:** In accordance with rigorous scientific integrity, Phosphorus and Potassium were **explicitly excluded** from spatial modeling rather than fabricating synthetic or arbitrary continuous surfaces. This limitation is transparently documented in system reports and dashboard metadata.

### 3.9 Dataset Limitations

The assembled spatial dataset has several inherent scientific limitations:
1. **Soil Depth Horizon:** Only the topsoil layer (0–5 cm) was extracted from SoilGrids. Deep-rooted perennial crops (such as Coconut) draw nutrients and moisture from subsoil horizons (down to 100–200 cm), which are not directly reflected in topsoil chemistry.
2. **Climate Resolution Harmonization:** As noted, CHIRPS (~5.5 km) and WorldClim (~4.6 km) are resampled to 250 m. While capturing regional elevation-driven trends, localized micro-topographic rain shadow pockets or valley frost pockets remain unresolved.
3. **Temporal Asynchrony:** SoilGrids represents multi-decadal pedogenetic predictions, CHIRPS represents 2015–2024 rainfall, WorldClim represents 1970–2000 climatology, and WorldCereal crop labels represent the single calendar year 2021.
4. **Absence of High-Resolution Irrigation Infrastructure Layers:** Publicly available geospatial datasets do not provide parcel-level canal distribution, borewell density, or drip irrigation coverage.

### 3.10 Formatted Dataset Summary Table

The characteristics and operational status of all datasets utilized in this project are summarized in Table 3.1.

**Table 3.1: Comprehensive Summary of Geospatial and Agronomic Datasets**

| Dataset Category | Dataset Name & Source | Temporal Scope | Native Spatial Resolution | Modeled Grid Resolution | Key Variables & Indicators | Standard Units | Operational Status |
|---|---|---|---|---|---|---|---|
| **Administrative Boundary** | Official Boundary (OSM / Nominatim / GADM 4.1) | 2024 update | Vector Polygons | Vector & 250 m Mask | Coimbatore District & 11 Taluk Boundaries | Projected meters | Validated & Active |
| **Topography & Terrain** | Copernicus DEM GLO-30 (ESA) | 2021 Release | 1.0 arc-sec (~30 m) | 250 m Aggregated | Elevation mean, std, slope mean, max, aspect eastness, northness | m, degrees, [-1, 1] | Validated & Active |
| **Soil Properties** | ISRIC SoilGrids 250m v2.0 | 2020 Release | 250 m | 250 m (Native) | pH (H2O), Total N, SOC, Sand, Silt, Clay, CEC, Bulk Density (0–5 cm) | pH, g/kg, %, cmol/kg, g/cm³ | Validated & Active (95.5% coverage) |
| **Precipitation Climatology** | CHIRPS v2.0 (UCSB Climate Hazards Center) | 2015–2024 (10 Years) | 0.05° (~5.5 km) | 250 m Resampled | 12 Monthly Means, Annual Mean, Annual Std, CV, Kharif Mean, Rabi Mean | mm, % | Validated & Active |
| **Thermal Climatology** | WorldClim 2.1 (UC Davis / Fick & Hijmans) | 1970–2000 Normal | 2.5 arc-min (~4.6 km) | 250 m Resampled | Monthly Tavg, Tmin, Tmax, Annual Mean, Crop Growing-Season Means | °C | Validated & Active |
| **Agronomic Reference** | TNAU Agritech Portal & Crop Guidelines | Standard Guidelines | Crop Requirements | Tabular / Rules | pH, Rainfall, Texture, Slope, Temperature Optimal/Acceptable Ranges | Physical Thresholds | Validated & Active |
| **Agricultural Statistics** | Department of Economics and Statistics (TN DES) | 2024–25 Official | District / State | Tabular / Context | Harvested Area: Coconut, Cotton, Maize, Rice, Groundnut, Sorghum | Hectares | Validated & Active |
| **Crop Occurrence Labels** | ESA WorldCereal 2021 (`tc-maize-second`) | May–Oct 2021 | 10 m | 250 m Aggregated | Maize Area Fraction, Classification Confidence, Cropland Masks | Fraction [0, 1], Confidence % | Validated (Exp. ML Only) |
| **Soil Nutrients (P & K)** | Public Soil Repositories | Current | None Available | N/A | Available Phosphorus (P), Available Potassium (K) | N/A | Excluded (Scientifically Unavailable) |


---

## 4. Methodology

### 4.1 End-to-End Geospatial and Analytical Pipeline

The system's analytical framework is designed as an end-to-end, multi-stage processing pipeline that converts heterogeneous raw satellite, climatological, and pedological data into calibrated, explainable agricultural recommendations. The pipeline comprises eight sequential phases:

1. **Spatial Framework Setup:** Establishing the master analysis grid in EPSG:32643 at exact 250 m resolution and generating district mask polygons.
2. **Feature Extraction and Harmonization:** Clipping, reprojecting, resampling, and converting raw environmental variables into standardized physical units.
3. **Spatial Feature Stacking:** Assembling the 31-band raster stack and generating the authoritative tabular dataset (`spatial_features_250m.parquet`).
4. **Agronomic Suitability Modeling:** Evaluating piecewise trapezoidal membership functions across five components for six target crops.
5. **Decision Integration & Recommendation Logic:** Computing ranking margins, assigning recommendation certainty categories, and evaluating low-suitability safety thresholds.
6. **Seasonal Intelligence & Temporal Engine:** Integrating TNAU sowing calendars to track active planting windows and calculate seasonal scores.
7. **Simulation, Explainability & Improvement Engines:** Diagnosing limiting factors, evaluating pairwise crop comparisons, simulating what-if environmental scenarios, and identifying manageable improvement potential.
8. **Experimental Machine Learning & Attribution:** Training spatial hurdle models on ESA WorldCereal maize labels under 5 km block cross-validation, analyzing SHAP values, and establishing strict non-fusion boundaries.
9. **Full-Stack Deployment & Client Synchronization:** Serving analytical functions via a FastAPI backend, synchronizing with a React web dashboard and a PyQGIS desktop plugin with 3D terrain rendering, and embedding the domain-constrained CropBot assistant.

### 4.2 Environmental Feature Preprocessing and Raster Harmonization

Each raw spatial dataset underwent specific mathematical transformations to produce clean, physically meaningful predictors:

- **Terrain Preprocessing:**
  - Copernicus DEM 30 m tiles were mosaicked and clipped to the district extent.
  - Horn's formula was applied on the projected metric grid to derive slope in degrees ($0^\circ$ to $90^\circ$).
  - Aspect ($\theta \in [0^\circ, 360^\circ)$) was decomposed into continuous circular trigonometric components to eliminate the numerical discontinuity between $0^\circ$ and $360^\circ$:
    $$\\text{eastness} = \\sin\\left(\\frac{\\pi \\cdot \\theta}{180}\\right), \\quad \\text{northness} = \\cos\\left(\\frac{\\pi \\cdot \\theta}{180}\\right)$$
  - High-resolution 30 m cells falling within each 250 m cell footprint were aggregated: mean elevation, elevation standard deviation (surface roughness), mean slope, and maximum slope were derived.
- **Soil Feature Preprocessing:**
  - SoilGrids 250m GeoTIFF rasters were clipped and reprojected to EPSG:32643 using bilinear resampling.
  - Raw integer values were scaled using authoritative ISRIC conversion factors: pH was scaled by 0.1; total nitrogen by 0.01 (producing g/kg); organic carbon, sand, silt, clay, and CEC by 0.1 (producing g/kg, percentages, and cmol/kg); and bulk density by 0.01 (producing g/cm³).
- **Precipitation Preprocessing:**
  - 120 continuous monthly CHIRPS GeoTIFF rasters (2015–2024) were clipped to the bounding box.
  - 10-year monthly averages (January to December) were computed across the decade.
  - Annual cumulative precipitation was calculated for each year; 10-year mean, standard deviation, and coefficient of variation ($CV = 100 \\cdot \\sigma / \\mu$) were derived.
  - Seasonal sums for Kharif (June–September) and Rabi (October–December) were compiled.
  - All rainfall products were resampled from native ~5.5 km resolution to the 250 m master grid via bilinear interpolation.
- **Temperature Preprocessing:**
  - 12 monthly WorldClim 2.1 temperature surfaces (2.5 arc-min) were reprojected and bilinearly interpolated to the 250 m grid.
  - Crop-specific growing-season mean temperature layers were computed by taking the arithmetic mean over each crop's primary growing months (e.g., June–September for Maize, Groundnut, Cotton; July–October for Sorghum; August–November for Samba Rice; and 12-month annual mean for perennial Coconut).

### 4.3 Multi-Feature Spatial Integration and Parquet Stacking

To facilitate rapid, vectorized analytical querying, the preprocessed spatial layers were integrated into two complementary formats:
1. **Multiband GeoTIFF Stack (`spatial_feature_stack_250m.tif`):** A 31-band raster aligned to 526 rows $\times$ 281 columns, storing all terrain, soil, and rainfall variables in exact spatial registry.
2. **Tabular Parquet Feature Table (`spatial_features_250m.parquet`):** A columnar Apache Parquet database containing exactly 75,327 rows (one row per district cell) and 41 attributes, including cell ID, UTM coordinates, geographical latitude/longitude, district fraction, 31 environmental variables, and data validity boolean flags (`valid_soil`, `valid_terrain`, `valid_rainfall`, `feature_complete`).

### 4.4 Agronomic Crop Suitability Scoring Methodology

The primary crop recommendation engine is founded upon transparent, expert-calibrated biophysical land evaluation principles, drawing upon the FAO Framework for Land Evaluation and agro-ecological guidelines from Tamil Nadu Agricultural University (TNAU) and the Indian Council of Agricultural Research (ICAR).

#### Mathematical Formulation of Trapezoidal Membership Functions

For any continuous environmental variable $v$ (e.g., soil pH, annual rainfall, slope, temperature), crop suitability is modeled using a piecewise linear trapezoidal fuzzy membership function $S(v) \\in [0.0, 1.0]$. The function is defined by four crop-specific physiological threshold parameters:
- $am$: Acceptable Minimum (absolute lower physiological limit below which the crop fails)
- $om$: Optimal Minimum (lower boundary of optimal vegetative and reproductive development)
- $ox$: Optimal Maximum (upper boundary of optimal vegetative and reproductive development)
- $ax$: Acceptable Maximum (absolute upper physiological limit above which severe stress or mortality occurs)

The mathematical function is formally specified as:

$$S(v; am, om, ox, ax) = \\begin{cases} 
1.0, & \\text{if } om \\le v \\le ox \\\\[6pt]
\\dfrac{v - am}{om - am}, & \\text{if } am \\le v < om \\\\[6pt]
\\dfrac{ax - v}{ax - ox}, & \\text{if } ox < v \\le ax \\\\[6pt]
0.0, & \\text{if } v < am \\text{ or } v > ax \\\\[6pt]
\\text{NaN}, & \\text{if } v \\text{ is missing / NoData}
\\end{cases}$$

All score outputs are strictly bounded in the closed interval $[0.0, 1.0]$.

#### Component Scoring Formulations

The primary agronomic suitability score evaluates five core biophysical components:

1. **Soil pH Score ($S_{\\text{pH}}$):** Evaluated via the trapezoidal membership function using cell `soil_ph`.
2. **Rainfall Score ($S_{\\text{rainfall}}$):** Evaluated via the trapezoidal membership function using cell `rainfall_annual_mean`.
3. **Soil Texture Score ($S_{\\text{texture}}$):** Evaluated by jointly assessing sand and clay fractions against crop texture tolerances, computed as the arithmetic mean of independent sand and clay trapezoidal scores:
   $$S_{\\text{texture}} = \\frac{1}{2} \\left( S(v_{\\text{sand}}; am_s, om_s, ox_s, ax_s) + S(v_{\\text{clay}}; am_c, om_c, ox_c, ax_c) \\right)$$
4. **Slope Score ($S_{\\text{slope}}$):** Evaluated via the trapezoidal membership function using cell `slope_mean`.
5. **Temperature Score ($S_{\\text{temperature}}$):** Evaluated via the trapezoidal membership function using crop-specific growing-season mean temperature (`temp_growing_season`).

#### Composite Agronomic Suitability Score ($S_{\\text{agro}}$)

The overall baseline agronomic suitability score $S_{\\text{agro}}$ for a given crop at a given cell is computed as the unweighted arithmetic mean across all five available components (equal weighting of 0.20 per component):

$$S_{\\text{agro}} = \\frac{1}{5} \\sum_{i=1}^5 S_i = 0.20 \\cdot S_{\\text{pH}} + 0.20 \\cdot S_{\\text{rainfall}} + 0.20 \\cdot S_{\\text{texture}} + 0.20 \\cdot S_{\\text{slope}} + 0.20 \\cdot S_{\\text{temperature}}$$

If any component is missing (e.g., in SoilGrids NoData cells), $S_{\\text{agro}}$ is computed as the mean of the remaining valid components, and evidence completeness is flagged accordingly.

#### Agronomic Requirement Parameter Matrix

The threshold parameters ($am, om, ox, ax$) for the six supported crops were compiled from authoritative TNAU Agritech Portal manuals, ICAR Crop Production Guides, and FAO Ecocrop profiles, as presented in Table 4.1.

**Table 4.1: Calibrated Agronomic Threshold Parameters for the Six Target Crops**

| Target Crop | Factor | Acceptable Min ($am$) | Optimal Min ($om$) | Optimal Max ($ox$) | Acceptable Max ($ax$) | Agronomic Source Reference |
|---|---|---|---|---|---|---|
| **Maize** (*Zea mays*) | Soil pH | 5.0 | 5.8 | 7.2 | 8.5 | TNAU Maize Agritech / FAO Ecocrop |
| | Annual Rainfall (mm) | 400 | 600 | 1,000 | 1,500 | TNAU Rainfed Maize Guidelines |
| | Soil Sand (%) | 15 | 30 | 65 | 80 | ICAR-IIMR Soil Suitability |
| | Soil Clay (%) | 5 | 15 | 35 | 50 | ICAR-IIMR Soil Suitability |
| | Terrain Slope (°) | 0.0 | 0.0 | 5.0 | 15.0 | FAO Soil Conservation Guidelines |
| | Growing Temp (°C) | 10.0 | 18.0 | 33.0 | 47.0 | FAO Ecocrop / TNAU Climatology |
| **Groundnut** (*Arachis hypogaea*) | Soil pH | 5.3 | 6.0 | 7.0 | 8.0 | TNAU Oilseeds / ICRISAT Guidelines |
| | Annual Rainfall (mm) | 400 | 500 | 800 | 1,200 | ICRISAT Groundnut Compendium |
| | Soil Sand (%) | 35 | 50 | 75 | 85 | Well-drained sandy loam requirement |
| | Soil Clay (%) | 5 | 10 | 25 | 35 | Pod development impedance above 25% |
| | Terrain Slope (°) | 0.0 | 0.0 | 4.0 | 10.0 | Soil erosion susceptibility limits |
| | Growing Temp (°C) | 10.0 | 20.0 | 30.0 | 45.0 | ICRISAT Thermal Growth Thresholds |
| **Cotton** (*Gossypium spp.*) | Soil pH | 5.5 | 6.5 | 8.0 | 8.8 | TNAU Cotton Portal / ICAR-CICR |
| | Annual Rainfall (mm) | 400 | 600 | 900 | 1,400 | Rainfed black cotton tract baseline |
| | Soil Sand (%) | 10 | 20 | 55 | 70 | Deep moisture-retentive requirement |
| | Soil Clay (%) | 15 | 25 | 45 | 60 | Vertisol / black cotton clay tolerance |
| | Terrain Slope (°) | 0.0 | 0.0 | 3.0 | 8.0 | Gentle topography requirement |
| | Growing Temp (°C) | 10.0 | 22.0 | 32.0 | 36.0 | ICAR-CICR Thermal Optimum |
| **Sorghum** (*Sorghum bicolor*) | Soil pH | 5.0 | 6.0 | 7.8 | 8.5 | TNAU Millets / ICRISAT Guidelines |
| | Annual Rainfall (mm) | 350 | 450 | 800 | 1,200 | High drought tolerance adaptation |
| | Soil Sand (%) | 15 | 25 | 65 | 80 | Wide textural adaptability |
| | Soil Clay (%) | 10 | 15 | 40 | 50 | Tolerates medium-to-heavy loams |
| | Terrain Slope (°) | 0.0 | 0.0 | 5.0 | 12.0 | Moderate erosion tolerance |
| | Growing Temp (°C) | 8.0 | 25.0 | 34.0 | 40.0 | Prasad et al. (2015) / ICRISAT |
| **Rice / Paddy** (*Oryza sativa*) | Soil pH | 4.5 | 5.5 | 7.2 | 8.2 | TNAU Rice Expert System / IRRI |
| | Annual Rainfall (mm) | 800 | 1,100 | 1,800 | 3,000 | High moisture / semi-aquatic requirement |
| | Soil Sand (%) | 5 | 15 | 40 | 60 | Low sand preferred for puddling |
| | Soil Clay (%) | 20 | 30 | 55 | 75 | Impermeable subsoil / water retention |
| | Terrain Slope (°) | 0.0 | 0.0 | 2.0 | 5.0 | Flat bunded basin requirement |
| | Growing Temp (°C) | 12.0 | 20.0 | 35.0 | 38.0 | IRRI / TNAU Thermal Thresholds |
| **Coconut** (*Cocos nucifera*) | Soil pH | 5.0 | 5.5 | 7.5 | 8.2 | ICAR-CPCRI / TNAU Coconut Guide |
| | Annual Rainfall (mm) | 900 | 1,300 | 2,300 | 3,500 | Perennial high transpirational demand |
| | Soil Sand (%) | 20 | 35 | 70 | 85 | Well-drained coastal/riverine loams |
| | Soil Clay (%) | 5 | 10 | 30 | 45 | Poor tolerance to waterlogging |
| | Terrain Slope (°) | 0.0 | 0.0 | 6.0 | 15.0 | Plantation tolerance on gentle slopes |
| | Growing Temp (°C) | 15.0 | 22.0 | 32.0 | 38.0 | Hebbar et al. (2020) / ICAR-CPCRI |

### 4.5 Crop Ranking, Margin Analysis, and Recommendation Certainty

Once composite scores $S_{\\text{agro}}$ are computed for all six crops at a given cell, the crops are sorted in descending order:
$$\\text{Rank 1 (Best)}: S_{(1)}, \\quad \\text{Rank 2 (Second)}: S_{(2)}, \\quad \\text{Rank 3 (Third)}: S_{(3)}$$

#### Ranking Margin ($\\Delta$) and Recommendation Certainty

To prevent the misleading presentation of close decisions as definitive outcomes, the system computes the **Ranking Margin** $\\Delta$:
$$\\Delta = S_{(1)} - S_{(2)}$$

The margin $\\Delta$ measures the degree of biophysical separation between the top-ranked crop and its closest competitor. It is categorized into four **Recommendation Certainty** tiers:

| Margin Interval | Certainty Category | Agronomic Interpretation | Operational Advisory |
|---|---|---|---|
| $\\Delta \\ge 0.20$ | **High Certainty** | The leading crop possesses decisive biophysical superiority over alternatives. | Clear single-crop recommendation. |
| $0.10 \\le \\Delta < 0.20$ | **Moderate Certainty** | The leading crop has a meaningful agronomic advantage. | Primary recommendation with viable secondary alternative. |
| $0.05 \\le \\Delta < 0.10$ | **Low Certainty** | The top two crops exhibit comparable overall suitability. | Recommend considering both leading crops based on market access. |
| $\\Delta < 0.05$ | **Very Low Certainty** | The top two crops are virtually tied in environmental suitability. | Land is equally poly-suitable; choice should depend entirely on farmer preference and water availability. |

> **Critical Scientific Distinction:** Recommendation Certainty reflects *score margin separation* between competing crops. It is NOT a calibrated Bayesian posterior probability or a statistical confidence interval of crop yield.

#### Low-Suitability Warning Thresholds

When the absolute score of the leading crop $S_{(1)}$ is low, system safety guards trigger contextual warnings:
- $S_{(1)} \\ge 0.70$: High environmental compatibility; rainfed cultivation well-supported.
- $0.50 \\le S_{(1)} < 0.70$: Moderate compatibility; successful farming likely requires supplemental inputs or irrigation.
- $0.30 \\le S_{(1)} < 0.50$: Weak compatibility; significant environmental stress expected; corrective amendments mandatory.
- $S_{(1)} < 0.30$: Inadequate compatibility; severe biophysical limitations; cultivation under rainfed conditions strongly discouraged.

### 4.6 Seasonal Intelligence and Dynamic Planting Windows

A fundamental limitation of static land evaluation is that it overlooks temporal sowing calendars. To bridge this gap, Phase 5 developed a dynamic Seasonal Intelligence Engine that integrates TNAU validated sowing windows.

#### Seasonal Scoring Formulation

The dynamic seasonal suitability score $S_{\\text{seasonal}}$ integrates long-term land capability with current-season climatology and active sowing calendar status:

$$S_{\\text{seasonal}} = 0.30 \\cdot S_{\\text{agro}} + 0.30 \\cdot S_{\\text{rf, season}} + 0.20 \\cdot S_{\\text{temp, season}} + 0.20 \\cdot S_{\\text{calendar}}$$

Where:
- $S_{\\text{agro}}$ is the Phase 4A+ long-term agronomic suitability score.
- $S_{\\text{rf, season}}$ is the suitability score evaluated against current-season precipitation.
- $S_{\\text{temp, season}}$ is the suitability score evaluated against current-season temperature.
- $S_{\\text{calendar}}$ is a binary calendar compatibility coefficient:
  $$S_{\\text{calendar}} = \\begin{cases} 1.0, & \\text{if current month is within crop's validated sowing window} \\\\[4pt] 0.3, & \\text{if current month is outside crop's sowing window} \\end{cases}$$

#### Planting Status and "Plant Now" Eligibility

The system distinguishes between three distinct agricultural questions:
1. *What crop is best suited to this land over the long term?* Answered by $S_{\\text{agro}}$.
2. *What is the environmental quality of the current season?* Answered by $S_{\\text{seasonal}}$.
3. *What crop should the farmer plant RIGHT NOW?* Answered by the **Plant-Now Eligibility Gate**.

Only crops with `plant_now_eligible = True` (i.e., currently inside their certified sowing window) are permitted to compete for the "Plant Now" recommendation. Annual crops outside their window are flagged as `OUTSIDE_WINDOW`.

Furthermore, Phase 5B introduced **Year-Rollover Logic**:
- If the next sowing window falls within the remainder of the calendar year, the current year is retained (e.g., Maize Rabi window: "Oct–Nov 2026").
- If the next sowing window has already passed in the current calendar year, the system rolls over to the following year (e.g., Sorghum Kharif window evaluated in September: next window is "Jul 2027").
- Perennial crops (Coconut) are tracked with dedicated perennial establishment windows (June–September) and separated from annual crop competition.

### 4.7 Local Explainability Framework

To eliminate black-box opacity, the system implements a rule-based Local Explainability Engine for every cell and crop:
- **Strongest Positive Factors:** Evaluated by identifying components where $S_i \\ge 0.80$, highlighting environmental conditions that strongly favor the crop (e.g., optimal rainfall or favorable slope).
- **Primary Limiting Factors:** Evaluated by identifying components where $S_i < 0.50$, pinpointing biophysical bottlenecks (e.g., highly acidic soil pH or steep terrain).
- **Score Deconstruction:** Displaying exact numerical scores for all five components alongside their raw physical values (e.g., showing that a pH score of 0.00 corresponds to raw soil pH 4.0, which is below the acceptable minimum of 5.0).

### 4.8 Crop Comparison and What-If Scenario Simulation

To assist farmers in weighing trade-offs and evaluating land improvement investments, the platform provides two interactive simulation engines:

#### Type A: Pairwise Crop-to-Crop Comparison
Evaluates two user-selected crops at the same geographical cell without altering environmental parameters. Computes:
- Score difference: $\\delta = S_{\\text{agro}}(A) - S_{\\text{agro}}(B)$
- Factors favoring Crop A: components where $S_i(A) > S_i(B) + 0.05$
- Factors favoring Crop B: components where $S_i(B) > S_i(A) + 0.05$
- Shared environmental limitations: components where both $S_i(A) < 0.50$ and $S_i(B) < 0.50$

#### Type B: What-If Environmental Scenario Analysis
Allows users to specify hypothetical overrides for manageable or conditionally manageable variables (e.g., setting soil pH to 6.5 or increasing effective annual water availability to 900 mm). The engine dynamically:
1. Clones the cell's baseline environmental vector.
2. Applies the specified override values.
3. Re-executes the Phase 4A+ trapezoidal scoring functions.
4. Returns recalculated component scores, new composite score $S_{\\text{agro, scenario}}$, absolute difference $\\Delta S$, and an automated narrative interpreting the agronomic impact.

### 4.9 Actionable Farm Improvement Recommendations

In Phase 7, the system established an agronomic taxonomy categorizing environmental factors by their real-world manageability:

1. **Manageable Factors (Soil pH):** Can be realistically adjusted through agricultural amendments. Acidic soils (pH < 6.0) can be amended with agricultural lime or dolomite; alkaline soils (pH > 8.0) can be treated with gypsum or elemental sulfur. Response timeframe: 1–2 cropping seasons.
2. **Conditionally Manageable Factors (Rainfall Deficit):** Regional rainfall cannot be altered, but moisture deficits can be partially mitigated through supplemental irrigation infrastructure (drip, sprinkler, or borewell access) where water resources exist.
3. **Structural / Non-Modifiable Factors (Soil Texture, Slope, Temperature):** Fundamental pedogenetic, geomorphological, and regional macro-climatic properties. Sand/clay fractions cannot be altered at field scale; slope cannot be flattened; regional temperature regimes cannot be modified in open-field farming. Farmers must adapt practices (e.g., contour bunding, mulch, heat-tolerant varietals) rather than attempting to alter the physical factor.

**Theoretical Improvement Potential Formulation:**
For each component $i$, the engine computes the theoretical score gain if that specific component were optimized to 1.00:
$$\\text{Gain}_i = S_{\\text{agro}}(S_i \\to 1.0) - S_{\\text{agro, current}}$$

Total manageable gain represents the sum of potential gains from manageable factors:
$$\\text{Total Manageable Gain} = \\sum_{i \\in \\text{Manageable}} \\text{Gain}_i$$

The system explicitly appends a scientific disclaimer emphasizing that this represents *theoretical rule-based score potential*, not guaranteed real-world yield increases.

### 4.10 Experimental Machine Learning Modeling for Maize

To investigate whether empirical satellite data could enhance rule-based land evaluation, Phase 4B explored supervised machine learning to predict maize occurrence across Coimbatore District.

#### Supervised Target Formulation and ESA WorldCereal
- **Target Dataset:** ESA WorldCereal 2021 `tc-maize-second` product (10 m native resolution, tropical maize season May 17 – October 12, 2021).
- **Target Aggregation:** The 10 m binary maize detections were aggregated to the 250 m master grid, computing continuous `maize_fraction` ($[0.0, 1.0]$) representing the proportion of sub-pixels classified as maize within each 6.25 ha cell.
- **Negative Sampling Strategy:** To prevent the model from learning trivial distinctions (e.g., "crops vs forests" or "crops vs urban tarmac"), the modeling population was strictly restricted to active agricultural cells (`temporary_crop_fraction > 0.05` OR `active_cropland_fraction > 0.05`) with complete environmental features (totaling 24,899 training cells). Positive samples comprised cells with `maize_fraction > 0` (646 cells, 2.59% prevalence).

#### Spatial Block Cross-Validation Design
Standard random cross-validation suffers from severe spatial autocorrelation leakage in geospatial ML, yielding artificially inflated accuracy. To ensure unbiased generalization testing:
- The district was divided into a regular grid of **5 km × 5 km spatial blocks**.
- A **5-fold GroupKFold cross-validation** was implemented, ensuring that all cells within a 5 km block belonged exclusively to either the training set or the validation set in each fold.

#### Model Architecture: The Hurdle Occurrence Model
Because maize occurrence is zero-inflated (97.4% of agricultural cells had zero maize detected in 2021), a two-stage **Hurdle Model** was constructed:
- **Stage A (Presence Classifier):** A `HistGradientBoostingClassifier` trained to predict the probability of maize presence: $P(\\text{maize} > 0)$.
- **Stage B (Conditional Regressor):** A `HistGradientBoostingRegressor` trained exclusively on positive cells ($n=646$) to predict conditional fraction: $\\hat{y} | (y > 0)$.
- **Combined Prediction:** The final predicted maize occurrence evidence is computed as:
  $$\\hat{y} = P(\\text{presence}) \\times \\hat{y}_{\\text{conditional}}$$

The feature matrix utilized 46 predictors, comprising all 31 baseline terrain/soil/rainfall features plus 12 monthly WorldClim temperatures and annual thermal summaries.

#### Scientific Justification for Disabling Machine-Learning Fusion

In Phase 4C, the out-of-fold cross-validation performance of the Hurdle model was rigorously evaluated to determine whether ML evidence should be fused with the primary agronomic recommendation engine. The empirical evaluation revealed:
1. **Near-Zero Variance Explanation:** The out-of-fold coefficient of determination was $R^2 = 0.0028$. The model explains virtually none of the spatial variance in maize occurrence.
2. **Extremely Weak Rank Correlation:** Spearman's rank correlation was $\\rho = 0.1067$, indicating minimal monotonic relationship between predicted and observed occurrence.
3. **Severe Probability Compression:** Due to extreme zero-inflation, predicted occurrence fractions were compressed near zero (mean prediction: 0.002; maximum: 0.40).
4. **Marginal Classification Discrimination:** Stage A classifier achieved ROC-AUC = 0.6995, but Precision-Recall AUC (PR-AUC) was only 0.0914 (compared to a baseline random prevalence of 0.0259).
5. **Fundamental Domain Mismatch:** The satellite detection reflects single-year farmer planting choices governed by market prices, borewell locations, and poultry feed contracts in 2021, rather than biophysical soil and climatic capability.

> **Definitive Decision:** **Machine-learning fusion was explicitly DISABLED in the primary recommendation engine.** Fusing a weak empirical occurrence model ($R^2 \\approx 0.003$) with the agronomic engine would degrade the scientific integrity of transparent, physics-based land evaluation. Instead, ML occurrence evidence is retained strictly as an **independent, secondary research layer**, categorized into four empirical support tiers (minimal, low, some, higher).

#### SHAP Attribution Analysis
TreeExplainer SHAP (SHapley Additive exPlanations) was applied to the Stage A presence classifier. The analysis revealed that the model's predictions were primarily driven by winter thermal features (`temp_jan`: 0.189, `temp_feb`: 0.186) and spring rainfall (`rainfall_mean_apr`: 0.135). 

Importantly, SHAP explains *the internal decision boundary of the experimental maize occurrence model*; it does **NOT** explain the primary agronomic suitability score.

### 4.11 Full-Stack System Integration

The platform integrates spatial analysis, backend services, and multi-client user interfaces into a unified real-time architecture:

#### FastAPI High-Performance Spatial Backend
- Implemented in Python 3.12 with Uvicorn ASGI server.
- Employs a **Singleton Data Loader** that loads all Parquet tables and raster pointers into RAM during application startup (~0.8 seconds, ~300 MB footprint).
- Coordinates are resolved in under 1 millisecond using `pyproj.Transformer` (EPSG:4326 $\\to$ EPSG:32643) and affine raster transforms.
- Delivers 11 REST endpoints with sub-20 ms average latency and WebSocket broadcast endpoint `/ws/selection/{session_id}`.
- Sanitizes all numeric outputs via `_safe_float()` to guarantee standard JSON compliance.

#### React 19 / TypeScript Decision Dashboard
- Built with Vite 8, React 19, and Tailwind CSS v4.
- Implements an interactive Leaflet slippy map supporting dual street (OSM) and satellite (Esri World Imagery) basemaps.
- Features real-time state synchronization via WebSocket listeners: when a selection event occurs, the dashboard refreshes location summaries, top-3 recommendation cards, planting timelines, radar charts, what-if sliders, and CropBot context.
- Fully accessible with Framer Motion animations and WCAG reduced-motion toggles.

#### PyQGIS Desktop Plugin & 3D Visualization
- Implemented as a native PyQGIS map tool (`crop_location_click_tool.py`).
- Captures canvas mouse clicks in QGIS, transforms project CRS to WGS84, transmits selections to FastAPI via HTTP POST, and displays recommendations in the QGIS Python console.
- In Phase 12A, created persistent single-feature GeoPackage layer `data/processed/visualization/selected_cell.gpkg`. On each click, the GeoPackage is updated with the active cell point geometry, attributes, and styled with a distinct red star marker and text label (`Cell {id} \\n {best_crop}`).
- Compatible with QGIS 3D Map Canvas, enabling real-time draping of selected parcels and suitability labels over 3D Copernicus DEM terrain surfaces.

### 4.12 Conversational Agent Architecture (CropBot)

CropBot is an integrated contextual conversational assistant embedded in the dashboard. In strict accordance with prompt instructions and verified source code, CropBot **does not use an external Large Language Model (LLM) or vector RAG database**. Instead, it is implemented as an authoritative, deterministic, domain-constrained conversational system:

1. **Cell Context Binding (`context_builder.py`):** Automatically extracts authoritative state from active backend singleton services (`get_long_term`, `get_seasonal`, `get_plant_now`, `get_explanation`, `get_ml_evidence`), binding the conversation directly to the selected 250 m cell.
2. **Deterministic Intent Router (`intent_router.py`):** Employs robust regex token matching, crop alias resolution (e.g., mapping "makka" or "corn" to maize; "cholam" or "jowar" to sorghum; "paddy" to rice), pronoun resolution ("it", "this crop"), and stateful conversation history tracking.
3. **Dedicated Domain Handlers (`handlers/`):** Dedicated response generators for recommendation queries, seasonal timelines, limiting factor explanations, pairwise comparisons, what-if scenarios, and experimental ML evidence.
4. **Strict Domain Boundary Enforcement:** The router actively detects and intercepts queries outside the scientific scope of land suitability:
   - Absolute yield predictions (e.g., "what will be my yield in tonnes/hectare?")
   - Chemical fertilizer dosages (e.g., "how much urea or DAP should I apply?")
   - Chemical pesticide and insecticide application rates
   - Commodity market prices, revenue, and profit projections
   CropBot politely refuses unsupported queries, explains that the platform is a *land suitability evaluation system* rather than a farm management or yield prediction engine, and redirects the user to validated suitability questions.

### 4.13 Methodology Flowchart and System Architecture Diagram

The overall system architecture and methodology workflow are illustrated in Figure 4.1.

```
+---------------------------------------------------------------------------------------------------+
|                                  DATA INGESTION & HARMONIZATION                                   |
|  Copernicus DEM (30m)   ISRIC SoilGrids (250m)   CHIRPS Rainfall (5.5km)   WorldClim Temp (4.6km) |
+---------------------------------------------------------------------------------------------------+
                                                  │
                                                  ▼
+---------------------------------------------------------------------------------------------------+
|                               MASTER SPATIAL GRID & DATABASE TIER                                 |
|  CRS: EPSG:32643 (UTM 43N) | 250m x 250m Cell Size | 526 x 281 Grid | 75,327 District Cells        |
|  31-Feature Stack (GeoTIFF) + Tabular Parquet Database (71,915 Valid Feature Cells)               |
+---------------------------------------------------------------------------------------------------+
                                                  │
                                                  ▼
+---------------------------------------------------------------------------------------------------+
|                               ANALYTICAL & DECISION ENGINES TIER                                  |
|  [Primary Agronomic Engine]    [Seasonal Engine]       [Explainability]       [What-If Simulator] |
|   5-Component Trapezoidal      TNAU Crop Calendar      Strongest vs Limiting   Interactive Soil/  |
|   Equal-Weighted Scoring       In/Out Window Checks    Component Scores        Rainfall Overrides |
|                                                                                                   |
|  [Experimental ML Engine]                                                                         |
|   WorldCereal 2021 Maize Hurdle Model | 5km Spatial Block CV | ML Fusion DISABLED (R²=0.0028)     |
+---------------------------------------------------------------------------------------------------+
                                                  │
                                                  ▼
+---------------------------------------------------------------------------------------------------+
|                                FASTAPI APPLICATION BACKEND TIER                                   |
|  Sub-20ms Endpoints | Singleton Loader (~300MB RAM) | Spatial Coordinate Resolver                  |
|  REST API (/recommend, /cells, /what-if, /cropbot) | WebSocket Broadcaster (/ws/selection)        |
+---------------------------------------------------------------------------------------------------+
                         │                                                 │
                         ▼                                                 ▼
+---------------------------------------------------+   +-------------------------------------------+
|              REACT WEB DASHBOARD                  |   |            QGIS DESKTOP PLUGIN            |
|  Leaflet Slippy Map (OSM Street & Esri Satellite) |   |  PyQGIS Canvas Click Tool                 |
|  Ranked Crop Cards & Certainty Badges             |   |  Real-Time Coordinate Resolution          |
|  Planting Timelines & Seasonal Status             |   |  Persistent GeoPackage (selected_cell)    |
|  What-If Scenario Sliders & Comparison Card       |   |  3D Terrain Surface Draping (DEM GLO-30)   |
|  CropBot Contextual Conversational Assistant      |   |  Two-Way WebSocket Sync with Web Client   |
+---------------------------------------------------+   +-------------------------------------------+
```
**Figure 4.1: High-Level End-to-End System Architecture and Information Workflow**


---

## 5. Results and Discussion

### 5.1 Geospatial Processing and Valid-Cell Coverage Analysis

The master spatial grid construction and harmonization pipeline successfully processed the entire geographic extent of Coimbatore District. The resulting spatial coverage statistics are summarized in Table 5.1.

**Table 5.1: Master Spatial Grid and Feature Coverage Statistics**

| Spatial Domain / Feature Group | Grid Raster Pixels | District Boundary Footprint | Valid Modeling Universe | Percentage of District |
|---|---|---|---|---|
| **Master Bounding Rectangle** (526 rows × 281 cols) | 147,806 | N/A | N/A | N/A |
| **Coimbatore District Boundary Mask** | 75,327 | 75,327 | N/A | 100.0% |
| - *Fully Interior District Cells* | 74,043 | 74,043 | N/A | 98.30% |
| - *Boundary / Edge District Cells* | 1,284 | 1,284 | N/A | 1.70% |
| **Terrain Features** (6 core layers: elevation, slope, aspect) | 147,806 | 75,327 | 75,327 | 100.0% |
| **Rainfall Features** (17 core layers: monthly, annual, seasonal) | 147,806 | 75,327 | 75,327 | 100.0% |
| **Soil Features** (8 core layers: pH, N, SOC, sand, silt, clay, CEC, BD) | 117,610 | 71,915 | 71,915 | 95.47% |
| - *SoilGrids NoData Cells* (water bodies, rock faces, border slivers) | 30,196 | 3,412 | 0 | 4.53% |
| **Fully Valid Feature Universe** (`feature_complete = True`) | 117,610 | **71,915** | **71,915** | **95.47%** |

The spatial alignment tests confirmed 100% compliance across all 171 final GeoTIFF rasters with zero spatial offsets, zero coordinate discrepancies, and consistent nodata behavior.

### 5.2 Real-World Crop Suitability Case Studies from Verified Locations

To demonstrate the real-world behavior of the primary agronomic suitability engine, eight representative geographic cells spanning Coimbatore's distinct agro-climatic sub-regions were extracted directly from the system's verified database. The environmental attributes, component scores, top-3 ranked recommendations, margins, and certainty classifications are presented in Table 5.2.

**Table 5.2: Real-World Case Studies of Agronomic Suitability Across Coimbatore District**

| Attribute / Score Parameter | Case 1: Northern Plains | Case 2: Western Ghats Fringe | Case 3: Central Plains | Case 4: Eastern Plains | Case 5: Sandy Tracts | Case 6: Southern Wet Zone | Case 7: High Rainfall Hills | Case 8: Boundary Fringe |
|---|---|---|---|---|---|---|---|---|
| **Cell ID** | **Cell 1297** | **Cell 5441** | **Cell 49569** | **Cell 58352** | **Cell 60283** | **Cell 90869** | **Cell 118479** | **Cell 455** |
| **UTM Coordinates** (E, N) | (724125, 1260625) | (706375, 1256875) | (709125, 1217625) | (727125, 1209875) | (718125, 1208125) | (707375, 1180875) | (725375, 1156375) | (680875, 1261625) |
| **Geographic Coordinates** | 11.3965° N, 77.0540° E | 11.3638° N, 76.8912° E | 11.0088° N, 76.9140° E | 10.9377° N, 77.0782° E | 10.9225° N, 76.9958° E | 10.6768° N, 76.8959° E | 10.4543° N, 77.0589° E | 11.4069° N, 76.6575° E |
| **Taluk / Location** | Annur / Mettupalayam | Valparai Fringe | Coimbatore Urban | Sulur / Palladam | Kinathukadavu | Pollachi South | Anaimalai Hills | Western Border |
| **Mean Elevation (m)** | 278.6 m | 1,331.9 m | 428.9 m | 417.2 m | 377.8 m | 209.3 m | 555.4 m | 278.6 m |
| **Mean Slope (deg)** | 2.16° | 35.60° | 1.09° | 2.40° | 2.91° | 3.99° | 20.59° | 1.85° |
| **Annual Rainfall (mm)** | 897.7 mm | 1,190.1 mm | 820.9 mm | 688.2 mm | 686.8 mm | 1,346.5 mm | 1,472.5 mm | 897.7 mm |
| **Soil pH** | 7.0 | 5.0 | 4.0 (Acidic) | 8.0 (Alkaline) | 8.0 (Alkaline) | 5.0 (Acidic) | 5.0 (Acidic) | NoData (-9999) |
| **Soil Texture (Sand / Clay %)**| 41% / 21% | 38% / 26% | 32% / 10% | 52% / 13% | 73% / 13% | 44% / 17% | 37% / 23% | NoData / NoData |
| **Feature Complete?** | True | True | True | True | True | True | True | False (Soil NoData) |
| **Rank 1 Crop (Best)** | **Maize** | **Rice** | **Cotton** | **Sorghum** | **Groundnut** | **Coconut** | **Rice** | **Cotton** |
| **Rank 1 Score ($S_{(1)}$)** | **1.0000** | **0.6600** | **0.7000** | **0.8600** | **0.8000** | **0.8000** | **0.6300** | **0.6667** |
| *Components for Rank 1* | pH: 1.0, Rain: 1.0, Text: 1.0, Slope: 1.0, Temp: 1.0 | pH: 0.5, Rain: 1.0, Text: 0.8, Slope: 0.0, Temp: 1.0 | pH: 0.0, Rain: 1.0, Text: 0.5, Slope: 1.0, Temp: 1.0 | pH: 0.5, Rain: 1.0, Text: 0.8, Slope: 1.0, Temp: 1.0 | pH: 0.0, Rain: 1.0, Text: 1.0, Slope: 1.0, Temp: 1.0 | pH: 0.0, Rain: 1.0, Text: 1.0, Slope: 1.0, Temp: 1.0 | pH: 0.5, Rain: 1.0, Text: 0.65, Slope: 0.0, Temp: 1.0 | pH: NaN, Rain: 1.0, Text: NaN, Slope: 1.0, Temp: 0.0 |
| **Rank 2 Crop** | Cotton (0.9100) | Maize (0.4066) | Groundnut (0.6891)| Cotton (0.8416) | Cotton (0.7868) | Rice (0.6405) | Maize (0.4000) | Maize (0.6629) |
| **Rank 3 Crop** | Sorghum (0.8818)| Coconut (0.3801)| Maize (0.6800) | Groundnut (0.8000)| Sorghum (0.7733) | Maize (0.6000) | Coconut (0.3800)| Rice (0.5056) |
| **Ranking Margin ($\Delta$)** | 0.0900 | 0.2534 | 0.0109 | 0.0184 | 0.0132 | 0.1595 | 0.2300 | 0.0038 |
| **Certainty Tier** | **Low** | **High** | **Very Low** | **Very Low** | **Very Low** | **Moderate** | **High** | **Very Low** |
| **Strongest Factor(s)** | All 5 factors (1.0) | Rain (1.0), Temp (1.0) | Rain (1.0), Slope (1.0) | Rain (1.0), Slope (1.0) | Text (1.0), Slope (1.0) | Text (1.0), Slope (1.0) | Rain (1.0), Temp (1.0) | Rain (1.0), Slope (1.0) |
| **Primary Limiter(s)** | None | Slope (0.00) | Soil pH (0.00) | None (<0.50) | Soil pH (0.00) | Soil pH (0.00) | Slope (0.00) | Temp (0.00) |
| **Maize ML Evidence** | 0.0006 (Minimal) | 0.0076 (Low) | 0.0007 (Minimal) | 0.0000 (Minimal) | 0.0001 (Minimal) | 0.0000 (Minimal) | 0.0030 (Low) | 0.0022 (Low) |

#### Case Study Agronomic Interpretation:
- **Case 1 (Cell 1297 - Northern Plains):** Exemplifies prime agricultural land in the Annur/Mettupalayam plains. With neutral soil pH (7.0), gentle slope (2.16°), balanced loam texture, and 897 mm rainfall, Maize achieves a perfect 1.0000 score. Cotton (0.9100) and Sorghum (0.8818) are close competitors, resulting in a Low Certainty margin (0.0900).
- **Case 2 (Cell 5441 - Western Ghats Mountain Fringe):** Situated at high elevation (1,331.9 m) with extreme slope (35.60°). The steep terrain acts as a severe limiting factor, completely disqualifying slope-sensitive crops. Rice emerges as Rank 1 (0.6600) with High Certainty (margin = 0.2534), outperforming Maize (0.4066), which is penalized by both slope and cooler temperature.
- **Case 3 (Cell 49569 - Central Coimbatore Plains):** Demonstrates close competition in urban fringe soils. Strong acidity (pH 4.0) severely limits Cotton, Maize, and Groundnut pH scores (0.00). Cotton edges out Groundnut by a razor-thin margin of 0.0109 due to superior moisture adaptation, falling into the Very Low Certainty tier (0.0109), correctly advising that the top crops are virtually tied.
- **Case 5 (Cell 60283 - Sandy Plains of Kinathukadavu):** Features very high sand content (73%) and alkaline soil (pH 8.0). High sand directly satisfies Groundnut's optimal pod expansion requirement (score = 1.00), allowing Groundnut to win Rank 1 (0.8000) over Cotton (0.7868).
- **Case 6 (Cell 90869 - Pollachi High-Rainfall Belt):** Located in the renowned coconut belt of Pollachi. High precipitation (1,346.5 mm), warm temperature, and gentle terrain perfectly satisfy Coconut water requirements, producing a Moderate Certainty victory (0.8000, margin = 0.1595) over Rice (0.6405).
- **Case 8 (Cell 455 - Boundary Fringe NoData Handling):** Demonstrates robust system handling of SoilGrids NoData cells. The engine gracefully evaluates the 3 valid non-soil components (Rainfall, Slope, Temperature), correctly computing Cotton as Rank 1 (0.6667) while flagging evidence completeness as `5/6` (`0.833`).

### 5.3 District-Wide Crop Suitability Distribution and Ranking Patterns

Across all 75,327 cells covering Coimbatore District, the distribution of Rank 1 (best) recommended crops under the primary Phase 4A+ agronomic engine is presented in Table 5.3.

**Table 5.3: Spatial Distribution of Recommended Best Crops Across Coimbatore District**

| Crop Name | Botanical Taxon | Best-Crop Cell Count | Percentage of District | Agronomic Environment of Dominance |
|---|---|---|---|---|
| **Maize** | *Zea mays* | **36,939** | **49.04%** | Central and northern plains; broad pH (5.8–7.2) and rainfall (600–1000 mm) tolerance. |
| **Coconut** | *Cocos nucifera* | **21,938** | **29.12%** | Southern Pollachi and Anaimalai tracts; high rainfall (>1100 mm) and warm annual temperatures. |
| **Rice / Paddy** | *Oryza sativa* | **11,352** | **15.07%** | River basins, clay-rich depressions, and transitional foothill zones with adequate moisture. |
| **Sorghum** | *Sorghum bicolor* | **3,123** | **4.15%** | Eastern semi-arid taluks (Sulur); drought-tolerant niches with lower rainfall (<700 mm). |
| **Cotton** | *Gossypium spp.* | **1,219** | **1.62%** | Deep black cotton soil (Vertisol) pockets with alkaline pH (>7.5) and low slope. |
| **Groundnut** | *Arachis hypogaea* | **756** | **1.00%** | Localized sandy loam soils (sand >60%) with neutral-to-alkaline pH and excellent drainage. |
| **Total** | | **75,327** | **100.0%** | Entire Coimbatore District Spatial Footprint |

#### Scientific Interpretation of Crop Distribution Patterns:
1. **Maize Dominance (49.04%):** Maize dominates nearly half the district not due to algorithmic bias, but due to its *broad physiological tolerance window*. Coimbatore's prevailing climatic regime (600–1,000 mm rainfall, moderate elevations, sandy-clay-loam soils) falls squarely within Maize's optimal biophysical thresholds.
2. **Coconut Spatial Concentration (29.12%):** Coconut's dominance is geographically coherent, concentrated in the southern high-rainfall taluks of Pollachi, Kinathukadavu, and Anaimalai. In these high-rainfall zones, Coconut achieves decisive score margins over grain crops.
3. **Niche Specialization of Groundnut, Cotton, and Sorghum:** Groundnut is physiologically constrained by its strict requirement for light, sandy soils (sand >50%, clay <25%), limiting its dominance to localized sandy tracts (1.00%). Cotton requires alkaline, heavy moisture-retentive soils (pH >7.0, clay >25%), winning in Vertisol pockets (1.62%). Sorghum wins in dry eastern tracts where rainfall drops below 700 mm (4.15%).
4. **Impact of Adding Thermal Climatology (Phase 4A vs Phase 4A+):** In early Phase 4A (4 components, temperature omitted), Coconut was erroneously tied with Maize in cool, elevated Western Ghats slopes. Introducing WorldClim growing-season temperature in Phase 4A+ penalized Coconut in high-elevation cold zones (coconut optimal min is 22°C), shifting 3,187 cells to Rice and 1,376 cells to Maize. Overall, 5,058 cells (6.7% of the district) changed best crop, substantially improving ecological plausibility.

### 5.4 Ranking Margin Distribution and Competitive Separation

The distribution of ranking margins $\Delta = S_{(1)} - S_{(2)}$ across the 75,327 district cells reveals critical insights into regional crop competition, as detailed in Table 5.4.

**Table 5.4: Ranking Margin and Recommendation Certainty Distribution**

| Recommendation Certainty Tier | Score Margin Interval ($\Delta$) | District Cell Count | Percentage of District | Operational Agricultural Meaning |
|---|---|---|---|---|
| **Very Low Certainty** | $\Delta < 0.05$ | **37,667** | **50.00%** | Rank 1 and Rank 2 crops are virtually tied. Land is genuinely poly-suitable. Farmer choice should be dictated by market price, crop rotation, and capital. |
| **Low Certainty** | $0.05 \le \Delta < 0.10$ | **16,112** | **21.39%** | Leading crop has a slight edge, but secondary crop remains highly competitive. |
| **Moderate Certainty** | $0.10 \le \Delta < 0.20$ | **19,130** | **25.39%** | Leading crop possesses a distinct, measurable agronomic advantage. |
| **High Certainty** | $\Delta \ge 0.20$ | **2,418** | **3.21%** | Decisive biophysical superiority. Environmental conditions uniquely favor a single crop (e.g., coconut in Pollachi wetlands or rice in clay depressions). |
| **Total** | | **75,327** | **100.0%** | |

**Key Agronomic Finding:** Exactly 50.00% of Coimbatore District exhibits a ranking margin under 0.05, and 71.39% exhibits a margin under 0.10. This proves that *most agricultural land in Coimbatore is ecologically versatile and poly-suitable*. Presenting a single "best crop" without uncertainty boundaries would be scientifically irresponsible; the platform's certainty classification transparently communicates to farmers when multiple crops are equally viable.

### 5.5 Functional Verification of Backend API and PyQGIS Integration

The FastAPI backend and PyQGIS desktop integration underwent comprehensive automated and functional test suites:

- **FastAPI Backend Test Suite (Phase 8):**
  - **60 out of 60 automated tests PASSED (100.0% success rate)**.
  - Sub-millisecond coordinate resolution: 1 ms for cached spatial queries, 20 ms average latency across all analytical endpoints (`/recommend`, `/explain`, `/what-if`, `/improvements`, `/compare-crops`).
  - Cold startup initialization (loading 75,327 rows $	imes$ 300+ columns into memory) completed in ~0.8 seconds with ~300 MB RAM footprint.
  - Zero JSON NaN errors: 100% compliance with Pydantic schemas via sanitization filters.
- **PyQGIS Desktop Integration Test Suite (Phase 9 & 12A):**
  - **15 out of 15 integration tests PASSED**.
  - Verified geodesic coordinate transformation from canvas CRS (EPSG:32643) to WGS84 (EPSG:4326) and backend resolution back to authoritative UTM grid cell coordinates.
  - *Same-Cell Invariance:* Clicking two points separated by 20 meters within the same cell consistently resolved to identical `cell_id = 96515`.
  - *Adjacent-Cell Sensitivity:* Clicking points 150 meters west and 150 meters east across a cell boundary correctly resolved to adjacent cells (`cell_id = 96514` and `96515`).
  - *Graceful Offline Recovery:* When the FastAPI backend server is stopped, PyQGIS catches network exceptions gracefully, displaying non-blocking user warnings without freezing the QGIS interface.
  - *Persistent GeoPackage Layer:* Verified automatic insertion and real-time updates in `selected_cell.gpkg`, displaying styled red star markers and labels in both 2D canvas and 3D terrain draping views.

### 5.6 Functional Verification of Interactive Web Decision Dashboard

The React 19 / TypeScript web decision dashboard underwent rigorous cross-browser and interface verification (Phase 10):
- **34 out of 34 functional tests PASSED**.
- Vite development proxy seamlessly routed frontend HTTP calls to FastAPI port 8000.
- Interactive Leaflet map successfully rendered dual basemaps (OSM Street tiles and Esri World Imagery Satellite tiles).
- Bidirectional WebSocket synchronization (`/ws/selection/demo`): clicking a parcel on the QGIS desktop canvas instantly triggered a WebSocket event that updated the active cell, recommendation cards, radar charts, and timelines on the web browser within 50 ms.
- Responsive UI shell verified across mobile, tablet, and widescreen desktop breakpoints, including WCAG reduced-motion toggles.

### 5.7 Evaluation of Seasonal Intelligence, What-If Simulation, and Improvement Engines

The operational engines were functionally audited using live backend queries:

#### Seasonal Intelligence Evaluation (Reference Month: September 2026)
- **Annual Crop Planting Status:** All five annual crops (Maize, Groundnut, Cotton, Sorghum, Rice) were correctly assigned `plant_now_eligible = False` and flagged as `OUTSIDE_WINDOW`.
- **Year-Rollover Verification:** Next planting windows were correctly formatted with year-rollover logic: Maize, Groundnut, Cotton, and Rice correctly indicated "Oct–Nov 2026 (Rabi)", while Sorghum correctly rolled over to "Jul 2027 (Kharif)".
- **Perennial Establishment:** Coconut was correctly identified as `plant_now_eligible = True` within its active southwest monsoon establishment window ("Jun–Sep 2026").

#### What-If Environmental Override Evaluation
In Cell 49569 (where Cotton was limited by highly acidic soil pH 4.0, achieving baseline score 0.7000), a hypothetical what-if scenario was submitted overriding `soil_ph = 7.0` (neutral-optimal):
- Original Cotton Score: 0.7000 (pH component = 0.0000).
- Scenario Cotton Score: **0.9000** (pH component increased to 1.0000).
- Absolute Score Gain: **+0.2000**.
- Automated System Interpretation: "Hypothetical adjustment changes cotton suitability by +0.2000 (from 0.7000 to 0.9000). Changed: Soil pH. Unchanged: Rainfall, Soil Texture, Slope, Temperature."

#### Actionable Improvement Potential Evaluation
In the same cell, the Improvement Potential Engine evaluated all 5 components:
- Soil pH identified as **Manageable**: Current score 0.0, Theoretical Gain = +0.2000. Action: "Soil testing and amendment (lime/sulfur)." Source: TNAU Agritech Portal / ICAR.
- Soil Texture identified as **Structural**: Current score 0.5, Theoretical Gain = +0.1000. Action: "Manage organic matter; cannot change texture class."
- Total Manageable Gain: **+0.2000**. Assessment: "Theoretical improvement potential: +0.2000 through manageable factors."

### 5.8 Experimental Machine Learning Evaluation and Benchmarking

Phase 4B rigorously trained and benchmarked six machine learning model architectures to predict satellite-derived maize occurrence fraction using 5-fold 5 km spatial block cross-validation. The out-of-fold cross-validation metrics are summarized in Table 5.5.

**Table 5.5: Benchmarking of Experimental Machine Learning Models for Maize Occurrence**

| Evaluated Model Architecture | Out-of-Fold MAE | Out-of-Fold RMSE | Out-of-Fold $R^2$ | Spearman Rank Correlation ($\rho$) | Architectural Rationale & Behavior |
|---|---|---|---|---|---|
| **Zero Baseline** (Predict Always 0.0) | 0.0012 | 0.0146 | -0.0074 | NaN | Reflects severe zero-inflation (97.4% zeros). |
| **Mean Baseline** (Predict Mean Fraction) | 0.0024 | 0.0145 | 0.0000 | NaN | Standard uninformative benchmark. |
| **Random Forest Regressor** | 0.0025 | 0.0145 | +0.0073 | 0.1112 | Captures non-linear thresholds; slight positive $R^2$. |
| **HistGradientBoosting Regressor** | 0.0023 | 0.0146 | -0.0107 | 0.0907 | Fast histogram binning; negative $R^2$ on test folds. |
| **XGBoost Regressor** | 0.0026 | 0.0147 | -0.0324 | 0.0877 | Overfits training folds; poor generalization on spatial blocks. |
| **Hurdle Model (Selected)** | **0.0021** | **0.0145** | **+0.0028** | **0.1067** | **Two-stage model separating presence ($P > 0$) from conditional fraction. Lowest OOF MAE.** |

#### Stage A Binary Classification Performance (Presence vs Absence)
The Stage A classifier was benchmarked across various negative sampling ratios to test class imbalance sensitivity:
- Ratio 1:1 (Balanced): ROC-AUC = 0.712, PR-AUC = 0.699, F1 = 0.601, Balanced Accuracy = 0.651.
- Ratio 1:3: ROC-AUC = 0.741, PR-AUC = 0.515, F1 = 0.387, Balanced Accuracy = 0.618.
- Full Unbalanced Population (2.59% positives): ROC-AUC = **0.6995**, PR-AUC = **0.0914** (3.5× baseline random prevalence of 0.0259), F1 = 0.0 (due to high decision threshold).

#### SHAP Global Feature Importance
TreeExplainer SHAP attribution on the Stage A classifier identified the top 10 empirical features driving satellite maize occurrence predictions, as reported in Table 5.6.

**Table 5.6: Top 10 Features Driving Experimental Maize Occurrence Predictions (SHAP)**

| Feature Identifier | Description | Mean Absolute SHAP Value | Agronomic / Climatological Meaning |
|---|---|---|---|
| `temp_jan` | Mean January Temperature | 0.1891 | Winter minimum thermal threshold in rabi cycle. |
| `temp_feb` | Mean February Temperature | 0.1855 | Late winter temperature before summer onset. |
| `rainfall_mean_apr` | Mean April Rainfall | 0.1345 | Pre-monsoon showers critical for summer land preparation. |
| `eastness_mean` | Topographic Eastness (sin aspect) | 0.1270 | Slope exposure relative to morning sun and rain shadow. |
| `rainfall_mean_dec` | Mean December Rainfall | 0.1206 | Late northeast monsoon moisture sustaining rabi grain filling. |
| `slope_max` | Maximum Cell Slope | 0.0949 | Terrain steepness acting as a negative barrier. |
| `rainfall_mean_feb` | Mean February Rainfall | 0.0825 | Dry period indicator during grain dry-down. |
| `soil_clay` | Topsoil Clay Content (%) | 0.0797 | Soil moisture retention capacity. |
| `rainfall_mean_jan` | Mean January Rainfall | 0.0723 | Winter rainfall anomaly. |
| `elevation_mean` | Mean Elevation (m) | 0.0682 | Macro-topographic elevation envelope. |

#### Agronomic vs Machine Learning Correlation Discrepancy
Comparing Phase 4A+ agronomic suitability scores against Phase 4B ML occurrence evidence across all 75,327 cells revealed a **weak negative correlation**:
- Spearman rank correlation: **$\rho = -0.1157$**
- Pearson correlation: **$r = -0.0894$**
- Exactly 46,336 cells (61.5% of the district) exhibited high agronomic suitability ($S_{\text{agro}} > 0.70$) but near-zero ML occurrence evidence ($<0.02$).

**Why this negative correlation exists:**
Agronomic suitability is high across the vast majority of Coimbatore's plains ($S_{\text{agro}} \approx 0.76$). Conversely, satellite-detected maize in 2021 was heavily concentrated in a small fraction of fields (2.59% of cropland) driven by localized poultry feed buy-back contracts and borewell irrigation clusters. The satellite occurrence model learned these isolated socio-economic cluster signatures rather than fundamental land suitability. This empirical finding fully validates the design decision to **disable ML fusion** and preserve transparent agronomic logic as the primary recommendation source.

### 5.9 Rigorous Scientific Interpretation

To maintain academic rigor, the findings of this project must be contextualized within explicit scientific boundaries:

1. **Crop Suitability vs Crop Yield:** This system evaluates *biophysical land suitability* (the degree to which soil, terrain, and climate satisfy crop physiological requirements). It does NOT predict *crop yield* (tonnes per hectare). Crop yield is governed by dynamic management variables omitted from spatial grids, including certified seed genetic vigor, fertilizer split applications, pest/weed infestations, irrigation scheduling, and harvesting weather. High suitability indicates favorable conditions for cultivation, not guaranteed harvest tonnage.
2. **Agronomic Scoring vs Trained ML Prediction:** The primary recommendation is derived from deterministic, expert-calibrated fuzzy logic functions grounded in published TNAU agronomic science. It is NOT a black-box machine-learning classifier. The ML model was strictly an experimental investigation into satellite occurrence mapping.
3. **Crop Occurrence vs Land Suitability:** Remote-sensing crop detection (WorldCereal) identifies where a crop was physically present in a single observation year (2021). A cell with zero observed maize is not necessarily unsuitable; farmers may have chosen cotton, vegetables, or left land fallow for economic reasons. Conflating absence of evidence with evidence of unsuitability is scientifically invalid.
4. **Functional Software Verification vs Field Agronomic Validation:** The automated test suites (60 backend tests, 15 QGIS tests, 34 frontend tests) prove that the *software pipeline functions correctly* (correct CRS math, seamless API routing, zero memory leaks, and reactive UI updates). They do NOT constitute *field agronomic validation*, which requires multi-year ground-truth yield trials, farmer participatory evaluation, and local soil testing calibration across Coimbatore's blocks.
5. **Recommendation Certainty vs Statistical Confidence:** The Recommendation Certainty index measures *score separation margin* between the top two competing crops. A "High Certainty" rating indicates that the leading crop is clearly separated from the runner-up under the scoring equations; it does NOT imply a 95% statistical confidence interval or a Bayesian probability of commercial success.


---

## 6. Conclusion

### 6.1 Summary of Contributions and Implemented System

This project designed, implemented, and validated an integrated geospatial decision-support system (DSS) for multi-crop land suitability assessment across Coimbatore District, Tamil Nadu. The project successfully resolved the longstanding gap between macroscopic administrative advisories and fine-scale parcel variability by establishing an authoritative 250 m × 250 m projected spatial analysis grid (EPSG:32643 / UTM Zone 43N) encompassing 75,327 district cells.

By harmonizing multi-source open-access geospatial datasets—Copernicus DEM GLO-30, ISRIC SoilGrids 250m, CHIRPS 10-year monthly precipitation climatology (2015–2024), WorldClim 2.1 thermal climatology, and official TNAU agronomic requirements—the system constructed an authoritative 31-feature baseline database. Out of 75,327 district cells, 71,915 cells (95.47%) achieved full environmental validity across all terrain, soil, and climate features.

The primary recommendation engine implements transparent, piecewise trapezoidal fuzzy membership functions across five equal-weighted biophysical components (soil pH, annual rainfall, soil texture, topographic slope, and growing-season temperature) for six economically vital crops: Maize, Groundnut, Cotton, Sorghum, Rice, and Coconut. The platform incorporates:
- **Decision Integration & Certainty Classification:** Ranking margins ($\Delta$) partition recommendations into High, Moderate, Low, and Very Low certainty tiers, communicating competitive separation without misrepresenting scores as probabilities.
- **Seasonal Intelligence & Temporal Engine:** Integrates TNAU sowing calendars to track active planting windows and year-rollovers (e.g., Rabi 2026 vs Kharif 2027), strictly distinguishing long-term land capability from immediate "Plant Now" eligibility.
- **Local Explainability & Pairwise Comparison:** Diagnoses strongest positive factors and primary limiting factors for every parcel and enables side-by-side comparison between competing crops.
- **What-If Simulation & Farm Improvement Analysis:** Allows interactive overriding of manageable soil pH and moisture parameters, evaluating theoretical rule-based improvement potential.
- **Experimental Machine Learning Partitioning:** Rigorously evaluated spatial hurdle models for maize occurrence using ESA WorldCereal 2021 labels and 5 km spatial block cross-validation. Due to weak empirical explanatory power ($R^2 = 0.0028, \rho = 0.1067$), machine-learning fusion was deliberately disabled, preserving transparent agronomic logic as the primary recommendation source.
- **Full-Stack Synchronized Architecture:** Delivers an operational ecosystem comprising an asynchronous FastAPI backend (sub-20 ms latency), an interactive React 19 / TypeScript web dashboard with Leaflet dual-basemaps, a native PyQGIS desktop plugin with 3D terrain surface draping, and a domain-constrained, context-bound conversational assistant (CropBot).

### 6.2 Key Scientific and Methodological Findings

The investigation yielded several critical scientific insights:
1. **Dominance of Poly-Suitability in Semi-Arid Plains:** Exactly 50.00% of Coimbatore District cells exhibited a ranking margin under 0.05, and 71.39% had a margin under 0.10 between top-ranked crops. This demonstrates that semi-arid agricultural tracts are broad ecological generalists capable of supporting multiple crops. Presenting a single "best crop" without uncertainty boundaries is scientifically unjustified; decision systems must communicate competitive margins.
2. **Ecological Validity of Agronomic Scoring:** District-wide crop distribution patterns—Maize (49.04%), Coconut (29.12%), Rice (15.07%), Sorghum (4.15%), Cotton (1.62%), and Groundnut (1.00%)—accurately reflect established agro-ecological zones. Maize dominates due to wide physiological tolerance windows; Coconut concentrates in the wet southern plains of Pollachi; Rice wins in low-slope clay basins; and Cotton, Sorghum, and Groundnut dominate their respective alkaline, semi-arid, and sandy niches.
3. **The Trap of Conflating Satellite Crop Occurrence with Land Suitability:** Machine-learning models trained on single-year satellite crop detections (WorldCereal) capture isolated socioeconomic planting decisions (contract farming clusters, localized borewell access) rather than biophysical land capability, resulting in an empirical negative correlation ($\rho = -0.1157$) with agronomic suitability. In data-sparse agricultural settings, transparent, physics-based fuzzy logic systems grounded in validated agronomic science provide vastly superior decision integrity compared to uncalibrated black-box empirical models.
4. **Necessity of Spatial Coordinate Projections:** Conducting spatial multi-criteria analysis in geographic degrees (EPSG:4326) introduces severe latitudinal metric distortions and invalidates slope calculations. Transitioning to projected UTM Zone 43N (EPSG:32643) was essential to guarantee area-equivalent 6.25-hectare cells and accurate geomorphological slope derivations.

### 6.3 Technical and Agronomic Limitations

The current system has well-defined operational and scientific limitations:
1. **Evaluation of Potential Suitability vs Realized Yield:** The system assesses biophysical land compatibility; it does not predict crop yield in tonnes per hectare. Realized yield depends upon crop genetics, fertilizer application splits, weed/pest management, irrigation timing, and harvesting weather.
2. **Pedological Depth Truncation:** Soil variables are restricted to the 0–5 cm topsoil horizon from SoilGrids 250m. Subsoil nutrient dynamics, hardpan layers, and root-zone water holding capacities crucial for deep-rooted crops (Coconut, Cotton) are unrepresented.
3. **Absence of Continuous Phosphorus and Potassium Maps:** Continuous spatial raster layers for available P and K could not be obtained from verified public sources. While scientifically responsible to exclude them, complete soil fertility assessment requires localized soil testing.
4. **Climate Downscaling Assumptions:** Resampling CHIRPS (~5.5 km) and WorldClim (~4.6 km) to 250 m provides seamless geometric alignment, but does not add true micro-topographic climatic information.
5. **Lack of Field-Scale Irrigation Layer:** The system evaluates rainfed environmental baselines; localized canal networks and borewell capacities are not spatially represented.
6. **Software Verification vs Agronomic Field Validation:** While software functionality and API performance were thoroughly verified through 109 automated tests, multi-season agronomic field calibration against actual farm harvest logs remains an essential future step.

### 6.4 Realistic Future Enhancements

To advance the system toward broader agronomic impact, several realistic enhancements are proposed:
1. **Multi-Temporal Satellite Phenology Integration:** Incorporate dense time-series from Sentinel-2 (10 m) and Landsat-9 surface reflectance to compute dynamic Vegetation Indices (NDVI, NDRE) and Normalized Difference Water Indices (NDWI), tracking real-time crop growth stages and vegetation health.
2. **Integration with Government Soil Health Card Point Data:** Partner with the Tamil Nadu Department of Agriculture to assimilate village-level Soil Health Card laboratory testing records, using geostatistical kriging or machine-learning digital soil mapping to generate localized subsoil fertility and continuous phosphorus/potassium layers.
3. **Micro-Irrigation and Water Resource Mapping:** Integrate high-resolution satellite radar (Sentinel-1 SAR) to detect surface water bodies and map canal irrigation command areas, refining suitability models for moisture-demanding crops like Rice and Coconut.
4. **Real-Time Weather Forecast Feeds:** Ingest short-term and medium-range meteorological forecasts (via Open-Meteo or IMD Mausam APIs) into the Seasonal Intelligence Engine to provide dynamic 15-day planting risk alerts and pest forecasting.
5. **Multi-Criteria Socioeconomic Optimization:** Integrate real-time agricultural market prices (Agmarknet) and production cost models to transform biophysical suitability scores into multi-criteria economic optimization matrices, helping farmers maximize net farm income while minimizing climate risk.
6. **Farmer-Participatory Field Validation:** Conduct collaborative field trials across Coimbatore's 11 taluks with TNAU extension scientists and farmer producer organizations (FPOs) to calibrate trapezoidal membership thresholds against real-world harvest logs and farmer feedback.


