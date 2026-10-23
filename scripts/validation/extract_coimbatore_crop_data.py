"""Extract all Coimbatore crop data from TN DES PDFs"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz
import re

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

def extract_coimbatore_data(pdf_path, doc_name):
    """Extract Coimbatore (district 16) data from a PDF"""
    doc = fitz.open(pdf_path)
    results = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        tables = page.find_tables()
        if not tables or not tables.tables:
            continue
        
        for table in tables.tables:
            data = table.extract()
            # Find rows containing Coimbatore
            for i, row in enumerate(data):
                row_str = ' '.join(str(c) for c in row if c)
                if 'Coimbatore' in row_str or '16' in str(row[0]):
                    results.append({
                        'page': page_num + 1,
                        'row': row
                    })
    
    doc.close()
    return results

# Extract from food crops area
print("=== FOOD CROPS AREA - Coimbatore ===")
food_path = f"{proj}/tn_des_2024_25_area_food_crops.pdf"
food_data = extract_coimbatore_data(food_path, "Food Crops Area")
for item in food_data:
    print(f"\nPage {item['page']}:")
    print(f"  {item['row']}")

# Extract from non-food crops area
print("\n\n=== NON-FOOD CROPS AREA - Coimbatore ===")
nonfood_path = f"{proj}/tn_des_2024_25_area_nonfood_crops.pdf"
nonfood_data = extract_coimbatore_data(nonfood_path, "Non-Food Crops Area")
for item in nonfood_data:
    print(f"\nPage {item['page']}:")
    print(f"  {item['row']}")

# Extract from production
print("\n\n=== PRODUCTION - Coimbatore ===")
prod_path = f"{proj}/tn_des_2024_25_production_crops.pdf"
prod_data = extract_coimbatore_data(prod_path, "Production")
for item in prod_data:
    print(f"\nPage {item['page']}:")
    print(f"  {item['row']}")
