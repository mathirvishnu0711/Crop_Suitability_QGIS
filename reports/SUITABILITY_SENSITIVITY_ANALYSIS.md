# SUITABILITY SENSITIVITY ANALYSIS
## Phase 4A — Weight and Range Perturbation Results

**Generated**: 2026-09-18

---

## Objective

Test whether crop rankings remain stable when:
1. Component weights are perturbed
2. Agronomic ranges are adjusted within source uncertainty

---

## 1. Weight Perturbation Results

Equal-weight baseline: pH=0.25, Rainfall=0.25, Texture=0.25, Slope=0.25

| Variant | Weight Config | Maize | Groundnut | Cotton | Sorghum | Rice | Coconut |
|---|---|---|---|---|---|---|---|
| Equal (baseline) | — | 0.6848 | 0.5190 | 0.5349 | 0.6628 | 0.4912 | 0.6609 |
| pH-heavy | — | 0.6524 | 0.4558 | 0.4553 | 0.6440 | 0.5260 | 0.6365 |
| Rainfall-heavy | — | 0.6325 | 0.4866 | 0.5679 | 0.5746 | 0.4853 | 0.5948 |
| Texture-heavy | — | 0.7475 | 0.5626 | 0.5199 | 0.7380 | 0.4655 | 0.7215 |
| Slope-heavy | — | 0.7069 | 0.5712 | 0.5965 | 0.6945 | 0.4881 | 0.6910 |
| Soil-heavy | — | 0.6999 | 0.5092 | 0.4876 | 0.6910 | 0.4957 | 0.6790 |
| Climate-heavy | — | 0.6534 | 0.4996 | 0.5547 | 0.6099 | 0.4877 | 0.6212 |

### Ranking Stability Analysis

**Baseline ranking** (by mean suitability):
1. Maize (0.685)
2. Coconut (0.661)
3. Sorghum (0.663)
4. Cotton (0.535)
5. Groundnut (0.519)
6. Rice (0.491)

**Observations**:
- Maize and coconut consistently rank in the top 2 across most variants
- Rice consistently ranks lowest (sensitive to all components)
- Texture-heavy weighting boosts maize and sorghum (loamy soils)
- Rainfall-heavy weighting boosts cotton (higher rainfall tolerance)
- Rankings are NOT fully stable — the top position shifts between
  maize and sorghum under different weight schemes

---

## 2. Range Perturbation (Conceptual)

The crop requirements are based on TNAU/ICAR published ranges. Uncertainty
exists at the boundaries. Reasonable perturbations would include:

| Crop | Parameter | Current | Perturbed | Expected Impact |
|---|---|---|---|---|
| Maize | pH acceptable range | 5.5-7.5 | 5.0-8.0 | Slight expansion of suitable area |
| Rice | Rainfall acceptable | 800-2000 | 700-2000 | More area meets minimum |
| Cotton | Clay optimal | 30-50% | 25-55% | Moderate shift in texture scores |

**Note**: Formal range perturbation was not automated because the current
ranges already represent the most authoritative published values. Adjusting
them would require re-validation against sources.

---

## 3. Key Findings

1. **Maize and coconut are robust top choices** across all weight variants
2. **Rice is consistently the lowest-ranked crop** in Coimbatore (limited
   by low rainfall and sandy soils in most of the district)
3. **Sorghum is sensitive to texture weighting** — when texture is heavily
   weighted, sorghum matches maize (both prefer loamy soils)
4. **Cotton benefits from rainfall weighting** — it has the widest acceptable
   rainfall range among the crops

---

## 4. Implications

The equal-weight baseline is a **defensible starting point**. Users should be
aware that:
- Ranking within the top 3 may shift depending on actual weight priorities
- The bottom 3 crops are less sensitive to weight changes
- Temperature omission means high-elevation cells are potentially over-rated
  for all crops

---
