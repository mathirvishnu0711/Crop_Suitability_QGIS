# PHASE 5 CROP CALENDAR AUDIT

**Date**: 2026-09-19
**Source**: TNAU Agritech Portal (https://agritech.tnau.ac.in/)
**Corrected**: Sorghum rabi entry removed (not supported by TNAU Coimbatore source)

## Validated Entries

| Crop | Season | Sowing Start | Sowing End | Duration (days) | Harvest | Relevance |
|---|---|---|---|---|---|---|
| Rice | Kharif | June | July | 120-150 | Oct-Nov | High |
| Rice | Rabi | October | November | 110-140 | Feb-Mar | Moderate |
| Maize | Kharif | June | July | 80-110 | Sep-Oct | Very High |
| Maize | Rabi | October | November | 75-100 | Jan-Feb | High |
| Maize | Summer | February | March | 70-90 | May-Jun | Moderate |
| Cotton | Kharif | June | July | 150-180 | Nov-Jan | High |
| Cotton | Rabi | October | November | 120-150 | Feb-Mar | Moderate |
| Cotton | Summer | February | March | 120-150 | Jun-Jul | Low-Moderate |
| Groundnut | Kharif | June | July | 90-120 | Sep-Oct | High |
| Groundnut | Rabi | October | November | 85-110 | Jan-Feb | High |
| Sorghum | Kharif | July | July | 90-120 | Sep-Oct | Moderate |
| Coconut | Perennial | June | Sept | 3650 | Year-round | High |

## September 2026 Calendar Status

| Crop | In Window? | Calendar Factor | Next Window | Source |
|---|---|---|---|---|
| Maize | NO | 0.3 | Month 10 (Rabi) | TNAU: Kharif Jun-Jul, Rabi Oct-Nov, Summer Feb-Mar |
| Groundnut | NO | 0.3 | Month 10 (Rabi) | TNAU: Kharif Jun-Jul, Rabi Oct-Nov |
| Cotton | NO | 0.3 | Month 10 (Rabi) | TNAU: Kharif Jun-Jul, Rabi Oct-Nov, Summer Feb-Mar |
| Sorghum | NO | 0.3 | Month 7 (Kharif) | TNAU: Kharif Jul-Jul only |
| Rice | NO | 0.3 | Month 10 (Rabi) | TNAU: Kharif Jun-Jul, Rabi Oct-Nov |
| Coconut | YES | 1.0 | Month 6 (Perennial) | TNAU: Planting Jun-Sep, perennial |

## Multiple-Season Support

| Crop | Seasons | Engine Preserves All? |
|---|---|---|
| Maize | Kharif, Rabi, Summer | YES |
| Groundnut | Kharif, Rabi | YES |
| Cotton | Kharif, Rabi, Summer | YES |
| Sorghum | Kharif only | YES (single season) |
| Rice | Kharif, Rabi | YES |
| Coconut | Perennial | YES |

## Correction Applied

**Sorghum Rabi**: Removed from planting_windows.json and script hardcoded dict.
- Reason: TNAU Coimbatore source only lists sorghum for Kharif (July sowing)
- Previous error: sorghum had spurious rabi entry (Oct-Nov) not supported by authoritative source
- Impact: sorghum next window changed from "Month 10 (rabi)" to "Month 7 (kharif)"
- All outputs regenerated with corrected calendar

## Validated Output

- `data/knowledge/crop_calendar_validated.csv`
- `data/knowledge/planting_windows.json`
- `scripts/phase5_seasonal_engine.py` (hardcoded dict corrected)
