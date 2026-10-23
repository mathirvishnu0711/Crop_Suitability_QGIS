# SPATIAL VALIDATION PLAN
## Spatial Cross-Validation Strategy for Crop Classification

**Generated**: 2026-09-15

---

## Problem: Spatial Autocorrelation

Nearby 250m cells are **spatially autocorrelated** — they share similar environmental conditions. Random row-wise train/test splitting would cause:
- Training and test cells from the same neighborhood
- Inflated accuracy estimates
- Model that doesn't generalize to new geographic areas

---

## Recommended Strategy: Spatial Block Cross-Validation

### Approach

Divide Coimbatore district into **spatial blocks** (e.g., 5km × 5km grid). Use blocks as fold identifiers:
- Train on blocks from one region
- Test on blocks from a different region

### Block Size

| Block Size | Rationale |
|------------|-----------|
| 2.5km × 2.5km | 10 × 10 cells per block; minimum spatial separation |
| **5km × 5km** | **Recommended** — 20 × 20 cells per block; good balance |
| 10km × 10km | 40 × 40 cells per block; may reduce training data too much |

### Implementation

```
1. Create spatial grid of 5km × 5km blocks over Coimbatore district
2. Assign each 250m cell to its containing block
3. Use stratified block splitting:
   - 80% blocks for training
   - 20% blocks for testing
4. Ensure spatial separation between train/test blocks
```

### Fold Design

| Fold | Training Blocks | Test Blocks | Spatial Separation |
|------|----------------|-------------|-------------------|
| 1 | 80% of blocks | 20% of blocks | Minimum 1 block gap |
| 2 | Different 80% | Different 20% | Minimum 1 block gap |
| 3 | Different 80% | Different 20% | Minimum 1 block gap |
| 4 | Different 80% | Different 20% | Minimum 1 block gap |
| 5 | Different 80% | Different 20% | Minimum 1 block gap |

---

## Additional Validation Considerations

### 1. Temporal Holdout

- WorldCereal data is from 2021
- If multi-year data becomes available, hold out entire years for temporal validation

### 2. Taluk-Level Holdout

- Coimbatore has 11 taluks
- Hold out entire taluks for geographic generalization testing
- Tests whether model works in unseen administrative regions

### 3. Elevation-Based Stratification

- Western Ghats (high elevation) vs plains (low elevation)
- Ensure both are represented in training and test sets

---

## Metrics

| Metric | Purpose |
|--------|---------|
| Accuracy | Overall correct predictions |
| Precision | Of predicted maize, how many are truly maize? |
| Recall | Of true maize, how many are correctly identified? |
| F1-score | Harmonic mean of precision and recall |
| AUC-ROC | Discrimination ability across thresholds |
| Spatial autocorrelation of residuals | Check for spatial patterns in errors |

---

## Implementation Notes

1. Use `sklearn.model_selection.StratifiedGroupKFold` or custom spatial block CV
2. Block assignment should be based on cell coordinates, not row indices
3. Report both mean and std of cross-validation metrics
4. Map test predictions to identify spatial error patterns

---

## Conclusion

Spatial block cross-validation with 5km × 5km blocks is recommended. This ensures:
- No spatial overlap between train and test sets
- Realistic generalization estimates
- Identification of geographic error patterns
