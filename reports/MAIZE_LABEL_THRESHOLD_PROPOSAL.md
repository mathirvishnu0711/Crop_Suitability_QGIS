# Maize Label Threshold Proposal

## Source

- **Product**: WorldCereal 2021 tc-maize-second
- **AEZ**: 11047 (Southern India)
- **Season**: May 17 - October 12, 2021
- **Resolution**: ~10m aggregated to 250m

## Maize Fraction Distribution

| Range | Count | Percentage |
|-------|-------|------------|
| 0 | 74,496 | 98.9% |
| >0 to 0.1 | 747 | 1.0% |
| 0.1 to 0.3 | 72 | 0.1% |
| 0.3 to 0.5 | 9 | 0.01% |
| 0.5 to 0.7 | 2 | <0.01% |
| >0.7 | 1 | <0.01% |
| **Total** | **75,327** | **100%** |

## Confidence Distribution (cells with maize > 0)

- Mean confidence: 177.5 (includes 254 = non-maize in band 2)
- Min confidence: 18.2
- Max confidence: 254.0
- Cells with confidence >= 50: 810
- Cells with confidence >= 70: 785
- Cells with confidence >= 90: 748

## Threshold Strategies Tested

### Strategy A: Conservative

**Criteria**:
- STRONG_POSITIVE: maize_fraction >= 0.3 AND confidence >= 70
- WEAK_POSITIVE: maize_fraction >= 0.1 AND < 0.3 AND confidence >= 50
- STRONG_NEGATIVE: maize_fraction == 0 AND (temp_crop > 0.1 OR active_cropland > 0.1)
- UNKNOWN: everything else

**Results**:
- Strong positive: 4 (0.0%)
- Weak positive: 69 (0.1%)
- Strong negative: 21,708 (28.8%)
- Unknown: 53,546 (71.1%)

**Assessment**: Too restrictive. Only 4 strong positives.

### Strategy B: Balanced (RECOMMENDED)

**Criteria**:
- STRONG_POSITIVE: maize_fraction >= 0.3 AND confidence >= 50
- WEAK_POSITIVE: maize_fraction > 0 AND < 0.3
- STRONG_NEGATIVE: maize_fraction == 0 AND (temp_crop > 0.05 OR active_cropland > 0.05)
- UNKNOWN: everything else

**Results**:
- Strong positive: 5 (0.0%)
- Weak positive: 819 (1.1%)
- Strong negative: 26,226 (34.8%)
- Unknown: 48,277 (64.1%)

**Assessment**: Good balance. 824 labeled positives, 26,226 labeled negatives.

### Strategy C: Inclusive

**Criteria**:
- STRONG_POSITIVE: maize_fraction >= 0.5 AND confidence >= 70
- WEAK_POSITIVE: any maize > 0
- STRONG_NEGATIVE: maize_fraction == 0 AND source_valid_fraction > 0.5
- UNKNOWN: everything else

**Results**:
- Strong positive: 0 (0.0%)
- Weak positive: 828 (1.1%)
- Strong negative: 74,496 (98.9%)
- Unknown: 3 (0.0%)

**Assessment**: Too many negatives, no strong positives.

## Recommended Strategy

**Strategy B (Balanced)** is recommended because:
1. Provides 824 labeled positive cells (819 weak + 5 strong)
2. Provides 26,226 labeled negative cells (agricultural areas)
3. Unknown cells (64.1%) can be used for unlabeled learning
4. Thresholds are scientifically grounded in WorldCereal confidence semantics

## Confidence Semantics

WorldCereal confidence (0-100) represents the probability that a pixel is maize. Values:
- 0: No confidence (not classified)
- 1-49: Low confidence
- 50-69: Moderate confidence
- 70-89: High confidence
- 90-100: Very high confidence

The current file has confidence values 1-99 for classified pixels, plus 254 for non-maize pixels. The 254 values inflate the mean confidence when not properly masked.

## Notes

1. Strong positives are rare because most maize fields are small and fragmented at 10m resolution
2. The 250m aggregation dilutes small maize patches
3. Year mismatch (2021 vs 2024-25) affects comparison with official statistics
4. Second season only (May-Oct) - official statistics include all seasons
