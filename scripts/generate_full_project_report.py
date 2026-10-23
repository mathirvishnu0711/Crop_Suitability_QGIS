# -*- coding: utf-8 -*-
"""
Script to generate the complete academic technical report for:
"Machine Learning-Based Crop Suitability Prediction for Coimbatore District, Tamil Nadu"

Generates:
1. reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md
2. reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

WORKSPACE_DIR = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
REPORTS_DIR = os.path.join(WORKSPACE_DIR, "reports")
MD_FILE = os.path.join(REPORTS_DIR, "Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md")
DOCX_FILE = os.path.join(REPORTS_DIR, "Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx")

print("Report generator script module loaded.")
