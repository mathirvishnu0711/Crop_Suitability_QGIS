# PHASE 4C DECISION LOGIC

**Generated**: 2026-09-19

---

## Architecture

```
Phase 4A+ (Rule-Based)    Phase 4B (ML Evidence)
        |                          |
        v                          v
  PRIMARY SOURCE          SECONDARY / EXPERIMENTAL
  5-component             Maize only
  equal-weight            NOT FUSED
        |                          |
        v                          v
  Crop Recommendations    Maize ML Evidence
  (6 crops)               (separate field)
```

## Primary Recommendation Source: Phase 4A+

The agronomic suitability engine provides the PRIMARY basis for crop ranking.

**Components** (all weighted equally at 1/5):
1. Soil pH
2. Rainfall
3. Soil Texture
4. Slope
5. Temperature

**Evidence completeness**: 100% (5/5 components available)

**Scores** are suitability INDICES from 0 to 1. They are NOT probabilities.

## Secondary Evidence: Phase 4B Maize ML

The ML evidence layer is SECONDARY and EXPERIMENTAL.

**Model quality**: D. NOT RELIABLE ENOUGH FOR FUSION

**Correct metrics**:
- R2 = 0.0028 (near zero)
- Spearman = 0.1067 (very weak)
- PR-AUC = 0.086 vs baseline 0.026 (3.3x — marginal)
- Prediction range compressed: max=0.40, mean=0.002

**Why ML is NOT fused**:
1. R2 near zero means the model explains almost no variance
2. Spearman 0.11 indicates very weak rank ordering
3. Prediction range compressed toward zero
4. Only 23.8% of observed maize cells exceed evidence=0.01
5. PR-AUC improvement is marginal over random

**This separation is deliberate scientific design, not a failure.**

## Recommendation Confidence

Based on ranking_margin (difference between best and second crop scores):

| Category | Margin | Interpretation |
|---|---|---|
| high | >= 0.20 | The leading crop is clearly separated from alternatives |
| moderate | 0.10 - 0.20 | The leading crop has a meaningful advantage |
| low | 0.05 - 0.10 | The top crops have similar suitability scores |
| very_low | < 0.05 | The first and second crops are nearly tied; consider both |

## Low-Suitability Handling

| best_score | Warning |
|---|---|
| >= 0.70 | None — strong compatibility |
| 0.50 - 0.70 | Moderate compatibility, consider supplementary inputs |
| 0.30 - 0.50 | Weak compatibility, supplementary inputs recommended |
| < 0.30 | Inadequate compatibility under rainfed conditions |

## Maize ML Evidence Categories

| Category | Score Range | Interpretation |
|---|---|---|
| higher_empirical_support | > 0.05 | Higher resemblance to observed maize areas |
| some_empirical_support | 0.01 - 0.05 | Some resemblance to observed maize areas |
| low_empirical_support | 0.001 - 0.01 | Low resemblance to observed maize areas |
| minimal_empirical_support | < 0.001 | Minimal resemblance to observed maize areas |

**Interpretation note**: These values represent similarity to environmental patterns where WorldCereal detected maize in 2021. The ML model had weak predictive performance and is not used to calculate the agronomic suitability score.

## Output Data

`data/processed/recommendations/crop_recommendations_250m.parquet`:
- 75,327 cells
- Best/2nd/3rd crop with scores
- Ranking margin and confidence
- Evidence completeness
- Maize ML evidence (raw score + category)
