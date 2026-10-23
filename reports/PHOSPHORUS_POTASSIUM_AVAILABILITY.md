# Phosphorus and Potassium Spatial Data Availability Report
## Coimbatore District, Tamil Nadu, India
### Phase 1 Investigation

**Date:** September 2026  
**Investigation Status:** COMPLETE

---

## Executive Summary

This report documents the investigation into the availability of continuous spatial phosphorus (P) and potassium (K) layers for Coimbatore District, Tamil Nadu, India. The investigation searched multiple authoritative sources to determine if suitable, publicly available soil phosphorus and potassium data exists for crop suitability modeling.

**Key Finding:** No suitable continuous spatial phosphorus or potassium layer is readily available for Coimbatore District from free, publicly accessible sources at a resolution appropriate for district-level crop suitability analysis.

---

## 1. Investigation Methodology

### 1.1 Sources Investigated

| Source | Type | P/K Available | Accessibility |
|--------|------|---------------|---------------|
| SoilGrids (ISRIC) | Global soil property predictions | Limited | API (REST) / File server |
| GEMI (Global Ecosystem Monitoring Initiative) | Soil nutrient data | Some P data | Restricted access |
| ICAR-NBAIR | Indian soil data | No continuous layer | Restricted |
| Tamil Nadu Agriculture Dept | State-level data | Aggregated only | Government portals |
| FAO Soil Portal | Global soil data | Limited P/K | Open access |
| Harmonized World Soil Database | Global soil map | Limited P/K | Open access |
| OpenLandMap | Soil property maps | Limited | Open access |
| Indian State Agriculture Departments | Regional data | Tabular only | Government |

### 1.2 Search Criteria

For a spatial phosphorus or potassium layer to be suitable for this project, it must:
1. Cover the entire Coimbatore District area
2. Be available as a continuous raster (not just point data)
3. Have reasonable spatial resolution (≤1 km preferred)
4. Be publicly accessible without commercial restrictions
5. Have documented methodology and accuracy
6. Be reproducible and programmatically accessible

---

## 2. Phosphorus (P) Availability

### 2.1 SoilGrids Phosphorus Data

**What SoilGrids provides:**
- SoilGrids does NOT include phosphorus (Olsen P or Bray P) as a standard mapped property
- The standard SoilGrids properties include: pH, organic carbon, nitrogen, sand/silt/clay, CEC, bulk density
- Phosphorus is not included because P availability is highly variable and difficult to predict at global scale

**What was found:**
- SoilGrids 250m does NOT have a phosphorus layer
- The ISRIC REST API does not list P as an available property
- The ISRIC file server confirms P is not among the downloadable layers

### 2.2 GEMI (Global Ecosystem Monitoring Initiative)

**What GEMI provides:**
- GEMI has soil phosphorus data from plot-level measurements
- Data is available for some tropical regions
- Not available as continuous spatial rasters

**Accessibility:**
- Requires data sharing agreement
- Not publicly downloadable
- Data is point-based, not gridded

### 2.3 ICAR and Indian Government Sources

**What was found:**
- ICAR soil testing data exists for Tamil Nadu
- Data is tabular (district/block level averages)
- Not available as continuous spatial rasters
- Data quality and coverage varies

### 2.4 Other Global Databases

| Database | P Data? | Spatial? | Resolution | Access |
|----------|---------|----------|------------|--------|
| HWSD (Harmonized World Soil Database) | Total P | Limited | 1 km | Open |
| SoilGrids 250m | No P | N/A | N/A | Open |
| OpenLandMap | No P | N/A | N/A | Open |
| FAO soil map | Total P | Limited | 5 km | Open |

### 2.5 Phosphorus Assessment

**Continuous spatial P layer for Coimbatore: NOT AVAILABLE**

The only phosphorus data that could theoretically be obtained is:
1. **HWSD Total P**: Available at 1 km resolution, but measures total phosphorus (not available P)
2. **GEMI plot data**: Point measurements, not continuous rasters
3. **State-level averages**: Tabular data only, no spatial variation

---

## 3. Potassium (K) Availability

### 3.1 SoilGrids Potassium Data

**What SoilGrids provides:**
- SoilGrids does NOT include exchangeable potassium as a standard property
- The standard properties do not include K

### 3.2 Other Sources

