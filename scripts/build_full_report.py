"""
Builds the complete academic project report in Markdown and DOCX formats.
Follows all prompt guidelines, 6 required sections, exact verified statistics,
and professional academic styling.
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

MD_OUTPUT_PATH = r"reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.md"
DOCX_OUTPUT_PATH = r"reports/Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx"

print("Starting report text preparation...")
