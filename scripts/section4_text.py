# -*- coding: utf-8 -*-
"""
Section 4: Methodology
"""

SECTION_4_MD = r"""## 4. Methodology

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
"""

print("Section 4 text prepared.")
