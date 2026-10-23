# -*- coding: utf-8 -*-
"""
Section 3: Dataset
"""

SECTION_3_MD = r"""## 3. Dataset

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
"""

print("Section 3 text prepared.")
