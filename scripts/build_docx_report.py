# -*- coding: utf-8 -*-
"""
Builds the complete academic DOCX report using python-docx.
"""

import os
import sys
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

sys.path.insert(0, os.path.abspath("scripts"))

from report_sections import SEC1_ABSTRACT
from section2_text import SECTION_2_MD
from section3_text import SECTION_3_MD
from section4_text import SECTION_4_MD
from section5_text import SECTION_5_MD
from section6_text import SECTION_6_MD

WORKSPACE_DIR = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
REPORTS_DIR = os.path.join(WORKSPACE_DIR, "reports")
DOCX_FILE = os.path.join(REPORTS_DIR, "Project_Report_Machine_Learning_Based_Crop_Suitability_Prediction.docx")

# Colors
COLOR_PRIMARY_NAVY = RGBColor(27, 54, 93)     # #1B365D
COLOR_SECONDARY_TEAL = RGBColor(13, 92, 117)   # #0D5C75
COLOR_DARK_SLATE = RGBColor(45, 55, 72)        # #2D3748
COLOR_BODY_TEXT = RGBColor(34, 34, 34)         # #222222
COLOR_MUTED_GREY = RGBColor(113, 128, 150)     # #718096
HEX_NAVY = "1B365D"
HEX_ZEBRA = "F7FAFC"
HEX_BORDER = "CBD5E0"
HEX_CALLOUT_BG = "EDF2F7"
HEX_CALLOUT_BORDER = "0D5C75"

def set_cell_background(cell, hex_color):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, border_color=HEX_BORDER):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_callout(doc, text, title=None):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, HEX_CALLOUT_BG)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    # Left border only
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{HEX_CALLOUT_BORDER}"/>'
        f'<w:top w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if title:
        r_title = p.add_run(f"{clean_xml_string(title)}\n")
        r_title.bold = True
        r_title.font.name = "Calibri"
        r_title.font.size = Pt(10.5)
        r_title.font.color.rgb = COLOR_SECONDARY_TEAL
    r_body = p.add_run(clean_xml_string(text))
    r_body.font.name = "Calibri"
    r_body.font.size = Pt(10.0)
    r_body.italic = True
    r_body.font.color.rgb = COLOR_DARK_SLATE
    
    # Empty paragraph after table for spacing
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)

def parse_markdown_table(table_text):
    lines = [l.strip() for l in table_text.strip().split("\n") if l.strip()]
    if len(lines) < 2:
        return None, []
    
    # Parse header
    raw_header = [c.strip() for c in lines[0].split("|") if c.strip()]
    
    # Check if second line is divider (e.g. |---|---|)
    start_row = 1
    if len(lines) > 1 and all(c in "-: |" for c in lines[1]):
        start_row = 2
    
    data_rows = []
    for line in lines[start_row:]:
        row_cells = [c.strip() for c in line.split("|")]
        # Handle leading/trailing empty cells from outer pipes
        if line.startswith("|") and len(row_cells) > 0 and row_cells[0] == "":
            row_cells = row_cells[1:]
        if line.endswith("|") and len(row_cells) > 0 and row_cells[-1] == "":
            row_cells = row_cells[:-1]
        data_rows.append(row_cells)
        
    return raw_header, data_rows

def render_table_in_doc(doc, headers, rows):
    num_cols = len(headers)
    table = doc.add_table(rows=len(rows) + 1, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_borders(table)
    
    # Header row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = clean_xml_string(title)
        set_cell_background(hdr_cells[i], HEX_NAVY)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in p.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(9.5)
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            
    # Data rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        is_even = (r_idx % 2 == 1)
        bg_color = HEX_ZEBRA if is_even else "FFFFFF"
        for c_idx in range(num_cols):
            val = row_data[c_idx] if c_idx < len(row_data) else ""
            row_cells[c_idx].text = clean_xml_string(val)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=140, right=140)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9.0)
                run.font.color.rgb = COLOR_BODY_TEXT
                
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
def clean_xml_string(s):
    if not s:
        return ""
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(s))

def add_formatted_text(paragraph, text, base_font="Calibri", base_size=11.0, base_color=COLOR_BODY_TEXT):
    # Regex parser for bold (**text**), italic (*text*), code (`code`)
    # Split text while keeping delimiters
    clean_text = clean_xml_string(text)
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', clean_text)
    for token in tokens:
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) >= 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
            run.font.name = base_font
            run.font.size = Pt(base_size)
            run.font.color.rgb = base_color
        elif token.startswith("*") and token.endswith("*") and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.italic = True
            run.font.name = base_font
            run.font.size = Pt(base_size)
            run.font.color.rgb = base_color
        elif token.startswith("`") and token.endswith("`") and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(base_size * 0.95)
            run.font.color.rgb = COLOR_SECONDARY_TEAL
        else:
            run = paragraph.add_run(token)
            run.font.name = base_font
            run.font.size = Pt(base_size)
            run.font.color.rgb = base_color

