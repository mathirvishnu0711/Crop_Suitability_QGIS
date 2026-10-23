# Phase 6 — Explainability Method

## Architecture

### A. Rule-Based Agronomic Explanations (PRIMARY)
- Valid for all 6 crops
- 5 components: pH, rainfall, texture, slope, temperature
- Equal weights (0.2 each)
- Trapezoidal membership functions

### B. SHAP Explanation of Maize ML Model (SECONDARY / EXPERIMENTAL)
- Maize only
- NOT explaining final agronomic suitability score
- Model quality: weak (R2=0.003, Spearman=0.11)

## Component Score Computation

Composite = mean(pH_score, rainfall_score, texture_score, slope_score, temperature_score)

## Factor Identification

- Strongest positive: component with highest score (>=0.80)
- Primary limiting: component with lowest score (<0.50)

## Seasonal vs Long-Term

Seasonal score = 0.3*agro + 0.3*rf + 0.2*temp + 0.2*calendar
calendar = 1.0 if IN_WINDOW, 0.3 if OUTSIDE_WINDOW

## Plant-Now Logic

Uses validated sowing windows from TNAU/ICAR.
