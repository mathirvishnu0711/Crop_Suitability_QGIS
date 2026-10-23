# Phase 7 — Scenario Tests

## A. Low-pH location (cell=1292, crop=maize)

**Crop substitution:** maize=0.3948 vs groundnut=0.2923 (diff=-0.1026)
**Advice:** Maize has a meaningful advantage over Groundnut.

**Scenario:** override {'soil_ph': 6.5}
**Original:** 0.3948
**Scenario:** 0.5948
**Difference:** +0.2000
**Changed:** Soil pH
**Unchanged:** Rainfall, Soil Texture, Slope, Temperature

**Plant now:** False | No, September 2026 is outside the maize planting window. Next validated window: Oct-Nov 2026 (2026).

## B. Rainfall-limited location (cell=35668, crop=maize)

**Crop substitution:** maize=0.3333 vs groundnut=0.3333 (diff=+0.0000)
**Advice:** These crops are nearly tied under the current agronomic criteria.

**Scenario:** override {'rainfall': 700}
**Original:** 0.3333
**Scenario:** 0.6667
**Difference:** +0.3333
**Changed:** Rainfall
**Unchanged:** Soil pH, Soil Texture, Slope, Temperature

**Plant now:** False | No, September 2026 is outside the maize planting window. Next validated window: Oct-Nov 2026 (2026).

## C. Slope-limited location (cell=455, crop=rice)

**Crop substitution:** rice=0.5056 vs groundnut=0.4944 (diff=-0.0113)
**Advice:** These crops are nearly tied under the current agronomic criteria.

**Scenario:** override {'slope': 2.0}
**Original:** 0.5056
**Scenario:** 0.8390
**Difference:** +0.3333
**Changed:** Slope
**Unchanged:** Soil pH, Rainfall, Soil Texture, Temperature

**Plant now:** False | No, September 2026 is outside the rice planting window. Next validated window: Oct-Nov 2026 (2026).

## D. High-suitability location (cell=476, crop=maize)

**Crop substitution:** maize=1.0000 vs groundnut=0.9061 (diff=-0.0939)
**Advice:** Maize has a meaningful advantage over Groundnut.

**Scenario:** override {'soil_ph': 6.5}
**Original:** 1.0000
**Scenario:** 1.0000
**Difference:** +0.0000
**Changed:** 
**Unchanged:** Soil pH, Rainfall, Soil Texture, Slope, Temperature

**Plant now:** False | No, September 2026 is outside the maize planting window. Next validated window: Oct-Nov 2026 (2026).

## E. Closely ranked crops (cell=455, crop=maize)

**Crop substitution:** maize=0.6629 vs groundnut=0.4944 (diff=-0.1685)
**Advice:** Maize is substantially better suited than Groundnut.

**Plant now:** False | No, September 2026 is outside the maize planting window. Next validated window: Oct-Nov 2026 (2026).

## F. Large crop difference (cell=5441, crop=maize)

**Crop substitution:** maize=0.4066 vs groundnut=0.2800 (diff=-0.1266)
**Advice:** Maize has a meaningful advantage over Groundnut.

**Plant now:** False | No, September 2026 is outside the maize planting window. Next validated window: Oct-Nov 2026 (2026).

## All-Crop Comparison

- maize: 1.0000
- groundnut: 0.9061
- cotton: 1.0000
- sorghum: 0.8649
- rice: 0.6216
- coconut: 0.6667

## Context Variables (Not Rule Components)

Nitrogen, organic carbon, CEC, and bulk density are available as contextual soil information but are NOT included in the Phase 4A+ suitability score.
