"""Extract crop names and Coimbatore data from TN DES PDFs"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz
import re

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

def get_crop_name_from_page(text):
    """Extract crop name from page text"""
    lines = text.split('\n')
    
    # Look for common crop names
    crop_keywords = [
        'RICE', 'PADDY', 'JOWAR', 'CHOLAM', 'BAJRA', 'CUMBU', 'MAIZE', 'CORN',
        'RAGI', 'KAMBU', 'WHEAT', 'CEREALS', 'PULSES', 'GROUNDNUT', 'COTTON',
        'SUGARCANE', 'TURMERIC', 'BANANA', 'COCONUT', 'ONION', 'POTATO',
        'CHILLIES', 'GINGER', 'GARLIC', 'TOMATO', 'BRINJAL', 'BHINDI',
        'OTHER CEREALS', 'OTHER PULSES', 'OTHER OILSEEDS', 'TOTAL'
    ]
    
    # Search for crop names in the text
    for line in lines:
        line_upper = line.strip().upper()
        for keyword in crop_keywords:
            if keyword in line_upper and len(line_upper) < 100:
                return line.strip()
    
    return None

# Process both PDFs
for pdf_name, pdf_file in [
    ("FOOD CROPS", "tn_des_2024_25_area_food_crops.pdf"),
    ("NON-FOOD CROPS", "tn_des_2024_25_area_nonfood_crops.pdf")
]:
    print(f"\n{'='*60}")
    print(f"=== {pdf_name} ===")
    print(f"{'='*60}")
    
    pdf_path = f"{proj}/{pdf_file}"
    doc = fitz.open(pdf_path)
    
    results = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        
        # Get crop name
        crop_name = get_crop_name_from_page(text)
        
        # Find tables with Coimbatore
        tables = page.find_tables()
        if tables and tables.tables:
            for table in tables.tables:
                data = table.extract()
                for row in data:
                    row_str = ' '.join(str(c) for c in row if c)
                    if 'Coimbatore' in row_str:
                        # Extract Coimbatore values (first number in each pair)
                        coimbatore_values = []
                        for cell in row[2:]:  # Skip sl.no and district name
                            if cell:
                                # Handle multi-line cells
                                parts = str(cell).split('\n')
                                for part in parts:
                                    try:
                                        val = float(part)
                                        coimbatore_values.append(val)
                                    except:
                                        pass
                        
                        results.append({
                            'page': page_num + 1,
                            'crop': crop_name,
                            'values': coimbatore_values[:6]  # First 6 values
                        })
                        break
    
    doc.close()
    
    # Print results
    for r in results:
        if r['crop']:
            print(f"\nPage {r['page']:2d}: {r['crop'][:50]}")
            print(f"         Values: {r['values']}")
