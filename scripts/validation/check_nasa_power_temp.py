"""Check NASA POWER temperature data quality"""
import csv
from pathlib import Path

csv_path = Path(r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\raw\climate\nasa_power\nasa_power_monthly.csv')
with open(csv_path) as f:
    reader = csv.DictReader(f)
    rows = list(reader)

print(f'Records: {len(rows)}')
print(f'Columns: {list(rows[0].keys())}')
print()

temps = [float(r['T2M']) for r in rows if r['T2M']]
tmax = [float(r['T2M_MAX']) for r in rows if r['T2M_MAX']]
tmin = [float(r['T2M_MIN']) for r in rows if r['T2M_MIN']]

print(f'T2M (mean temp): min={min(temps):.1f}C max={max(temps):.1f}C mean={sum(temps)/len(temps):.1f}C')
print(f'T2M_MAX: min={min(tmax):.1f}C max={max(tmax):.1f}C mean={sum(tmax)/len(tmax):.1f}C')
print(f'T2M_MIN: min={min(tmin):.1f}C max={max(tmin):.1f}C mean={sum(tmin)/len(tmin):.1f}C')
print()

dates = [r['date'] for r in rows]
print(f'Date range: {dates[0]} to {dates[-1]}')
print(f'Total months: {len(rows)}')

print()
print('Sample monthly data (first 12):')
for r in rows[:12]:
    print(f"  {r['date']}: T2M={r['T2M']}C T2M_MAX={r['T2M_MAX']}C T2M_MIN={r['T2M_MIN']}C")

# Check for missing values
missing = sum(1 for r in rows if not r['T2M'])
print(f'\nMissing T2M values: {missing}/{len(rows)}')
