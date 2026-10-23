"""Extract tables from TN DES crop PDFs using PyMuPDF"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

# Extract tables from the food crops PDF
pdf_path = f"{proj}/tn_des_2024_25_area_food_crops.pdf"
doc = fitz.open(pdf_path)

print(f"=== FOOD CROPS AREA - {len(doc)} pages ===")

# Try to find tables on first page
page = doc[0]
tables = page.find_tables()

if tables and tables.tables:
    print(f"Found {len(tables.tables)} tables on page 1")
    for ti, table in enumerate(tables.tables):
        print(f"\nTable {ti}:")
        data = table.extract()
        for row in data[:10]:  # First 10 rows
            print(f"  {row}")
else:
    print("No tables found on page 1, extracting text...")
    text = page.get_text()
    print(text[:3000])

doc.close()

# Also try the yield rate PDF
print("\n\n=== YIELD RATE ===")
pdf_path2 = f"{proj}/tn_des_2024_25_yield_rate.pdf"
doc2 = fitz.open(pdf_path2)

page2 = doc2[0]
tables2 = page2.find_tables()
if tables2 and tables2.tables:
    print(f"Found {len(tables2.tables)} tables on page 1")
    for ti, table in enumerate(tables2.tables):
        print(f"\nTable {ti}:")
        data = table.extract()
        for row in data[:15]:
            print(f"  {row}")
else:
    text = page2.get_text()
    print(text[:3000])

doc2.close()
