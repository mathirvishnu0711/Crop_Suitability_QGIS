# PHASE 5B — TEMPORAL RECOMMENDATION LOGIC

**Date**: 2026-09-19
**Reference Month**: September 2026

## Changes from Phase 5

### 1. Year-Rollover in Planting Windows

Every next planting window now includes the correct year:
- Maize: Oct-Nov 2026 (Rabi)
- Groundnut: Oct-Nov 2026 (Rabi)
- Cotton: Oct-Nov 2026 (Rabi)
- Sorghum: Jul 2027 (Kharif — year rollover to 2027)
- Rice: Oct-Nov 2026 (Rabi)
- Coconut: Jun-Sep 2027 (next perennial window)

### 2. IN_WINDOW vs OUTSIDE_WINDOW Distinction

| Crop | Status | Current Window |
|---|---|---|
| Maize | OUTSIDE_WINDOW | None |
| Groundnut | OUTSIDE_WINDOW | None |
| Cotton | OUTSIDE_WINDOW | None |
| Sorghum | OUTSIDE_WINDOW | None |
| Rice | OUTSIDE_WINDOW | None |
| Coconut | IN_WINDOW | Jun-Sep 2026 |

### 3. Three Separate Questions

A. **Long-term best crop** — Phase 4C agronomic suitability (unchanged)
B. **Current-season environmental score** — Phase 5 seasonal score (includes 20% calendar component)
C. **Best crop to plant NOW** — Only crops with `plant_now_eligible = TRUE`

### 4. Plant-Now Map

- `best_annual_crop_plant_now_2026_09_250m.tif`
- September 2026: ALL NoData (no annual crop in sowing window)
- Annual crops: only compete when `plant_now_eligible = TRUE`
- Coconut handled separately as perennial establishment

### 5. Updated Output Table Fields

- `crop_type`: "annual" or "perennial"
- `plant_now_eligible`: boolean
- `planting_status`: "IN_WINDOW" or "OUTSIDE_WINDOW"
- `current_window_status`: formatted window or "None"
- `current_window_start`, `current_window_end`: month numbers
- `next_window_start_month`, `next_window_end_month`: month numbers
- `next_window_year`: year (handles rollover)
- `next_season_name`: "Kharif", "Rabi", "Summer", "Perennial"
- `next_window_label`: "Oct-Nov 2026" etc.

### 6. Calendar Does Not Distort Land Suitability

- Phase 4C agronomic scores remain unchanged
- 20% calendar component stays in seasonal score but is clearly documented
- Seasonal score never replaces long-term agronomic suitability

## Validated Behavior (September 2026)

| Crop | plant_now_eligible | next_window | year |
|---|---|---|---|
| Maize | false | Oct-Nov | 2026 |
| Groundnut | false | Oct-Nov | 2026 |
| Cotton | false | Oct-Nov | 2026 |
| Sorghum | false | Jul | 2027 |
| Rice | false | Oct-Nov | 2026 |
| Coconut | true (perennial) | Jun-Sep | 2027 |

## Automated Validation: ALL PASSED
