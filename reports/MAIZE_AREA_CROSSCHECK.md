# Maize Area Cross-Check

## Official Statistics

- **Source**: TN DES 2024-25 (Coimbatore District Website)
- **Maize area**: 18,578 hectares
- **Year**: 2024-25
- **Scope**: Annual (all maize seasons)

## WorldCereal Estimates

### Method 1: Any Maize > 0

- **Cells**: 831
- **Area**: 5,193.8 hectares
- **Difference**: -72.0% (underestimate)

### Method 2: Sum of Fractions

- **Area**: 223.5 hectares
- **Difference**: -98.8% (severe underestimate)

### Method 3: Maize Fraction >= 0.1

- **Cells**: 84
- **Area**: 525.0 hectares
- **Difference**: -97.2% (severe underestimate)

## Analysis

### Why the Large Difference?

1. **Year mismatch**: WorldCereal=2021, Official=2024-25
   - Maize area can vary significantly between years
   - Climate conditions, market prices, and policy affect planting decisions

2. **Season mismatch**: 
   - WorldCereal: tc-maize-second (May-October only)
   - Official: Annual (includes all maize seasons)
   - Coimbatore may have multiple maize seasons

3. **Classification accuracy**:
   - WorldCereal 10m resolution may miss small or fragmented maize fields
   - Mixed pixels at field edges
   - Cloud cover or satellite data gaps

4. **Boundary differences**:
   - WorldCereal AOI slightly different from verified district boundary
   - Some maize areas near boundary may be excluded

5. **Method 2 severe underestimate**:
   - Most cells have very low maize fractions (< 0.1)
   - Sum of fractions captures total maize area across all cells
   - Indicates maize is sparse and fragmented in this region

## Conclusion

The WorldCereal maize classification significantly underestimates official maize area. This is expected due to:
- Different years (2021 vs 2024-25)
- Single season vs annual statistics
- Classification limitations at 10m resolution

**For ML training purposes**: The WorldCereal labels are still valuable as they provide spatially explicit maize locations, even if they don't capture the full extent. The relative spatial pattern is more important than absolute area for suitability modeling.

**Recommendation**: Use WorldCereal labels as-is for spatial pattern training. Do not scale or adjust to match official statistics.
