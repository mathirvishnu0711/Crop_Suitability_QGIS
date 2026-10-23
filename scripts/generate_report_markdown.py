# -*- coding: utf-8 -*-
"""
Generates the complete, rigorous academic project report in Markdown format:
reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md
"""

import os

OUTPUT_MD = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\reports\Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md"

def generate_markdown():
    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        # Title and Metadata
        f.write("# Machine Learning-Based Crop Suitability Prediction for Coimbatore District, Tamil Nadu\n\n")
        f.write("## An Integrated Geospatial Decision-Support System for Multi-Crop Suitability Assessment, Seasonal Planning, and Explainable Agronomic Intelligence\n\n")
        f.write("**Academic Technical Project Report**  \n")
        f.write("**Program:** Integrated M.Sc. Artificial Intelligence and Machine Learning  \n")
        f.write("**Study Location:** Coimbatore District, Tamil Nadu, India  \n")
        f.write("**Project Repository:** `crop_suitability_coimbatore`  \n")
        f.write("**Date:** September 2026  \n\n")
        f.write("---\n\n")

        # 1. Abstract
        f.write("## 1. Abstract\n\n")
        f.write(
            "Agricultural land use planning in ecologically diverse and semi-arid regions requires objective, "
            "site-specific crop compatibility evaluation. In Coimbatore District, Tamil Nadu, agricultural decision-making "
            "is challenged by significant micro-climatic gradients, variable soil fertility, and complex terrain spanning "
            "from the eastern plains to the Western Ghats. This project develops an end-to-end geospatial decision-support "
            "system (DSS) for multi-crop suitability assessment at a high-resolution 250 m spatial grid. Harmonizing data "
            "from Copernicus DEM GLO-30, ISRIC SoilGrids 250m, CHIRPS 10-year precipitation climatology (2015–2024), WorldClim 2.1 "
            "thermal climatology, and Tamil Nadu Agricultural University (TNAU) agronomic guidelines, an authoritative 31-feature "
            "spatial database was constructed across 75,327 district cells in projected coordinate system EPSG:32643 (UTM Zone 43N). "
            "The primary recommendation engine implements transparent, piecewise trapezoidal membership functions across five "
            "equal-weighted agronomic components (soil pH, rainfall, soil texture, slope, and growing-season temperature) for six "
            "economically vital crops: Maize, Groundnut, Cotton, Sorghum, Rice, and Coconut. An experimental machine-learning hurdle "
            "model was investigated for satellite-derived maize occurrence using ESA WorldCereal 2021 labels under 5 km spatial "
            "block cross-validation. Due to weak explanatory power (out-of-fold R² = 0.0028, Spearman ρ = 0.1067), empirical fusion was "
            "explicitly disabled, preserving transparent agronomic logic as the primary recommendation source. The system delivers "
            "ranked crop suitability, ranking margins, planting-window seasonal intelligence, what-if scenario simulation, "
            "and a domain-constrained conversational assistant (CropBot), fully integrated across a FastAPI backend, a React/TypeScript "
            "dashboard, and a PyQGIS desktop plugin with 3D visualization. Across the district, 71,915 cells (95.5%) achieved full "
            "environmental validity. Key limitations include 4.5% soil missingness, downscaled climate resolution, absence of continuous "
            "phosphorus/potassium layers, and the assessment of potential land suitability rather than crop yield.\n\n"
        )
        f.write("**Keywords:** Geospatial Decision Support, Agronomic Crop Suitability, Coimbatore District, Multi-Criteria Evaluation, Machine Learning Hurdle Model, Spatial Block Cross-Validation, FastAPI, React Leaflet, QGIS Integration.\n\n")
        f.write("---\n\n")

    print(f"Abstract written to {OUTPUT_MD}")

if __name__ == "__main__":
    generate_markdown()
