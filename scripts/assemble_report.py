# -*- coding: utf-8 -*-
"""
Master Report Assembly Script:
Assembles Markdown report and generates professional DOCX report.
"""

import os
import sys

sys.path.insert(0, os.path.abspath("scripts"))

from report_sections import SEC1_ABSTRACT
from section2_text import SECTION_2_MD
from section3_text import SECTION_3_MD
from section4_text import SECTION_4_MD
from section5_text import SECTION_5_MD
from section6_text import SECTION_6_MD
from build_docx_report import generate_docx

WORKSPACE_DIR = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
REPORTS_DIR = os.path.join(WORKSPACE_DIR, "reports")
MD_FILE = os.path.join(REPORTS_DIR, "Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md")
DOCX_FILE = os.path.join(REPORTS_DIR, "Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx")

def write_markdown_file():
    print(f"Generating Markdown report: {MD_FILE}")
    with open(MD_FILE, "w", encoding="utf-8") as f:
        # Title Block
        f.write("# Machine Learning-Based Crop Suitability Prediction for Coimbatore District, Tamil Nadu\n\n")
        f.write("### An Integrated Geospatial Decision-Support System for Multi-Crop Suitability Assessment, Seasonal Planning, and Explainable Agronomic Intelligence\n\n")
        f.write("**Academic Technical Project Report**  \n")
        f.write("**Degree Program:** Integrated M.Sc. Artificial Intelligence and Machine Learning  \n")
        f.write("**Geographic Focus:** Coimbatore District, Tamil Nadu, India  \n")
        f.write("**Project Repository:** `crop_suitability_coimbatore`  \n")
        f.write("**Project Completion:** September 2026  \n\n")
        f.write("---\n\n")

        # Section 1: Abstract
        f.write("## 1. Abstract\n\n")
        f.write(SEC1_ABSTRACT["content"] + "\n\n")
        f.write(f"**Keywords:** {SEC1_ABSTRACT['keywords']}\n\n")
        f.write("---\n\n")

        # Section 2: Project Description
        f.write(SECTION_2_MD + "\n\n")
        f.write("---\n\n")

        # Section 3: Dataset
        f.write(SECTION_3_MD + "\n\n")
        f.write("---\n\n")

        # Section 4: Methodology
        f.write(SECTION_4_MD + "\n\n")
        f.write("---\n\n")

        # Section 5: Results and Discussion
        f.write(SECTION_5_MD + "\n\n")
        f.write("---\n\n")

        # Section 6: Conclusion
        f.write(SECTION_6_MD + "\n\n")

    print(f"Markdown report generated successfully ({os.path.getsize(MD_FILE)} bytes).")

def main():
    print("=== STARTING FULL REPORT GENERATION ===")
    write_markdown_file()
    print("\n=== STARTING DOCX REPORT GENERATION ===")
    generate_docx()
    print("\n=== COMPLETE REPORT GENERATION SUCCESSFUL ===")

if __name__ == "__main__":
    main()
