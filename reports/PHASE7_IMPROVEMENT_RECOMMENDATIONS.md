# Phase 7 — Improvement Recommendations

See `data/processed/decision_support/crop_improvement_potential_250m.parquet` for full table.

## Factor Classification

### Soil pH (manageable)
- Soil pH can be adjusted through agronomic amendment practices (lime for acidic soils, gypsum/sulfur for alkaline soils).
- Action: Soil testing recommended. Lime application for acidic soils (dolomite or agricultural lime). Sulfur or gypsum for alkaline soils. Response time: 1-2 cropping seasons.
- Source: TNAU Agritech Portal / ICAR Soil Health Guidelines
- Limitations: Magnitude of adjustment depends on soil buffering capacity, initial pH, and amendment quality. Extreme pH (>9 or <4) may require extended multi-season management.

### Rainfall (conditionally_manageable)
- Rainfall deficit may potentially be mitigated through irrigation where water resources and local agronomic practice permit. Rainfall excess may be managed through drainage.
- Action: Assess local irrigation infrastructure. Where available, supplemental irrigation during critical growth stages can partially compensate for rainfall variability. Drainage management for excess moisture.
- Source: TNAU Agritech Portal / ICAR Water Management
- Limitations: Cannot alter regional precipitation patterns. Irrigation requires water source, infrastructure, and economic feasibility. This is not a recommendation to change rainfall.

### Soil Texture (structural)
- Soil texture (sand/clay/silt proportions) is a fundamental soil property that cannot be practically altered at field scale.
- Action: Manage organic matter to improve soil structure within the existing texture class. Use mulching and cover crops to enhance water holding in sandy soils or drainage in clay soils.
- Source: TNAU Agritech Portal / ICAR Soil Science Division
- Limitations: Texture class is essentially permanent. Organic matter management improves structure but does not change the textural class itself.

### Slope (structural)
- Terrain slope is a geological/topographic feature that cannot be practically modified for agriculture.
- Action: Adapt farming practices to existing terrain: terracing for moderate slopes, contour farming, mulching to reduce erosion. No recommendation to change terrain.
- Source: ICAR Soil and Water Conservation Guidelines
- Limitations: Slope is permanent. Terracing is capital-intensive and only feasible for moderate slopes. Steep slopes (>15 deg) may be unsuitable for annual crops.

### Temperature (structural)
- Regional temperature regime is determined by climate, elevation, and season. Cannot be practically modified at field scale.
- Action: Select crop varieties adapted to the local temperature regime. Adjust planting dates to align favorable growth stages with favorable temperatures.
- Source: TNAU Agrometeorology / FAO Ecocrop
- Limitations: Temperature is not controllable at field scale for open-field agriculture. Microclimate modifications (shelterbelts, mulching) have marginal effects on air temperature.

