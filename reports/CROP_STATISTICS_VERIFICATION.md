# CROP STATISTICS VERIFICATION REPORT
## Coimbatore District — Phase 1 Final Validation

**Generated**: 2026-09-15
**Status**: VERIFIED — REAL DATA FROM OFFICIAL SOURCES

---

## Overview

| Property | Value |
|----------|-------|
| File | data/raw/crop_statistics/coimbatore_crop_statistics_verified.csv |
| Records | 15 crops |
| Year | 2024-25 |
| Sources | Coimbatore District Website + TN DES Season and Crop Report 2024-25 |

---

## Data Sources

### 1. Coimbatore District Official Website
- URL: https://coimbatore.nic.in/agriculture/
- Data: District geographical area, net cultivated area, major crops
- Last updated: Sep 12, 2026

### 2. Tamil Nadu DES Season and Crop Report 2024-25
- URL: https://www.tn.gov.in/crop/stat.htm
- Tables: IV-A (Area under Food Crops), IV-B (Area under Non-Food Crops), V-A (Yield Rates)
- Published by: Department of Economics and Statistics, Government of Tamil Nadu

---

## District Totals (from Official Website)

| Property | Value |
|----------|-------|
| Total geographical area | 367,097 ha (3,671 sq km) |
| Net cultivated area | 165,260 ha |
| Major plantation crop | Coconut (85,831 ha) |
| Other crops | Millets, Pulses, Oilseeds, Cotton, Sugarcane |

---

## Crop-Specific Data

### Verified Area Data (7 crops)

| Crop | Area (ha) | Source | Notes |
|------|-----------|--------|-------|
| Coconut | 85,831 | District Website | Major plantation crop |
| Cotton | 94,047 | TN DES Table IV-B | Largest non-food crop |
| Maize | 18,578 | TN DES Table IV-A | Significant cereal crop |
| Chillies | 3,302 | TN DES Table IV-B | Spice crop |
| Turmeric | 1,474 | TN DES Table IV-B | Spice crop |
| Rice (Paddy) | 584 | TN DES Table IV-A | Very small area |
| Groundnut | 266 | TN DES Table IV-B | Small area |

### Yield Rate Data (from TN DES)

| Crop | Yield (kg/ha) | Source |
|------|---------------|--------|
| Rice (combined) | 3,469 | TN DES Table V-A |
| Jowar (combined) | 992 | TN DES Table V-A |

### Crops Without Extracted Data (8 crops)

| Crop | Status | Notes |
|------|--------|-------|
| Jowar (Sorghum) | Area not extracted | Yield available: 992 kg/ha |
| Banana | Area not extracted | Listed as major crop |
| Sugarcane | Area not extracted | Listed as major crop |
| Ragi (Finger Millet) | Area not extracted | Millet crop |
| Samai (Little Millet) | Area not extracted | Millet crop |
| Varagu (Kodo Millet) | Area not extracted | Millet crop |
| Onion | Area not extracted | Vegetable crop |
| Potato | Area not extracted | Vegetable crop |

---

## Data Quality Assessment

### Positive
- All data comes from official government sources
- Area values are real measurements, not estimates
- Source URLs and table references are documented
- No fabricated or round-number estimates

### Limitations
- Only 7/15 crops have verified area data
- Production data not yet extracted from PDFs
- Data is for single year (2024-25) only
- PDF parsing was challenging due to complex multi-row table headers

---

## Old Fabricated Dataset

The previous dataset (`coimbatore_crop_statistics.csv`) has been marked as **INVALID** and retained only for audit history. It contained:
- 81 records with 77.8% exact multiples of 1,000
- Fabricated yield values
- Incomplete Jowar data
- Unverifiable sources

**Do not use the old dataset for ML training.**

---

## Verdict

**VERIFIED** — The new dataset contains real crop statistics from official Tamil Nadu government sources. Data is source-traceable with specific table references. Production data extraction from PDFs is recommended for Phase 2.
