# MAIZE AGRONOMIC SUITABILITY vs OBSERVED DISTRIBUTION
## Phase 4A — Cross-Check Against WorldCereal Maize Fraction

**Generated**: 2026-09-18

---

## Purpose

Compare the rule-based maize agronomic suitability index against the independently
observed WorldCereal maize fraction (2021). WorldCereal data is used **only as
empirical evidence**, NOT to generate or calibrate the suitability score.

## Method

- **Agronomic suitability**: Rule-based score from 4 components (pH, rainfall,
  texture, slope) using TNAU/ICAR requirements
- **Observed**: WorldCereal maize_fraction_250m.tif (0-1, fraction of 10m pixels
  classified as maize within each 250m cell)

## Key Results

| Metric | Value |
|---|---|
| Total district cells | 75,327 |
| Cells with WC maize > 0 | 831 |
| Mean agronomic suitability (all cells) | 0.705 |
| Mean agronomic suitability (WC maize > 0) | 0.880 |
| Ratio (observed / all) | 1.25x |
| Spearman rank correlation | 0.065 (p < 1e-71) |

## Interpretation

1. **Observed maize occurs in higher-suitability areas**: The mean agronomic
   suitability where maize is observed (0.880) is 25% higher than the district
   mean (0.705). This is a positive directional signal.

2. **Weak rank correlation (rho=0.065)**: The Spearman correlation is
   statistically significant (p < 1e-71) but very weak. This is expected because:
   - Farmers choose crops based on irrigation, economics, markets, policy
   - WorldCereal captures only 2021 second-season maize
   - Coimbatore has 18,578 ha official maize vs ~5,194 ha WorldCereal estimate
   - Agronomic suitability is necessary but not sufficient for actual cultivation

3. **Score distribution comparison**:
   - All district cells: mean 0.705, P25=0.500, P75=1.000
   - WC maize > 0 cells: mean 0.880, P25=0.750, P75=1.000
   - WC maize == 0 cells: mean 0.703, P25=0.500, P75=1.000

4. **No crop should have identical scores everywhere**: Confirmed — maize scores
   range from 0.0 to 1.0 with meaningful spatial variation.

---

## Sensitivity Check (Weight Perturbation)

Maize mean scores under different weight configurations:

| Variant | Maize Score |
|---|---|
| Equal (baseline) | 0.6848 |
| pH-heavy | 0.6524 |
| Rainfall-heavy | 0.6325 |
| Texture-heavy | 0.7475 |
| Slope-heavy | 0.7069 |
| Soil-heavy | 0.6999 |
| Climate-heavy | 0.6534 |

---

## Limitations

- WorldCereal = 2021 only (second season); Official stats = 2024-25 (annual)
- WorldCereal underestimates total maize area (-72% vs official)
- Many socioeconomic factors unmodelled (irrigation access, seed availability,
  market proximity, policy subsidies)
- Temperature not spatially scored; high-elevation cells may be incorrectly
  rated as suitable

---

## Conclusion

The agronomic suitability engine produces scores that are **directionally consistent**
with observed maize cultivation. Maize tends to occur in areas with higher agronomic
suitability, validating the rule-based approach as a reasonable first approximation.
The weak correlation confirms that agronomic suitability alone does not determine
farmer decisions — consistent with domain knowledge.

---
