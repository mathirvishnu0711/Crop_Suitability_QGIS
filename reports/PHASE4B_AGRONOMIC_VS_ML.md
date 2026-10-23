# PHASE 4B AGRONOMIC VS ML COMPARISON

**Generated**: 2026-09-19

---

## Correlation

- Spearman rank correlation: -0.1157
- Pearson correlation: -0.0894

## Agreement and Disagreement

- High agronomic (>0.7) but low ML (<0.2): 46,336 cells
  These areas have good agronomic conditions but environmental features
  do not resemble WorldCereal-observed maize locations. Possible reasons:
  irrigation, farmer preference, market access, or simply that the ML
  model has very weak predictive power.

- Low agronomic (<0.2) but high ML (>0.7): 0 cells

## Why the Negative Correlation

The weak negative correlation reflects:
1. **Agronomic suitability is high across most of the district** (mean=0.76)
2. **ML evidence is near-zero for almost all cells** (mean=0.002)
3. The tiny ML signal is concentrated in a few cells at district edges
4. These two layers answer fundamentally different questions

## Interpretation

The two layers answer different questions:
- Phase 4A+: "Does this location have suitable physical conditions for maize?"
- Phase 4B ML: "Does this location resemble where maize was actually observed?"

They are NOT combined in this phase. Phase 4C will integrate both.

## Farmers' decisions depend on

- Irrigation availability
- Market price and distance
- Government policy and subsidies
- Farmer preference and tradition
- Seed availability
- Economic factors
