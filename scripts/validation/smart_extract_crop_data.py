"""Smart extraction of Coimbatore crop data from TN DES PDFs"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz
import re

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

def extract_page_text_with_tables(pdf_path):
    """Extract text from each page with table detection"""
    doc = fitz.open(pdf_path)
    pages_data = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Get full text
        text = page.get_text()
        
        # Find tables
        tables = page.find_tables()
        table_data = []
        if tables and tables.tables:
            for table in tables.tables:
                table_data.append(table.extract())
        
        pages_data.append({
            'page': page_num + 1,
            'text': text,
            'tables': table_data
        })
    
    doc.close()
    return pages_data

# Process the food crops area PDF
print("=== PROCESSING FOOD CROPS AREA PDF ===")
food_pdf = f"{proj}/tn_des_2024_25_area_food_crops.pdf"
pages = extract_page_text_with_tables(food_pdf)

# Extract Coimbatore data from each page
coimbatore_data = []
for page_info in pages:
    page_num = page_info['page']
    tables = page_info['tables']
    
    for table in tables:
        for row in table:
            row_str = ' '.join(str(c) for c in row if c)
            if 'Coimbatore' in row_str:
                # This is a Coimbatore row
                coimbatore_data.append({
                    'page': page_num,
                    'row': row
                })

# Now let's try to understand the structure by looking at page headers
print("\n=== PAGE STRUCTURE ANALYSIS ===")
for page_info in pages[:5]:
    page_num = page_info['page']
    text = page_info['text']
    
    # Look for crop names in the text
    lines = text.split('\n')
    header_lines = [l.strip() for l in lines[:10] if l.strip()]
    
    print(f"\nPage {page_num}:")
    for h in header_lines[:5]:
        print(f"  {h}")

# Print the extracted Coimbatore data
print("\n=== COIMBATORE DATA (first 10 pages) ===")
for item in coimbatore_data[:10]:
    print(f"\nPage {item['page']}:")
    print(f"  Row: {item['row']}")
