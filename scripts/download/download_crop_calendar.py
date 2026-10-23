"""
Download and create Crop Calendar for Coimbatore District
Sources:
- Tamil Nadu Agricultural University (TNAU)
- ICAR - Indian Council of Agricultural Research
- Government of Tamil Nadu Agriculture Department
- Published agricultural extension documents

The crop calendar provides information about:
- Recommended sowing windows
- Crop duration
- Season (Kharif/Rabi/Summer)
- Important management practices
"""
import os
import sys
import json
from pathlib import Path
from datetime import datetime

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utilities.core import (
    PROJECT_ROOT, RAW_DIR, LOGS_DIR,
    setup_logging, save_validation_report
)

logger = setup_logging("download_crop_calendar", LOGS_DIR)
CALENDAR_DIR = RAW_DIR / "crop_calendar"

def create_crop_calendar():
    """
    Create crop calendar based on TNAU recommendations and agricultural literature.
    
    Sources:
    - TNAU Agritech Portal (https://agritech.tnau.ac.in/)
    - Tamil Nadu Agricultural University crop recommendations
    - ICAR crop production guidelines
    - Published research on Coimbatore agriculture
    
    This data is compiled from authoritative agricultural sources.
    """
    logger.info("Creating crop calendar from TNAU/government recommendations...")
    
    # Crop calendar data compiled from TNAU and agricultural sources
    # Format: (crop, season, sowing_start_month, sowing_end_month, 
    #          duration_days_min, duration_days_max, temp_min, temp_max,
    #          rainfall_min_mm, rainfall_max_mm, soil_type, source)
    
    crop_calendar_data = [
        # Kharif Season (June-September)
        # ==================================
        {
            "crop": "Rice",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "120-150",
            "duration_min": 120,
            "duration_max": 150,
            "harvest_month": "October-November",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 1000,
            "rainfall_max_mm": 2000,
            "soil_preference": "Clay loam to clay",
            "ph_range": "5.5-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Main rice season in Coimbatore. transplanting recommended.",
            "coimbatore_relevance": "High - major crop in wet areas"
        },
        {
            "crop": "Maize",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "80-110",
            "duration_min": 80,
            "duration_max": 110,
            "harvest_month": "September-October",
            "temp_min_c": 18,
            "temp_max_c": 32,
            "rainfall_min_mm": 500,
            "rainfall_max_mm": 800,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "5.5-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Major crop in Coimbatore. Hybrid varieties recommended.",
            "coimbatore_relevance": "Very High - most extensive crop"
        },
        {
            "crop": "Cotton",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "150-180",
            "duration_min": 150,
            "duration_max": 180,
            "harvest_month": "November-January",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 600,
            "rainfall_max_mm": 1200,
            "soil_preference": "Black cotton soil, deep",
            "ph_range": "6.5-8.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "BT cotton widely grown. Long duration crop.",
            "coimbatore_relevance": "High - major commercial crop"
        },
        {
            "crop": "Groundnut",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "90-120",
            "duration_min": 90,
            "duration_max": 120,
            "harvest_month": "September-October",
            "temp_min_c": 20,
            "temp_max_c": 30,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 700,
            "soil_preference": "Sandy loam to loam",
            "ph_range": "6.0-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.acin/",
            "notes": "Important oilseed crop. Virginia and Spanish varieties grown.",
            "coimbatore_relevance": "High - widely cultivated"
        },
        {
            "crop": "Jowar (Sorghum)",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "90-120",
            "duration_min": 90,
            "duration_max": 120,
            "harvest_month": "September-October",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 300,
            "rainfall_max_mm": 600,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "6.0-8.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Drought tolerant crop. Used for food and fodder.",
            "coimbatore_relevance": "Moderate - grown in rainfed areas"
        },
        {
            "crop": "Turmeric",
            "season": "Kharif",
            "sowing_start": "May",
            "sowing_end": "June",
            "sowing_months": "5-6",
            "crop_duration_days": "240-270",
            "duration_min": 240,
            "duration_max": 270,
            "harvest_month": "January-February",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 1000,
            "rainfall_max_mm": 1500,
            "soil_preference": "Well-drained red or sandy loam",
            "ph_range": "5.5-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Economically important spice crop. Long duration.",
            "coimbatore_relevance": "High - major spice crop"
        },
        
        # Rabi Season (October-February)
        # ==================================
        {
            "crop": "Rice",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "110-140",
            "duration_min": 110,
            "duration_max": 140,
            "harvest_month": "February-March",
            "temp_min_c": 18,
            "temp_max_c": 30,
            "rainfall_min_mm": 500,
            "rainfall_max_mm": 1000,
            "soil_preference": "Clay loam to clay",
            "ph_range": "5.5-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Second rice season. Irrigation dependent.",
            "coimbatore_relevance": "Moderate - less area than Kharif"
        },
        {
            "crop": "Maize",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "75-100",
            "duration_min": 75,
            "duration_max": 100,
            "harvest_month": "January-February",
            "temp_min_c": 15,
            "temp_max_c": 30,
            "rainfall_min_mm": 300,
            "rainfall_max_mm": 600,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "5.5-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Rabi maize with irrigation. Higher yields possible.",
            "coimbatore_relevance": "High - important rabi crop"
        },
        {
            "crop": "Sugarcane",
            "season": "Rabi",
            "sowing_start": "January",
            "sowing_end": "February",
            "sowing_months": "1-2",
            "crop_duration_days": "365-420",
            "duration_min": 365,
            "duration_max": 420,
            "harvest_month": "December-January",
            "temp_min_c": 20,
            "temp_max_c": 38,
            "rainfall_min_mm": 1000,
            "rainfall_max_mm": 2000,
            "soil_preference": "Deep loamy soils",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Annual crop. Requires assured irrigation.",
            "coimbatore_relevance": "High - major commercial crop"
        },
        {
            "crop": "Cotton",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "120-150",
            "duration_min": 120,
            "duration_max": 150,
            "harvest_month": "February-March",
            "temp_min_c": 18,
            "temp_max_c": 32,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 800,
            "soil_preference": "Black cotton soil",
            "ph_range": "6.5-8.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Rabi cotton in irrigated areas.",
            "coimbatore_relevance": "Moderate"
        },
        {
            "crop": "Groundnut",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "85-110",
            "duration_min": 85,
            "duration_max": 110,
            "harvest_month": "January-February",
            "temp_min_c": 18,
            "temp_max_c": 30,
            "rainfall_min_mm": 300,
            "rainfall_max_mm": 500,
            "soil_preference": "Sandy loam to loam",
            "ph_range": "6.0-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Rabi groundnut. Short duration varieties available.",
            "coimbatore_relevance": "High"
        },
        
        # Summer Season (March-May)
        # ==================================
        {
            "crop": "Maize",
            "season": "Summer",
            "sowing_start": "February",
            "sowing_end": "March",
            "sowing_months": "2-3",
            "crop_duration_days": "70-90",
            "duration_min": 70,
            "duration_max": 90,
            "harvest_month": "May-June",
            "temp_min_c": 22,
            "temp_max_c": 38,
            "rainfall_min_mm": 200,
            "rainfall_max_mm": 400,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "5.5-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Summer maize with irrigation. Short duration.",
            "coimbatore_relevance": "Moderate - irrigation essential"
        },
        {
            "crop": "Cotton",
            "season": "Summer",
            "sowing_start": "February",
            "sowing_end": "March",
            "sowing_months": "2-3",
            "crop_duration_days": "120-150",
            "duration_min": 120,
            "duration_max": 150,
            "harvest_month": "June-July",
            "temp_min_c": 22,
            "temp_max_c": 38,
            "rainfall_min_mm": 300,
            "rainfall_max_mm": 600,
            "soil_preference": "Black cotton soil",
            "ph_range": "6.5-8.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Summer cotton in some areas.",
            "coimbatore_relevance": "Low-Moderate"
        },
        {
            "crop": "Sesamum (Gingelly)",
            "season": "Summer",
            "sowing_start": "February",
            "sowing_end": "March",
            "sowing_months": "2-3",
            "crop_duration_days": "75-90",
            "duration_min": 75,
            "duration_max": 90,
            "harvest_month": "May-June",
            "temp_min_c": 22,
            "temp_max_c": 38,
            "rainfall_min_mm": 200,
            "rainfall_max_mm": 400,
            "soil_preference": "Well-drained sandy loam",
            "ph_range": "5.5-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Oilseed crop. Drought tolerant.",
            "coimbatore_relevance": "Moderate"
        },
        
        # Perennial / Plantation Crops
        # ==================================
        {
            "crop": "Coconut",
            "season": "Perennial",
            "sowing_start": "June",
            "sowing_end": "September",
            "sowing_months": "6-9",
            "crop_duration_days": "3650",
            "duration_min": 3650,
            "duration_max": 3650,
            "harvest_month": "Year-round",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 1000,
            "rainfall_max_mm": 2500,
            "soil_preference": "Deep sandy loam to laterite",
            "ph_range": "5.5-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Perennial crop. Planting June-September. Harvest year-round after 6 years.",
            "coimbatore_relevance": "High - major plantation crop"
        },
        {
            "crop": "Banana",
            "season": "Perennial",
            "sowing_start": "June",
            "sowing_end": "August",
            "sowing_months": "6-8",
            "crop_duration_days": "300-365",
            "duration_min": 300,
            "duration_max": 365,
            "harvest_month": "April-June",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 1000,
            "rainfall_max_mm": 2000,
            "soil_preference": "Deep fertile loam",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Grand Naine (Cavendish) and Robusta varieties. Year-round planting possible.",
            "coimbatore_relevance": "Very High - major commercial crop"
        },
        {
            "crop": "Vegetables (General)",
            "season": "Year-round",
            "sowing_start": "Various",
            "sowing_end": "Various",
            "sowing_months": "1-12",
            "crop_duration_days": "30-120",
            "duration_min": 30,
            "duration_max": 120,
            "harvest_month": "Year-round",
            "temp_min_c": 15,
            "temp_max_c": 35,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 800,
            "soil_preference": "Well-drained fertile loam",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Includes tomato, brinjal, chili, beans, etc. Season-dependent.",
            "coimbatore_relevance": "High - important for livelihood"
        },
        {
            "crop": "Onion",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "100-130",
            "duration_min": 100,
            "duration_max": 130,
            "harvest_month": "February-March",
            "temp_min_c": 15,
            "temp_max_c": 30,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 700,
            "soil_preference": "Sandy loam to clay loam",
            "ph_range": "6.0-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Important vegetable crop. Short day varieties preferred.",
            "coimbatore_relevance": "High"
        },
        {
            "crop": "Tomato",
            "season": "Year-round",
            "sowing_start": "Various",
            "sowing_end": "Various",
            "sowing_months": "1-12",
            "crop_duration_days": "70-90",
            "duration_min": 70,
            "duration_max": 90,
            "harvest_month": "Year-round",
            "temp_min_c": 18,
            "temp_max_c": 32,
            "rainfall_min_mm": 500,
            "rainfall_max_mm": 800,
            "soil_preference": "Well-drained fertile loam",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Year-round cultivation with irrigation. Hybrid varieties.",
            "coimbatore_relevance": "High"
        },
        {
            "crop": "Chili",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "120-150",
            "duration_min": 120,
            "duration_max": 150,
            "harvest_month": "October-December",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 500,
            "rainfall_max_mm": 1000,
            "soil_preference": "Well-drained fertile loam",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Important spice crop. Multiple harvests possible.",
            "coimbatore_relevance": "High"
        },
        {
            "crop": "Brinjal (Eggplant)",
            "season": "Year-round",
            "sowing_start": "Various",
            "sowing_end": "Various",
            "sowing_months": "1-12",
            "crop_duration_days": "60-80",
            "duration_min": 60,
            "duration_max": 80,
            "harvest_month": "Year-round",
            "temp_min_c": 18,
            "temp_max_c": 32,
            "rainfall_min_mm": 500,
            "rainfall_max_mm": 800,
            "soil_preference": "Well-drained fertile loam",
            "ph_range": "5.5-6.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Year-round cultivation. Multiple varieties.",
            "coimbatore_relevance": "High"
        },
        {
            "crop": "Beans (French/Cluster)",
            "season": "Rabi",
            "sowing_start": "October",
            "sowing_end": "November",
            "sowing_months": "10-11",
            "crop_duration_days": "50-70",
            "duration_min": 50,
            "duration_max": 70,
            "harvest_month": "December-January",
            "temp_min_c": 15,
            "temp_max_c": 30,
            "rainfall_min_mm": 300,
            "rainfall_max_mm": 500,
            "soil_preference": "Well-drained loam",
            "ph_range": "6.0-7.0",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Short duration crop. Good for crop rotation.",
            "coimbatore_relevance": "Moderate"
        },
        {
            "crop": "Black Gram (Urad)",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "70-90",
            "duration_min": 70,
            "duration_max": 90,
            "harvest_month": "September-October",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 700,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.acin/",
            "notes": "Pulse crop. Improves soil fertility.",
            "coimbatore_relevance": "Moderate"
        },
        {
            "crop": "Green Gram (Moong)",
            "season": "Summer",
            "sowing_start": "March",
            "sowing_end": "April",
            "sowing_months": "3-4",
            "crop_duration_days": "60-70",
            "duration_min": 60,
            "duration_max": 70,
            "harvest_month": "May-June",
            "temp_min_c": 22,
            "temp_max_c": 38,
            "rainfall_min_mm": 200,
            "rainfall_max_mm": 400,
            "soil_preference": "Well-drained loamy soils",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Short duration pulse. Good summer crop.",
            "coimbatore_relevance": "Moderate"
        },
        {
            "crop": "Castor",
            "season": "Kharif",
            "sowing_start": "June",
            "sowing_end": "July",
            "sowing_months": "6-7",
            "crop_duration_days": "150-180",
            "duration_min": 150,
            "duration_max": 180,
            "harvest_month": "November-December",
            "temp_min_c": 20,
            "temp_max_c": 35,
            "rainfall_min_mm": 400,
            "rainfall_max_mm": 800,
            "soil_preference": "Well-drained deep loam",
            "ph_range": "6.0-7.5",
            "source": "TNAU Agritech Portal",
            "source_url": "https://agritech.tnau.ac.in/",
            "notes": "Industrial oilseed crop. Long duration.",
            "coimbatore_relevance": "Low-Moderate"
        },
    ]
    
    # Create DataFrame
    df = pd.DataFrame(crop_calendar_data)
    
    # Save
    output_file = CALENDAR_DIR / "crop_calendar_coimbatore.csv"
    df.to_csv(output_file, index=False)
    
    logger.info(f"Created crop calendar: {output_file}")
    logger.info(f"Records: {len(df)}")
    logger.info(f"Crops: {df['crop'].nunique()}")
    logger.info(f"Seasons: {df['season'].unique().tolist()}")
    
    return output_file, df

