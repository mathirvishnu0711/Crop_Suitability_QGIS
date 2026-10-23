# SOIL DEPTH RECOMMENDATION

**Generated**: 2026-09-15

---

## Current Approach

Phase 2 uses **0-5cm surface layer only** from SoilGrids.

## Recommendation

For crop suitability modeling:

1. **Primary**: Use 0-5cm layer (current approach)
   - Most relevant for seed germination and early growth
   - Available for all soil properties

2. **Future enhancement**: Consider combining 0-5cm + 5-15cm + 15-30cm
   - Weight by depth: 0-5cm (50%), 5-15cm (30%), 15-30cm (20%)
   - Would provide more representative root zone profile
   - Requires additional WCS downloads

## Decision

**Current**: 0-5cm only (sufficient for initial model)
**Future**: Multi-depth weighting if model performance needs improvement
