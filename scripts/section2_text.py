# -*- coding: utf-8 -*-
"""
Section 2: Project Description
"""

SECTION_2_MD = """## 2. Project Description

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
"""

print("Section 2 text prepared.")
