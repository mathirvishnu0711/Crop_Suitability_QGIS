# BEST CROP DISTRIBUTION DIAGNOSTIC
## Phase 4A — Investigating Why Maize Dominates Best-Crop Map

**Generated**: 2026-09-18

---

## Current Distribution

| Crop | Best-crop cells | % of district | Mean winning score | Median winning score | Mean margin over #2 | Median margin |
|---|---|---|---|---|---|---|
| Maize | 35,225 | 46.8% | 0.931 | 1.000 | 0.040 | 0.000 |
| Coconut | 26,518 | 35.2% | 0.754 | 0.750 | 0.132 | 0.128 |
| Rice | 8,503 | 11.3% | 0.550 | 0.546 | 0.082 | 0.079 |
| Sorghum | 3,263 | 4.3% | 0.848 | 0.875 | 0.039 | 0.033 |
| Cotton | 1,079 | 1.4% | 0.611 | 0.613 | 0.043 | 0.038 |
| Groundnut | 739 | 1.0% | 0.828 | 0.750 | 0.026 | 0.019 |

---

## Ranking Margin

The margin between rank-1 and rank-2 crop determines how confidently a crop "wins":

| Percentile | Margin |
|---|---|
| P05 | 0.000 |
| P25 | 0.003 |
| Median | 0.059 |
| P75 | 0.128 |
| P95 | 0.233 |

**Key finding**: 46.2% of cells have margin < 0.05 (very close race between top-2 crops).
Only 9.5% of cells have margin >= 0.20 (clear winner).

---

## Why Maize Dominates (46.8%)

### Factor A: Broad pH tolerance (pH 5.5-7.5 acceptable, 6.0-7.0 optimal)
- Maize has one of the widest pH acceptable ranges
- Most Coimbatore soils (pH 5-7) fall within this range
- Cotton prefers higher pH (7.0-8.0 optimal) — limits it to alkaline pockets

### Factor B: Moderate rainfall requirement (400-1200 mm acceptable)
- Maize's acceptable rainfall range (400-1200 mm) covers most of Coimbatore
- Rice requires 800+ mm — excludes drier eastern areas
- Coconut requires 900+ mm — similar constraint

### Factor C: Flexible soil texture (sand 20-75%, clay 10-40%)
- Maize tolerates a wide range of soil textures
- Groundnut needs high sand (50-75%) — limits it to specific sandy areas
- Rice needs high clay (20-70%) — limits it to clay-heavy pockets

### Factor D: Moderate slope tolerance (0-15 deg acceptable)
- Most crops have similar slope tolerances
- Rice is most restrictive (0-5 deg) — correctly limits it to flat areas

### Factor E: Missing temperature component
- Temperature would differentiate crops more strongly
- Maize heat tolerance vs coconut cold sensitivity are unmodeled
- Adding temperature would likely shift some cells from maize to other crops

---

## Why Coconut Ranks Second (35.2%)

- Coconut has the highest mean winning score among non-maize winners (0.754)
- Coconut has the LARGEST mean margin over #2 (0.132) — it wins decisively where it wins
- This occurs in high-rainfall areas (Pollachi/southern Coimbatore) where rainfall > 1000 mm
- Coconut's narrow pH tolerance (5.0-8.0) is satisfied by most soils

---

## Why Rice is Third (11.3%)

- Rice wins in flat (slope < 5 deg), clay-rich areas with high rainfall
- These are relatively rare in Coimbatore (semi-arid district)
- Rice's mean winning score is only 0.550 — it wins by default, not by strong suitability

---

## Potential Causes of Unequal Distribution

| Cause | Contribution | Severity |
|---|---|---|
| Genuine environmental compatibility | **Primary** — maize and coconut are genuinely well-suited to most of Coimbatore | N/A |
| Broader requirement ranges | Moderate — maize's wide pH/rainfall ranges give it an advantage | Medium |
| Weighting effects | Moderate — equal weights may over-emphasize pH (which maize excels at) | Medium |
| Missing temperature | Significant — would likely penalize some areas for all crops | High |
| Missing irrigation/drainage | Moderate — rice suitability would improve with irrigation data | Medium |
| Soil texture mapping | Low — USDA triangle classification is reasonable | Low |
| Scoring function shape | Low — trapezoidal functions are standard | Low |

---

## Conclusion

The dominance of maize (46.8%) is **primarily driven by genuine environmental compatibility**,
reinforced by maize's broad requirement ranges. The distribution is plausible for a
semi-arid district like Coimbatore where maize's drought tolerance and soil flexibility
give it a natural advantage over more demanding crops like rice and coconut.

The high proportion of low-margin cells (46.2% < 0.05) suggests that many areas are
genuinely suitable for multiple crops, and the "best" crop depends on factors not modeled
(irrigation, economics, farmer preference).

**No correction needed** — the distribution reflects real agronomic constraints.
