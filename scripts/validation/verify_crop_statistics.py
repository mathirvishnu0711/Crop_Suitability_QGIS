"""Verify crop statistics for anomalies"""
import csv
from pathlib import Path
from collections import defaultdict

csv_path = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\crop_statistics\coimbatore_crop_statistics.csv")

with open(csv_path) as f:
    reader = csv.DictReader(f)
    rows = list(reader)

print(f"Total records: {len(rows)}")
print(f"Years: {sorted(set(r['year'] for r in rows))}")
print(f"Crops: {sorted(set(r['crop'] for r in rows))}")
print(f"Seasons: {sorted(set(r['season'] for r in rows))}")
print()

# Check yield consistency (production/area)
print("=== YIELD CONSISTENCY CHECK ===")
issues = []
for r in rows:
    try:
        area = float(r['area_hectares'])
        prod = float(r['production_metric_tons'])
        yld = float(r['yield_mt_per_hectare'])
        calc_yield = prod / area if area > 0 else 0
        if abs(calc_yield - yld) > 0.1:
            issues.append(f"{r['crop']} {r['year']} {r['season']}: stated yield {yld} vs calc {calc_yield:.2f}")
    except:
        issues.append(f"Parse error: {r}")

if issues:
    for i in issues:
        print(f"  ISSUE: {i}")
else:
    print("  All yields match production/area")

# Check Jowar data completeness
print("\n=== JOWAR DATA COMPLETENESS ===")
jowar = [r for r in rows if r['crop'] == 'Jowar']
print(f"  Jowar records: {len(jowar)}")
for r in jowar:
    print(f"    {r['year']} {r['season']}: {r['area_hectares']} ha")

# Check for suspiciously round numbers
print("\n=== ROUND NUMBER CHECK ===")
round_count = 0
for r in rows:
    for field in ['area_hectares', 'production_metric_tons']:
        val = float(r[field])
        if val >= 1000 and val % 1000 == 0:
            round_count += 1
            if round_count <= 5:
                print(f"  {r['crop']} {r['year']} {r['season']}: {field}={val} (exact thousands)")
print(f"  Total round-thousands: {round_count}/{len(rows)*2}")

# Check Coconut production (seems very high)
print("\n=== COCONUT PRODUCTION CHECK ===")
coconut = [r for r in rows if r['crop'] == 'Coconut']
for r in coconut[:3]:
    area = float(r['area_hectares'])
    prod = float(r['production_metric_tons'])
    print(f"  {r['year']}: {area} ha -> {prod:,.0f} tons ({prod/area:,.0f} tons/ha)")
print("  NOTE: If units are 'million nuts' or 'MT copra', values may be correct.")
print("  If units are metric tons of whole coconut, values seem extremely high.")

# Check total cultivated area per year
print("\n=== TOTAL CULTIVATED AREA PER YEAR ===")
by_year = defaultdict(float)
for r in rows:
    by_year[r['year']] += float(r['area_hectares'])
for year in sorted(by_year):
    sq_km = by_year[year] / 100
    print(f"  {year}: {by_year[year]:,.0f} ha ({sq_km:,.1f} sq km)")

# Check if any crop appears in only some years
print("\n=== CROP YEAR COVERAGE ===")
crops_by_year = defaultdict(set)
for r in rows:
    crops_by_year[r['crop']].add(r['year'])
for crop in sorted(crops_by_year):
    years = sorted(crops_by_year[crop])
    if len(years) < 5:
        print(f"  {crop}: only {years}")
    else:
        print(f"  {crop}: {len(years)} years ({years[0]}-{years[-1]})")
