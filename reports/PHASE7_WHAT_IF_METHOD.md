# Phase 7 — What-If Analysis Method

## Architecture

### Two Scenario Types

**Type A — Crop Substitution**
Compare two crops at the same location without altering environmental conditions.
Uses pre-computed Phase 4A+ component scores.

**Type B — Environmental Scenario**
Create a hypothetical copy of the location with modified environmental variables.
Recomputes component scores using the same Phase 4A+ rule functions.

## Scoring System

Identical to Phase 4A+:
- 5 components: pH, rainfall, texture, slope, temperature
- Equal weights (0.2 each)
- Trapezoidal membership functions
- Composite = mean(components)

## Factor Classification

| Factor | Category | Modifiable? |
|--------|----------|-------------|
| Soil pH | Manageable | Yes (lime/sulfur amendment) |
| Rainfall | Conditionally manageable | Partially (irrigation where available) |
| Soil Texture | Structural | No (permanent soil property) |
| Slope | Structural | No (terrain feature) |
| Temperature | Structural | No (climate regime) |

## Context Variables

Nitrogen, organic carbon, CEC, bulk density, and elevation are available as contextual soil information but are NOT currently included in the Phase 4A+ suitability score. They are reported as context, not as actionable improvement targets within the current scoring model.

## Improvement Potential

Computed as: theoretical score if one component were optimized to 1.0.
This is "theoretical rule-based improvement potential", NOT "expected real-world improvement".

## Limitations

- Does not predict yield or economic outcomes
- Does not account for implementation cost or feasibility
- Does not predict real-world effects of management interventions
- Multi-variable scenarios may not capture real-world interactions
