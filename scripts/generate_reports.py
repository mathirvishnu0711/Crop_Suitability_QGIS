"""
Comprehensive script to generate both the Markdown report and the DOCX report
for the Crop Suitability Prediction project in Coimbatore District, Tamil Nadu.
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

MD_PATH = os.path.abspath("reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md")
DOCX_PATH = os.path.abspath("reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx")

print(f"Target Markdown: {MD_PATH}")
print(f"Target DOCX: {DOCX_PATH}")
