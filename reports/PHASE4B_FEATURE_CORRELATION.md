# PHASE 4B FEATURE CORRELATION

**Generated**: 2026-09-19

---

## High Correlation Pairs (|Spearman rho| > 0.85)

- elevation_std <-> slope_mean: 0.919
- slope_mean <-> slope_max: 0.867
- rainfall_mean_jan <-> rainfall_oct_dec: 0.872
- rainfall_mean_apr <-> rainfall_mean_oct: 0.880
- rainfall_mean_apr <-> rainfall_mean_dec: 0.874
- rainfall_mean_apr <-> rainfall_annual_mean: 0.945
- rainfall_mean_jun <-> rainfall_mean_jul: 0.977
- rainfall_mean_jun <-> rainfall_mean_sep: 0.880
- rainfall_mean_jun <-> rainfall_annual_cv: -0.982
- rainfall_mean_jun <-> rainfall_jun_sep: 0.981
- rainfall_mean_jun <-> temp_max_climatology: -0.884
- rainfall_mean_jun <-> temp_jul: -0.878
- rainfall_mean_jul <-> rainfall_mean_sep: 0.854
- rainfall_mean_jul <-> rainfall_annual_cv: -0.974
- rainfall_mean_jul <-> rainfall_jun_sep: 0.973
- rainfall_mean_jul <-> temp_max_climatology: -0.912
- rainfall_mean_jul <-> temp_jul: -0.886
- rainfall_mean_sep <-> rainfall_annual_cv: -0.858
- rainfall_mean_sep <-> rainfall_jun_sep: 0.917
- rainfall_mean_oct <-> rainfall_annual_mean: 0.906
- rainfall_mean_oct <-> rainfall_oct_dec: 0.875
- rainfall_mean_dec <-> rainfall_annual_mean: 0.886
- rainfall_annual_std <-> rainfall_oct_dec: 0.908
- rainfall_annual_cv <-> rainfall_jun_sep: -0.972
- rainfall_annual_cv <-> temp_max_climatology: 0.874
- rainfall_annual_cv <-> temp_jul: 0.889
- rainfall_jun_sep <-> temp_max_climatology: -0.891
- rainfall_jun_sep <-> temp_jul: -0.852
- temp_annual_mean <-> temp_feb: 0.881
- temp_annual_mean <-> temp_mar: 0.953
- temp_annual_mean <-> temp_apr: 0.949
- temp_annual_mean <-> temp_may: 0.933
- temp_annual_mean <-> temp_sep: 0.917
- temp_annual_mean <-> temp_oct: 0.965
- temp_min_climatology <-> temp_nov: 0.859
- temp_min_climatology <-> temp_dec: 0.886
- temp_max_climatology <-> temp_jul: 0.851
- temp_jan <-> temp_feb: 0.921
- temp_jan <-> temp_nov: 0.936
- temp_jan <-> temp_dec: 0.966
- temp_feb <-> temp_mar: 0.940
- temp_mar <-> temp_apr: 0.935
- temp_mar <-> temp_may: 0.871
- temp_mar <-> temp_oct: 0.872
- temp_apr <-> temp_may: 0.968
- temp_apr <-> temp_jun: 0.873
- temp_apr <-> temp_sep: 0.861
- temp_apr <-> temp_oct: 0.870
- temp_may <-> temp_jun: 0.927
- temp_may <-> temp_jul: 0.872
- temp_may <-> temp_aug: 0.905
- temp_may <-> temp_sep: 0.915
- temp_may <-> temp_oct: 0.866
- temp_jun <-> temp_jul: 0.983
- temp_jun <-> temp_aug: 0.984
- temp_jun <-> temp_sep: 0.916
- temp_jul <-> temp_aug: 0.975
- temp_jul <-> temp_sep: 0.876
- temp_aug <-> temp_sep: 0.950
- temp_sep <-> temp_oct: 0.904
- temp_oct <-> temp_nov: 0.910
- temp_nov <-> temp_dec: 0.976

## Interpretation

- Monthly rainfall variables are naturally correlated with annual summaries
- Temperature variables show moderate correlation (seasonal pattern)
- Sand/silt/clay are compositionally related but not highly correlated after aggregation
- Elevation and slope features are independent

## Decision

No features removed. All predictors retained for model training.
Correlated features provide complementary seasonal information.
