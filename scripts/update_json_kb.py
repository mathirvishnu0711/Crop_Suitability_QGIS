import csv, json, sys
sys.stdout.reconfigure(encoding='utf-8')
csv_path = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\knowledge\crop_requirements.csv'
json_path = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\knowledge\crop_requirements.json'
with open(csv_path, 'r') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
with open(json_path, 'w') as f:
    json.dump(rows, f, indent=2)
print('Wrote %d entries to JSON' % len(rows))
print('Temperature entries:')
for r in rows:
    if 'temperature' in r['parameter']:
        print('  %s: %s opt=[%s,%s] acc=[%s,%s]' % (r['crop'], r['parameter'], r['optimal_min'], r['optimal_max'], r['acceptable_min'], r['acceptable_max']))