def process_markdown_section(doc, md_text):
    lines = md_text.split("\n")
    idx = 0
    in_code_block = False
    code_lines = []
    
    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        
        # Check code block
        if stripped.startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                in_code_block = False
                # Render code block as preformatted text box or shaded paragraph
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.05
                run = p.add_run(clean_xml_string("\n".join(code_lines)))
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                run.font.color.rgb = COLOR_DARK_SLATE
            idx += 1
            continue
            
        if in_code_block:
            code_lines.append(line)
            idx += 1
            continue
            
        # Check blockquote / alert callout
        if stripped.startswith("> "):
            callout_text = stripped[2:].strip()
            # Check if multi-line callout
            idx += 1
            while idx < len(lines) and lines[idx].strip().startswith(">"):
                callout_text += " " + lines[idx].strip().lstrip(">").strip()
                idx += 1
            # Clean alert prefix e.g. [!NOTE] or **Note:**
            title = None
            if callout_text.startswith("**Critical Scientific Distinction:**"):
                title = "Critical Scientific Distinction"
                callout_text = callout_text.replace("**Critical Scientific Distinction:**", "").strip()
            elif callout_text.startswith("**Definitive Decision:**"):
                title = "Definitive Scientific Architecture Decision"
                callout_text = callout_text.replace("**Definitive Decision:**", "").strip()
            add_callout(doc, callout_text, title=title)
            continue
            
        # Check table
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines = [stripped]
            idx += 1
            while idx < len(lines) and lines[idx].strip().startswith("|") and lines[idx].strip().endswith("|"):
                table_lines.append(lines[idx].strip())
                idx += 1
            headers, rows = parse_markdown_table("\n".join(table_lines))
            if headers and rows:
                render_table_in_doc(doc, headers, rows)
            continue
            
        # Check headings
        if stripped.startswith("### "):
            h_text = stripped[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_xml_string(h_text))
            run.font.name = "Calibri"
            run.font.size = Pt(13.0)
            run.bold = True
            run.font.color.rgb = COLOR_SECONDARY_TEAL
            idx += 1
            continue
            
        if stripped.startswith("#### "):
            h_text = stripped[5:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_xml_string(h_text))
            run.font.name = "Calibri"
            run.font.size = Pt(11.5)
            run.bold = True
            run.font.color.rgb = COLOR_DARK_SLATE
            idx += 1
            continue
            
        if stripped.startswith("## "):
            h_text = stripped[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_xml_string(h_text))
            run.font.name = "Calibri"
            run.font.size = Pt(16.0)
            run.bold = True
            run.font.color.rgb = COLOR_PRIMARY_NAVY
            idx += 1
            continue
            
        # Check bullet points
        if stripped.startswith("- ") or stripped.startswith("* "):
            bullet_text = stripped[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_text(p, bullet_text, base_font="Calibri", base_size=10.5)
            idx += 1
            continue
            
        # Check numbered points e.g. "1. "
        num_match = re.match(r'^(\d+)\.\s+(.*)', stripped)
        if num_match:
            num_str = num_match.group(1)
            item_text = num_match.group(2)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.15
            r_num = p.add_run(f"{num_str}. ")
            r_num.bold = True
            r_num.font.name = "Calibri"
            r_num.font.size = Pt(10.5)
            r_num.font.color.rgb = COLOR_SECONDARY_TEAL
            add_formatted_text(p, item_text, base_font="Calibri", base_size=10.5)
            idx += 1
            continue
            
        # Regular paragraph
        if stripped:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_text(p, stripped, base_font="Calibri", base_size=11.0)
            
        idx += 1

def generate_docx():
    print(f"Initializing DOCX generation: {DOCX_FILE}")
    doc = Document()
    
    # Page setup - Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
        # Configure Header
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Machine Learning-Based Crop Suitability Prediction | Coimbatore District")
        hrun.font.name = "Calibri"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = COLOR_MUTED_GREY
        
        # Configure Footer
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        frun1 = fp.add_run("Integrated M.Sc. AI & ML Technical Project Report")
        frun1.font.name = "Calibri"
        frun1.font.size = Pt(8.5)
        frun1.font.color.rgb = COLOR_MUTED_GREY
        
    # Title Block
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(12)
    title_p.paragraph_format.space_after = Pt(6)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = title_p.add_run("Machine Learning-Based Crop Suitability Prediction for Coimbatore District, Tamil Nadu")
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(22.0)
    r_title.font.color.rgb = COLOR_PRIMARY_NAVY
    
    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(14)
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = sub_p.add_run("An Integrated Geospatial Decision-Support System for Multi-Crop Suitability Assessment, Seasonal Planning, and Explainable Agronomic Intelligence")
    r_sub.italic = True
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(12.5)
    r_sub.font.color.rgb = COLOR_DARK_SLATE
    
    # Metadata Box
    meta_table = doc.add_table(rows=5, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_table)
    
    meta_data = [
        ("Document Classification:", "Academic Technical Project Report"),
        ("Academic Program:", "Integrated M.Sc. Artificial Intelligence and Machine Learning"),
        ("Study Location / Coverage:", "Coimbatore District, Tamil Nadu, India (EPSG:32643 / UTM 43N)"),
        ("Software Repository:", "C:\\Users\\mathi\\Documents\\Default Project\\crop_suitability_coimbatore"),
        ("Date of Publication:", "September 2026")
    ]
    for r_i, (lbl, val) in enumerate(meta_data):
        row_cells = meta_table.rows[r_i].cells
        row_cells[0].text = lbl
        row_cells[1].text = val
        set_cell_background(row_cells[0], HEX_ZEBRA)
        set_cell_background(row_cells[1], "FFFFFF")
        set_cell_margins(row_cells[0], top=60, bottom=60, left=100, right=100)
        set_cell_margins(row_cells[1], top=60, bottom=60, left=100, right=100)
        p0 = row_cells[0].paragraphs[0]
        p0.runs[0].font.name = "Calibri"
        p0.runs[0].font.size = Pt(9.5)
        p0.runs[0].bold = True
        p0.runs[0].font.color.rgb = COLOR_SECONDARY_TEAL
        p1 = row_cells[1].paragraphs[0]
        p1.runs[0].font.name = "Calibri"
        p1.runs[0].font.size = Pt(9.5)
        p1.runs[0].font.color.rgb = COLOR_BODY_TEXT
        
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # Section 1: Abstract
    p_s1 = doc.add_paragraph()
    p_s1.paragraph_format.space_before = Pt(14)
    p_s1.paragraph_format.space_after = Pt(6)
    r_s1 = p_s1.add_run("1. Abstract")
    r_s1.bold = True
    r_s1.font.name = "Calibri"
    r_s1.font.size = Pt(16.0)
    r_s1.font.color.rgb = COLOR_PRIMARY_NAVY
    
    p_abs = doc.add_paragraph()
    p_abs.paragraph_format.space_before = Pt(2)
    p_abs.paragraph_format.space_after = Pt(6)
    p_abs.paragraph_format.line_spacing = 1.15
    r_abs = p_abs.add_run(SEC1_ABSTRACT["content"])
    r_abs.font.name = "Calibri"
    r_abs.font.size = Pt(11.0)
    r_abs.font.color.rgb = COLOR_BODY_TEXT
    
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(2)
    p_kw.paragraph_format.space_after = Pt(14)
    r_kw_lbl = p_kw.add_run("Keywords: ")
    r_kw_lbl.bold = True
    r_kw_lbl.font.name = "Calibri"
    r_kw_lbl.font.size = Pt(10.5)
    r_kw_lbl.font.color.rgb = COLOR_SECONDARY_TEAL
    r_kw_val = p_kw.add_run(SEC1_ABSTRACT["keywords"])
    r_kw_val.font.name = "Calibri"
    r_kw_val.font.size = Pt(10.5)
    r_kw_val.italic = True
    r_kw_val.font.color.rgb = COLOR_DARK_SLATE
    
    # Process Remaining Sections
    print("Processing Section 2: Project Description...")
    process_markdown_section(doc, SECTION_2_MD)
    
    print("Processing Section 3: Dataset...")
    process_markdown_section(doc, SECTION_3_MD)
    
    print("Processing Section 4: Methodology...")
    process_markdown_section(doc, SECTION_4_MD)
    
    print("Processing Section 5: Results and Discussion...")
    process_markdown_section(doc, SECTION_5_MD)
    
    print("Processing Section 6: Conclusion...")
    process_markdown_section(doc, SECTION_6_MD)
    
    doc.save(DOCX_FILE)
    print(f"DOCX report saved successfully: {DOCX_FILE} ({os.path.getsize(DOCX_FILE)} bytes).")

if __name__ == "__main__":
    generate_docx()
