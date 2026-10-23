# SUITABILITY CLASSIFICATION METHOD
## Phase 4A — Mapping Continuous Scores to Suitability Classes

**Generated**: 2026-09-18

---

## Continuous Score

The agronomic suitability engine produces a continuous score in [0, 1] for each crop
at each 250m cell. This is a **suitability INDEX**, not a probability.

## Classification Scheme

Adapted from the FAO Framework for Land Suitability (1976), with simplified thresholds
appropriate for a rule-based index:

| Class | Score Range | FAO Equivalent | Interpretation |
|---|---|---|---|
| Highly Suitable (S1) | 0.80 - 1.00 | S1 | All major factors within optimal range |
| Suitable (S2) | 0.60 - 0.79 | S2 | Most factors within optimal range; minor limitations |
| Moderately Suitable (S3) | 0.40 - 0.59 | S3 | Some factors outside optimal but within acceptable |
| Marginally Suitable (S4) | 0.20 - 0.39 | S4 | Multiple factors near acceptable boundaries |
| Unsuitable (N) | 0.00 - 0.19 | N | One or more major factors outside acceptable range |

## FAO Adaptation Notes

The original FAO S1-S3/N system considers:
- Soil suitability (physical + chemical)
- Climate suitability
- Terrain suitability
- Water availability

Our adaptation uses 4 components (pH, rainfall, texture, slope) with equal
weighting, producing a composite index. The class boundaries are chosen to
roughly correspond to FAO intensity levels, but should NOT be interpreted
as formal FAO land suitability classes.

## Important Caveats

1. **This is an index, not a prediction**: A score of 0.91 means
   "high agronomic compatibility according to the rule framework,"
   NOT "91% probability of success."

2. **Missing temperature**: Since temperature is not spatially scored,
   a cell may score high on available components but be climatically
   unsuitable (e.g., high-elevation Western Ghats where temperature
   is too low).

3. **Equal weighting**: The classification boundaries are less meaningful
   if optimal weights differ substantially from equal.

---