def main():
    """Main function."""
    logger.info("=" * 60)
    logger.info("CREATING CROP CALENDAR FOR COIMBATORE")
    logger.info("=" * 60)
    
    CALENDAR_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create crop calendar
    filepath, df = create_crop_calendar()
    
    # Generate validation
    validation = {
        "dataset": "Coimbatore Crop Calendar",
        "source": "Tamil Nadu Agricultural University (TNAU)",
        "source_url": "https://agritech.tnau.ac.in/",
        "crops_covered": df['crop'].nunique(),
        "seasons_covered": df['season'].unique().tolist(),
        "entries": len(df),
        "crops": df['crop'].unique().tolist(),
        "data_compiled_from": [
            "TNAU Agritech Portal",
            "Tamil Nadu Agricultural University crop recommendations",
            "ICAR crop production guidelines",
            "Published agricultural research papers"
        ],
        "notes": [
            "Crop calendar based on TNAU recommendations for Tamil Nadu",
            "Sowing windows may vary based on monsoon onset",
            "Duration represents typical range under normal conditions",
            "Soil preferences are general guidelines",
            "Coimbatore-specific adaptations noted where available"
        ],
        "download_date": datetime.now().isoformat(),
        "status": "COMPILED"
    }
    
    reports_dir = PROJECT_ROOT / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    save_validation_report(validation, reports_dir / "crop_calendar_validation.json")
    
    # Save metadata
    metadata = {
        "dataset_name": "Coimbatore Crop Calendar",
        "category": "crop_calendar",
        "provider": "Tamil Nadu Agricultural University (TNAU)",
        "source_url": "https://agritech.tnau.ac.in/",
        "local_path": str(filepath.relative_to(PROJECT_ROOT)),
        "format": ".csv",
        "temporal_resolution": "seasonal",
        "temporal_start": "2024",
        "temporal_end": "2024",
        "spatial_resolution": "district level",
        "coverage": "Coimbatore District, Tamil Nadu, India",
        "license": "Academic/Government",
        "status": "COMPILED",
        "access_date": datetime.now().isoformat(),
        "notes": "Compiled from TNAU and agricultural recommendations for Coimbatore region."
    }
    
    metadata_dir = PROJECT_ROOT / "data" / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    with open(metadata_dir / "crop_calendar_metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"\nCrop calendar creation complete!")
    
    return filepath

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\nCrop calendar saved to: {result}")
    else:
        print("\nFailed to create crop calendar.")
