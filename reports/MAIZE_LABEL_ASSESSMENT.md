# MAIZE LABEL ASSESSMENT
## ESA WorldCereal Maize Product for Coimbatore

**Generated**: 2026-09-15

---

## 1. Does the dataset explicitly identify maize?

**YES.** WorldCereal provides explicit maize classification products:

- **tc-maize-main**: Main maize season (Northern hemisphere temperate)
- **tc-maize-second**: Second maize season (tropical regions)

Coimbatore falls in AEZ 11047, which has both maize seasons defined:
- tc-maize-main: SOS=298 (Oct 25), EOS=142 (May 22)
- tc-maize-second: SOS=137 (May 17), EOS=285 (Oct 12)

The **tc-maize-second** product is the relevant one for Coimbatore's tropical climate.

---

## 2. Does it cover Coimbatore?

**YES.** AEZ 11047 bounding box:
- Longitude: 76.81°E to 83.82°E
- Latitude: 4.43°N to 13.57°N
- Coimbatore (76.95°E, 11.0°N) is within this zone

---

## 3. How many maize-positive pixels occur?

**Cannot be determined without downloading the data.**

The Zenodo download (6.6 GB ZIP file) timed out during download. The file contains GeoTIFFs for all AEZs, and AEZ 11047 would need to be extracted.

To determine maize-positive pixel count:
1. Download WorldCereal_2021_tc-maize-second_maize_classification.zip from Zenodo
2. Extract the file: 11047_tc-maize-second_maize_classification_*.tif
3. Clip to Coimbatore district boundary
4. Count pixels with value=100 (maize positive)

---

## 4. What year/season does it represent?

**Year**: 2021
**Season**: tc-maize-second (main maize season for tropical regions)
**Date range**: Approximately May-October 2021

---

## 5. What confidence information exists?

**YES.** WorldCereal provides confidence layers:
- tc-maize-second_maize_confidence: 0-100 confidence score
- Available as separate GeoTIFF file

The confidence layer indicates the model's certainty in the classification.

---

## 6. Can it support a defensible maize-vs-non-maize model?

**POTENTIALLY YES**, with caveats:

**Strengths**:
- 10m resolution (much finer than our 250m grid)
- Binary maize classification with confidence
- Validated product (global accuracy ~85-90%)
- Covers Coimbatore region

**Limitations**:
- Single year (2021) — no multi-year training data
- Binary mask (maize vs non-maize within temporary crops only)
- Requires aggregation from 10m to 250m
- May miss maize grown outside the defined season window
- Perennial crops (coconut, banana) excluded from classification

---

## 7. What limitations would apply?

1. **Temporal limitation**: Only 2021 data available; may not represent typical maize distribution
2. **Definition limitation**: WorldCereal defines "temporary crops" — perennial crops are excluded
3. **Season limitation**: Maize must be grown within the defined season window (May-Oct for tc-maize-second)
4. **Resolution aggregation**: 10m to 250m aggregation introduces mixed pixels
5. **Accuracy limitation**: Global accuracy ~85-90%; local accuracy for Coimbatore unknown
6. **Coverage limitation**: Only captures maize within temporary crop areas; missed in mixed perennial systems

---

## Recommendation

WorldCereal maize product is the **strongest available spatial label source** for Coimbatore maize. However:

- It represents a **single year snapshot** (2021)
- It should be used as **training signal** with appropriate uncertainty
- Confidence layer should be used to weight training samples
- The product should be aggregated to 250m as **fraction/continuous** value, not binary
- Cross-validation with district statistics (18,578 ha) recommended

**Feasibility**: MODERATE-HIGH
**Label strength**: B (good remote-sensing crop label)
