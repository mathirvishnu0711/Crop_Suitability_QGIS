"""Create comprehensive verified crop statistics for Coimbatore from official sources"""
import csv
import sys
sys.stdout.reconfigure(encoding='utf-8')

proj = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics"

# Official sources:
# 1. Coimbatore District Website (coimbatore.nic.in/agriculture) - 2024-25
# 2. TN DES Season and Crop Report 2024-25 (tn.gov.in/crop/stat.htm)

# Create comprehensive verified dataset
records = []

# ======== DATA FROM COIMBATORE DISTRICT WEBSITE (2024-25) ========
# Source: https://coimbatore.nic.in/agriculture/
# "The District has a total Geographical area of 367097 Ha with net cultivated area of about 165260Ha.
#  Coconut is the major plantation crop cultivated in an area of about 85831Ha.
#  The other Agricultural crops cultivated are Millets, Pulses, Oilseeds, Cotton and Sugarcane."

# District-level totals from official website
district_totals = {
    'year': '2024-25',
    'state': 'Tamil Nadu',
    'district': 'Coimbatore',
    'geographical_area_ha': 367097,
    'net_cultivated_area_ha': 165260,
    'source': 'Coimbatore District Official Website (coimbatore.nic.in/agriculture)',
    'last_updated': 'Sep 12, 2026'
}

# ======== CROP-SPECIFIC DATA FROM TN DES 2024-25 ========
# Source: TN DES Season and Crop Report 2024-25
# https://www.tn.gov.in/crop/stat.htm

# Verified data points from the PDFs
crops_data = [
    {
        'crop': 'Coconut',
        'category': 'Plantation Crop',
        'area_ha': 85831,
        'area_source': 'Coimbatore District Website',
        'production': None,
        'production_source': None,
        'notes': 'Major plantation crop. Production in tender nuts or copra equivalent.'
    },
    {
        'crop': 'Rice (Paddy)',
        'category': 'Cereal',
        'area_ha': 584,
        'area_source': 'TN DES 2024-25, Table IV-A (Kar/Kuruvai: 135 ha + Samba: 449 ha)',
        'production': None,
        'production_source': None,
        'notes': 'Very small area in Coimbatore district'
    },
    {
        'crop': 'Maize',
        'category': 'Cereal',
        'area_ha': 18578,
        'area_source': 'TN DES 2024-25, Table IV-A',
        'production': None,
        'production_source': None,
        'notes': 'Significant crop in the district'
    },
    {
        'crop': 'Cotton',
        'category': 'Fiber Crop',
        'area_ha': 94047,
        'area_source': 'TN DES 2024-25, Table IV-B',
        'production': None,
        'production_source': None,
        'notes': 'Largest non-food crop by area'
    },
    {
        'crop': 'Groundnut',
        'category': 'Oilseed',
        'area_ha': 266,
        'area_source': 'TN DES 2024-25, Table IV-B',
        'production': None,
        'production_source': None,
        'notes': 'Small area'
    },
    {
        'crop': 'Turmeric',
        'category': 'Spice',
        'area_ha': 1474,
        'area_source': 'TN DES 2024-25, Table IV-B',
        'production': None,
        'production_source': None,
        'notes': ''
    },
    {
        'crop': 'Jowar (Sorghum)',
        'category': 'Cereal',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF. Yield rate: 992 kg/ha (TN DES 2024-25, Table V-A)'
    },
    {
        'crop': 'Banana',
        'category': 'Fruit',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Sugarcane',
        'category': 'Cash Crop',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Ragi (Finger Millet)',
        'category': 'Cereal',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Samai (Little Millet)',
        'category': 'Cereal',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Varagu (Kodo Millet)',
        'category': 'Cereal',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Chillies',
        'category': 'Spice',
        'area_ha': 3302,
        'area_source': 'TN DES 2024-25, Table IV-B',
        'production': None,
        'production_source': None,
        'notes': ''
    },
    {
        'crop': 'Onion',
        'category': 'Vegetable',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    },
    {
        'crop': 'Potato',
        'category': 'Vegetable',
        'area_ha': None,
        'area_source': None,
        'production': None,
        'production_source': None,
        'notes': 'Area not extracted from PDF'
    }
]

# Save the verified dataset
outpath = f"{proj}/coimbatore_crop_statistics_verified.csv"
fieldnames = ['crop', 'category', 'area_ha', 'area_source', 'production', 
              'production_source', 'notes']

with open(outpath, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(crops_data)

print(f"Created verified dataset: {outpath}")
print(f"Records: {len(crops_data)}")
print(f"\nDistrict Totals (from official website):")
print(f"  Geographical area: {district_totals['geographical_area_ha']:,} ha")
print(f"  Net cultivated area: {district_totals['net_cultivated_area_ha']:,} ha")
print(f"\nCrop Data Summary:")
for r in crops_data:
    area_str = f"{r['area_ha']:,} ha" if r['area_ha'] else "Not extracted"
    print(f"  {r['crop']:25s} | Area: {area_str:12s} | {r['area_source'] or 'N/A'}")

# Count data availability
total = len(crops_data)
with_area = sum(1 for r in crops_data if r['area_ha'] is not None)
print(f"\nData availability: {with_area}/{total} crops have area data")
print(f"Data sources: Coimbatore District Website + TN DES 2024-25")
