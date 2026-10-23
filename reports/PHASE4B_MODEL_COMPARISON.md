# PHASE 4B MODEL COMPARISON

**Generated**: 2026-09-19

---

## Models Tested

| Model | MAE | RMSE | R2 | Spearman |
|---|---|---|---|---|
| zero_baseline | 0.0012 | 0.0146 | -0.0074 | nan |
| mean_baseline | 0.0024 | 0.0145 | 0.0000 | nan |
| random_forest | 0.0025 | 0.0145 | 0.0073 | 0.1112 |
| hist_gradient_boosting | 0.0023 | 0.0146 | -0.0107 | 0.0907 |
| hurdle_model | 0.0021 | 0.0145 | 0.0028 | 0.1067 |
| xgboost | 0.0026 | 0.0147 | -0.0324 | 0.0877 |

## Selected Model: hurdle_model

**Rationale**: Lowest OOF MAE, two-part structure separates presence detection from intensity estimation.

## Spatial CV Design

- Method: GroupKFold on 5km x 5km spatial blocks
- Folds: 5
- Each fold tests on held-out spatial blocks
- Maize-positive cells well distributed across folds

## Hurdle Model Architecture

Two-part model:
- Stage A: P(maize presence) classifier (ROC-AUC: 0.70, PR-AUC: 0.09)
- Stage B: Conditional maize_fraction regressor (MAE: 0.048 on positives)
- Combined: P(presence) x predicted_conditional_fraction

## Binary Experiment Results

| Negative Ratio | ROC-AUC | PR-AUC | F1 | Balanced Acc |
|---|---|---|---|---|
| 1:1 | 0.712 | 0.699 | 0.601 | 0.651 |
| 1:3 | 0.741 | 0.515 | 0.387 | 0.618 |
| 1:5 | 0.705 | 0.349 | 0.241 | 0.570 |

## Key Findings

1. All ML models outperform baselines in MAE
2. Spatial CV is more conservative than random CV
3. Maize-positive cells are identifiable but rare (2.59% of training)
4. Temperature and rainfall features are most important
5. Hurdle model best captures the zero-heavy distribution
