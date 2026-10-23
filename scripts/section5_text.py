# -*- coding: utf-8 -*-
"""
Section 5: Results and Discussion
"""

SECTION_5_MD = """## 5. Results and Discussion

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
| **Ranking Margin ($\\Delta$)** | 0.0900 | 0.2534 | 0.0109 | 0.0184 | 0.0132 | 0.1595 | 0.2300 | 0.0038 |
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

The distribution of ranking margins $\\Delta = S_{(1)} - S_{(2)}$ across the 75,327 district cells reveals critical insights into regional crop competition, as detailed in Table 5.4.

**Table 5.4: Ranking Margin and Recommendation Certainty Distribution**

| Recommendation Certainty Tier | Score Margin Interval ($\\Delta$) | District Cell Count | Percentage of District | Operational Agricultural Meaning |
|---|---|---|---|---|
| **Very Low Certainty** | $\\Delta < 0.05$ | **37,667** | **50.00%** | Rank 1 and Rank 2 crops are virtually tied. Land is genuinely poly-suitable. Farmer choice should be dictated by market price, crop rotation, and capital. |
| **Low Certainty** | $0.05 \\le \\Delta < 0.10$ | **16,112** | **21.39%** | Leading crop has a slight edge, but secondary crop remains highly competitive. |
| **Moderate Certainty** | $0.10 \\le \\Delta < 0.20$ | **19,130** | **25.39%** | Leading crop possesses a distinct, measurable agronomic advantage. |
| **High Certainty** | $\\Delta \\ge 0.20$ | **2,418** | **3.21%** | Decisive biophysical superiority. Environmental conditions uniquely favor a single crop (e.g., coconut in Pollachi wetlands or rice in clay depressions). |
| **Total** | | **75,327** | **100.0%** | |

**Key Agronomic Finding:** Exactly 50.00% of Coimbatore District exhibits a ranking margin under 0.05, and 71.39% exhibits a margin under 0.10. This proves that *most agricultural land in Coimbatore is ecologically versatile and poly-suitable*. Presenting a single "best crop" without uncertainty boundaries would be scientifically irresponsible; the platform's certainty classification transparently communicates to farmers when multiple crops are equally viable.

### 5.5 Functional Verification of Backend API and PyQGIS Integration

The FastAPI backend and PyQGIS desktop integration underwent comprehensive automated and functional test suites:

- **FastAPI Backend Test Suite (Phase 8):**
  - **60 out of 60 automated tests PASSED (100.0% success rate)**.
  - Sub-millisecond coordinate resolution: 1 ms for cached spatial queries, 20 ms average latency across all analytical endpoints (`/recommend`, `/explain`, `/what-if`, `/improvements`, `/compare-crops`).
  - Cold startup initialization (loading 75,327 rows $\times$ 300+ columns into memory) completed in ~0.8 seconds with ~300 MB RAM footprint.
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

| Evaluated Model Architecture | Out-of-Fold MAE | Out-of-Fold RMSE | Out-of-Fold $R^2$ | Spearman Rank Correlation ($\\rho$) | Architectural Rationale & Behavior |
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
- Spearman rank correlation: **$\\rho = -0.1157$**
- Pearson correlation: **$r = -0.0894$**
- Exactly 46,336 cells (61.5% of the district) exhibited high agronomic suitability ($S_{\\text{agro}} > 0.70$) but near-zero ML occurrence evidence ($<0.02$).

**Why this negative correlation exists:**
Agronomic suitability is high across the vast majority of Coimbatore's plains ($S_{\\text{agro}} \\approx 0.76$). Conversely, satellite-detected maize in 2021 was heavily concentrated in a small fraction of fields (2.59% of cropland) driven by localized poultry feed buy-back contracts and borewell irrigation clusters. The satellite occurrence model learned these isolated socio-economic cluster signatures rather than fundamental land suitability. This empirical finding fully validates the design decision to **disable ML fusion** and preserve transparent agronomic logic as the primary recommendation source.

### 5.9 Rigorous Scientific Interpretation

To maintain academic rigor, the findings of this project must be contextualized within explicit scientific boundaries:

1. **Crop Suitability vs Crop Yield:** This system evaluates *biophysical land suitability* (the degree to which soil, terrain, and climate satisfy crop physiological requirements). It does NOT predict *crop yield* (tonnes per hectare). Crop yield is governed by dynamic management variables omitted from spatial grids, including certified seed genetic vigor, fertilizer split applications, pest/weed infestations, irrigation scheduling, and harvesting weather. High suitability indicates favorable conditions for cultivation, not guaranteed harvest tonnage.
2. **Agronomic Scoring vs Trained ML Prediction:** The primary recommendation is derived from deterministic, expert-calibrated fuzzy logic functions grounded in published TNAU agronomic science. It is NOT a black-box machine-learning classifier. The ML model was strictly an experimental investigation into satellite occurrence mapping.
3. **Crop Occurrence vs Land Suitability:** Remote-sensing crop detection (WorldCereal) identifies where a crop was physically present in a single observation year (2021). A cell with zero observed maize is not necessarily unsuitable; farmers may have chosen cotton, vegetables, or left land fallow for economic reasons. Conflating absence of evidence with evidence of unsuitability is scientifically invalid.
4. **Functional Software Verification vs Field Agronomic Validation:** The automated test suites (60 backend tests, 15 QGIS tests, 34 frontend tests) prove that the *software pipeline functions correctly* (correct CRS math, seamless API routing, zero memory leaks, and reactive UI updates). They do NOT constitute *field agronomic validation*, which requires multi-year ground-truth yield trials, farmer participatory evaluation, and local soil testing calibration across Coimbatore's blocks.
5. **Recommendation Certainty vs Statistical Confidence:** The Recommendation Certainty index measures *score separation margin* between the top two competing crops. A "High Certainty" rating indicates that the leading crop is clearly separated from the runner-up under the scoring equations; it does NOT imply a 95% statistical confidence interval or a Bayesian probability of commercial success.
"""

print("Section 5 text prepared.")