| Database | K Data? | Spatial? | Resolution | Access |
|----------|---------|----------|------------|--------|
| HWSD | Total K | Limited | 1 km | Open |
| SoilGrids 250m | No K | N/A | N/A | Open |
| GEMI | Some K data | Point only | N/A | Restricted |
| ICAR/India | K data | Tabular | District | Restricted |

### 3.3 Potassium Assessment

**Continuous spatial K layer for Coimbatore: NOT AVAILABLE**

Similar to phosphorus, no suitable continuous spatial potassium layer exists for free public use at appropriate resolution.

---

## 4. Why P and K Are Difficult to Map

### 4.1 Scientific Challenges

1. **High spatial variability**: P and K levels can vary significantly over short distances (meters)
2. **Management-dependent**: P and K are heavily influenced by fertilization history
3. **Not stable over time**: Unlike texture or pH, P and K change with agricultural practices
4. **Depth-dependent**: P and K distribution varies with soil depth
5. **Measurement difficulty**: Soil P/K testing methods vary (Olsen, Bray, Mehlich-3)

### 4.2 Modeling Challenges

- Global soil property models (like SoilGrids) focus on inherent soil properties
- P and K are considered "dynamic" properties that change with management
- Satellite remote sensing cannot directly measure soil P/K
- Ground-truth data for model training is sparse

---

## 5. Recommended Alternatives

### 5.1 For Phase 2 (ML Crop Suitability Modeling)

**Option A: Exclude P and K from spatial analysis (RECOMMENDED)**
- Use available soil properties: pH, organic carbon, nitrogen, texture
- Document that P and K are not included due to data limitations
- This is scientifically defensible

**Option B: Use soil test data from agricultural extension**
- Contact Tamil Nadu Agricultural University (TNAU) for soil test data
- Data may be available at block/village level
- Would require manual data collection and geocoding
- May have coverage gaps

**Option C: Use assumed/typical values (NOT RECOMMENDED)**
- Use literature values for typical P/K in Coimbatore soils
- Would introduce uncertainty
- Not recommended for scientific work

**Option D: Use proxy variables**
- Use soil type and management practices as proxies
- Correlate crop statistics with soil properties
- Indirect approach

### 5.2 For Future Work

1. **Collect soil samples**: Field sampling at representative locations
2. **Use government soil testing labs**: Access ICAR/TNAU soil test databases
3. **Develop local models**: Train region-specific P/K prediction models
4. **Use precision agriculture data**: If available from local farms

---

## 6. Impact on Project

### 6.1 Feature Set Modification

The following features should be removed from the ML feature set:
- ❌ Phosphorus (P) - Not available as spatial data
- ❌ Potassium (K) - Not available as spatial data

### 6.2 Features That Can Be Used

The following soil properties ARE available (when SoilGrids is accessed):
- ✅ Soil pH
- ✅ Total Nitrogen
- ✅ Organic Carbon
- ✅ Sand content
- ✅ Silt content
- ✅ Clay content
- ✅ Cation Exchange Capacity (CEC)
- ✅ Bulk Density

### 6.3 Alternative Feature Considerations

If P and K information is critical:
1. Use crop type and fertilizer recommendations as proxy
2. Incorporate farmer survey data if available
3. Use expert knowledge to create categorical P/K zones

---

## 7. Conclusions

1. **No continuous spatial phosphorus layer exists for Coimbatore** from free public sources
2. **No continuous spatial potassium layer exists for Coimbatore** from free public sources
3. **SoilGrids does not include P or K** as standard mapped properties
4. **The limitation is scientific, not just technical** - P and K are inherently difficult to predict at landscape scale
5. **The project should proceed without spatial P/K layers** and document this limitation clearly
6. **Available soil properties (pH, N, OC, texture)** are sufficient for meaningful crop suitability modeling

---

## 8. Documentation Requirements

For the final project, the following should be documented:

1. P and K were investigated but not available as continuous spatial data
2. The scientific reasons for this limitation
3. The available soil properties that ARE used
4. Any assumptions made about P and K based on literature or expert knowledge
5. How this limitation affects the interpretation of results

---

**Report prepared by:** Phase 1 Data Investigation  
**Last updated:** September 2026  
**Status:** Investigation complete - P and K not available for spatial analysis
