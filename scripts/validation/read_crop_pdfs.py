"""Extract Coimbatore district data from TN DES crop PDFs"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

import fitz  # PyMuPDF

# Read the food crops PDF
pdf_path = f"{proj}/tn_des_2024_25_area_food_crops.pdf"
print(f"Reading: {pdf_path}")

doc = fitz.open(pdf_path)
print(f"Pages: {len(doc)}")

# Extract text from first few pages to find Coimbatore
for i in range(min(15, len(doc))):
    text = doc[i].get_text()
    if text:
        lines = text.split('\n')
        # Look for Coimbatore
        for j, line in enumerate(lines):
            if 'coimbatore' in line.lower() or 'Coimbatore' in line:
                start = max(0, j-2)
                end = min(len(lines), j+3)
                print(f"\n--- Page {i+1}, Line {j} ---")
                for k in range(start, end):
                    print(f"  {lines[k]}")
doc.close()

# Read the production PDF
print("\n\n=== PRODUCTION DATA ===")
pdf_path2 = f"{proj}/tn_des_2024_25_production_crops.pdf"
doc2 = fitz.open(pdf_path2)
print(f"Pages: {len(doc2)}")

for i in range(min(15, len(doc2))):
    text = doc2[i].get_text()
    if text:
        lines = text.split('\n')
        for j, line in enumerate(lines):
            if 'coimbatore' in line.lower() or 'Coimbatore' in line:
                start = max(0, j-2)
                end = min(len(lines), j+5)
                print(f"\n--- Page {i+1}, Line {j} ---")
                for k in range(start, end):
                    print(f"  {lines[k]}")
doc2.close()
