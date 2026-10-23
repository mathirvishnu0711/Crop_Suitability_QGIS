# REQUIREMENT FEATURE MAPPING
## Phase 4A — Mapping Crop Requirements to Spatial Features

**Generated**: 2026-09-18

---

## Available Spatial Features (Phase 2, 250m grid)

### Soil (SoilGrids 250m, 0-5cm depth)
| Feature | Raster | Unit | Coverage |
|---|---|---|---|
| pH | soil_ph_250m.tif | pH units | 95.5% |
| Nitrogen | soil_nitrogen_250m.tif | g/kg | 95.5% |
| Organic Carbon | soil_soc_250m.tif | g/kg | 95.5% |
| Sand | soil_sand_250m.tif | % | 95.5% |
| Silt | soil_silt_250m.tif | % | 95.5% |
| Clay | soil_clay_250m.tif | % | 95.5% |
| CEC | soil_cec_250m.tif | cmol/kg | 95.5% |
| Bulk Density | soil_bulk_density_250m.tif | g/cm3 | 95.5% |

### Terrain (Copernicus DEM 30m, aggregated)
| Feature | Raster | Unit | Coverage |
|---|---|---|---|
| Mean Elevation | elevation_mean_250m.tif | m | 100% |
| Elevation Std Dev | elevation_std_250m.tif | m | 100% |
| Mean Slope | slope_mean_250m.tif | degrees | 100% |
| Max Slope | slope_max_250m.tif | degrees | 100% |
| Eastness | eastness_mean_250m.tif | [-1,1] | 100% |
| Northness | northness_mean_250m.tif | [-1,1] | 100% |

### Rainfall (CHIRPS 2015-2024, monthly climatology)
| Feature | Raster | Unit | Coverage |
|---|---|---|---|
| Annual Mean | rainfall_annual_mean.tif | mm/yr | 100% |
| Annual Std Dev | rainfall_annual_std.tif | mm/yr | 100% |
| Annual CV | rainfall_annual_cv.tif | coefficient | 100% |
| Jun-Sep Total | rainfall_jun_sep.tif | mm | 100% |
| Oct-Dec Total | rainfall_oct_dec.tif | mm | 100% |
| Monthly Jan-Dec | rainfall_mean_[month].tif | mm/month | 100% |

### Land Cover / Cropland
| Feature | Raster | Unit | Coverage |
|---|---|---|---|
| Temp Cropland Frac | temporary_crop_fraction_250m.tif | 0-1 | 100% |
| Active Cropland Frac | active_cropland_fraction_250m.tif | 0-1 | 100% |

---

## Feature Mapping per Crop Requirement

### Soil pH
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| Maize | pH 5.5-7.5 | soil_ph_250m.tif | AVAILABLE SPATIALLY |
| Groundnut | pH 5.5-7.0 | soil_ph_250m.tif | AVAILABLE SPATIALLY |
| Cotton | pH 6.0-8.5 | soil_ph_250m.tif | AVAILABLE SPATIALLY |
| Sorghum | pH 5.5-8.5 | soil_ph_250m.tif | AVAILABLE SPATIALLY |
| Rice | pH 4.5-7.5 | soil_ph_250m.tif | AVAILABLE SPATIALLY |
| Coconut | pH 5.0-8.0 | soil_ph_250m.tif | AVAILABLE SPATIALLY |

### Rainfall
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| Maize | 400-1200 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |
| Groundnut | 350-1000 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |
| Cotton | 500-1400 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |
| Sorghum | 300-1000 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |
| Rice | 800-2000 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |
| Coconut | 900-3000 mm/yr | rainfall_annual_mean.tif | AVAILABLE SPATIALLY |

### Soil Texture (Sand + Clay)
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| Maize | Sand 20-75%, Clay 10-40% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |
| Groundnut | Sand 30-85%, Clay 5-30% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |
| Cotton | Sand 10-60%, Clay 20-60% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |
| Sorghum | Sand 15-75%, Clay 10-45% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |
| Rice | Sand 5-55%, Clay 20-70% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |
| Coconut | Sand 25-85%, Clay 10-40% | soil_sand_250m.tif, soil_clay_250m.tif | AVAILABLE SPATIALLY |

### Terrain (Slope)
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| Maize | 0-15 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |
| Groundnut | 0-10 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |
| Cotton | 0-12 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |
| Sorghum | 0-15 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |
| Rice | 0-5 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |
| Coconut | 0-15 deg | slope_mean_250m.tif | AVAILABLE SPATIALLY |

### Temperature
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| All | Various (18-38 C) | None | **NOT AVAILABLE** |

**Note**: Temperature data from NASA POWER / Open-Meteo is available as district-level
point values, but NOT as a validated spatial raster. Temperature is therefore NOT
used in spatial suitability scoring. See TEMPERATURE_SPATIAL_GAP.md for details.

### Nitrogen
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| All | N/A | soil_nitrogen_250m.tif | NOT USED (no crop-specific N requirement threshold established) |

### CEC, Bulk Density, Organic Carbon
| Crop | Requirement | Spatial Feature | Status |
|---|---|---|---|
| All | General soil quality indicators | Available in Phase 2 | NOT USED in current crop-specific scoring (insufficient agronomic thresholds documented per crop) |

---

## Summary

| # | Component | Spatial Feature | Status | Reason |
|---|---|---|---|---|
| 1 | Soil pH | soil_ph_250m.tif | AVAILABLE | SoilGrids 250m, 95.5% coverage |
| 2 | Rainfall | rainfall_annual_mean.tif | AVAILABLE | CHIRPS 2015-2024, 100% |
| 3 | Soil Texture | soil_sand + soil_clay | AVAILABLE | SoilGrids 250m, 95.5% |
| 4 | Slope | slope_mean_250m.tif | AVAILABLE | Copernicus DEM, 100% |
| 5 | Temperature | None | MISSING | No validated spatial raster for Coimbatore |
| 6 | Nitrogen | soil_nitrogen_250m.tif exists | MISSING | No crop-specific N thresholds documented |

**Components scored**: pH, rainfall, texture, slope (4 components)
**Components NOT scored**: temperature (spatially unavailable), nitrogen (no per-crop thresholds)
**Evidence completeness**: 4/6 = 66.7%

---
