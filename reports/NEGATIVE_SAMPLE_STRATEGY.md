# NEGATIVE SAMPLE STRATEGY
## Designing Defensible Negative Samples for Crop Classification

**Generated**: 2026-09-15

---

## Principle

Negative samples (absence of crop) must be **scientifically defensible**. Poor negative sample design can cause the model to learn "cropland vs non-cropland" rather than "crop suitability."

---

## Good Negatives

For maize-vs-non-maize classification, good negatives are:

### 1. Known Agricultural Pixels Without Maize

- Pixels classified as **active cropland** by WorldCereal
- But **NOT classified as maize** in the tc-maize-second product
- These represent areas where other crops are grown
- **Best source**: WorldCereal tc-maize-second active cropland mask minus maize mask

### 2. Cropland Pixels with Other Crop Evidence

- MapSPAM shows non-zero harvested area for other crops (cotton, rice, etc.)
- But MapSPAM shows zero/low maize area
- **Use with caution** due to MapSPAM's modelled nature

### 3. Seasonal Fallow Agricultural Land

- Known agricultural areas that are fallow in the observation period
- Can be identified from multi-temporal satellite imagery
- **Requires additional data** not currently available

---

## Poor Negatives

These should be **avoided**:

### 1. Urban/Built-up Areas

- Clearly non-agricultural
- Model would learn "urban vs rural" not "maize suitability"
- **Exclude**: Use WorldCover or similar to mask urban areas

### 2. Water Bodies

- Obviously non-agricultural
- No useful information for crop classification
- **Exclude**: Use permanent water masks

### 3. Dense Forest

- Non-agricultural land cover
- Spectrally very different from cropland
- **Exclude**: Use forest masks

### 4. Barren/Rocky Areas

- Non-agricultural
- No crop potential
- **Exclude**: Use land cover classification

---

## Recommended Negative Sample Design

### For Maize Binary Classification

**Positive samples**: WorldCereal maize=100 pixels within Coimbatore district

**Negative samples**: 
1. WorldCereal active_cropland=100 AND maize=0 pixels (agricultural non-maize)
2. This ensures the model learns "what makes maize different from other crops" rather than "what makes cropland different from forest"

**Unknown samples**: 
1. WorldCereal temporary_crops=0 pixels (non-agricultural land)
2. These should be excluded from training, not treated as negatives

---

## Sample Proportions

| Category | Description | Proportion |
|----------|-------------|------------|
| Positive | Maize present | ~10-30% of training |
| Negative (agricultural) | Cropland without maize | ~30-50% of training |
| Excluded | Non-cropland, unknown | Not used for training |

---

## Implementation

1. Download WorldCereal tc-maize-second for AEZ 11047
2. Clip to Coimbatore district
3. Aggregate to 250m grid
4. Identify:
   - Maize positive cells (fraction > threshold)
   - Agricultural negative cells (cropland=1, maize=0)
   - Unknown cells (no data or non-cropland)
5. Use only positive and agricultural negative cells for training

---

## Key Principle

**The model should learn to distinguish maize from other crops, not maize from non-agricultural land.**

This requires careful negative sample selection from known agricultural areas where maize is absent.
