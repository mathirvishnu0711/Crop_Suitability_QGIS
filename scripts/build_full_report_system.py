"""
Full script to generate both Markdown and DOCX reports.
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

def build_markdown_report():
    print("Writing complete academic technical report in Markdown format...")
    # We will assemble all text and write it
    pass

if __name__ == "__main__":
    print("Report generator ready.")
