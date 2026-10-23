# Phase 6 — SHAP Explanation of Maize ML Model

## Model Quality: D. NOT RELIABLE ENOUGH FOR FUSION

| Metric | Value |
|--------|-------|
| R2 | 0.0028 |
| Spearman | 0.1067 |
| PR-AUC | 0.0857 |

## Top SHAP Features

1. temp_jan: 0.189135
2. temp_feb: 0.185545
3. rainfall_mean_apr: 0.134515
4. eastness_mean: 0.126980
5. rainfall_mean_dec: 0.120558
6. slope_max: 0.094858
7. rainfall_mean_feb: 0.082515
8. soil_clay: 0.079657
9. rainfall_mean_jan: 0.072291
10. elevation_mean: 0.068178

## Interpretation

SHAP explains the experimental maize occurrence model, NOT the final agronomic score.
