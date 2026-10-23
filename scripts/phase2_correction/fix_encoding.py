"""Fix encoding in report script"""
path = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\scripts\phase2_correction\13_update_reports.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    "open(os.path.join(reports_dir, 'FEATURE_ALIGNMENT_REPORT.md'), 'w')",
    "open(os.path.join(reports_dir, 'FEATURE_ALIGNMENT_REPORT.md'), 'w', encoding='utf-8')"
)
content = content.replace(
    "open(os.path.join(reports_dir, 'FEATURE_STATISTICS.md'), 'w')",
    "open(os.path.join(reports_dir, 'FEATURE_STATISTICS.md'), 'w', encoding='utf-8')"
)
content = content.replace(
    "open(os.path.join(reports_dir, 'PHASE2_COMPLETION_REPORT.md'), 'w')",
    "open(os.path.join(reports_dir, 'PHASE2_COMPLETION_REPORT.md'), 'w', encoding='utf-8')"
)
content = content.replace(
    "open(os.path.join(reports_dir, 'SOIL_DEPTH_RECOMMENDATION.md'), 'w')",
    "open(os.path.join(reports_dir, 'SOIL_DEPTH_RECOMMENDATION.md'), 'w', encoding='utf-8')"
)
content = content.replace(
    "open(os.path.join(reports_dir, 'TEMPERATURE_SPATIAL_GAP.md'), 'w')",
    "open(os.path.join(reports_dir, 'TEMPERATURE_SPATIAL_GAP.md'), 'w', encoding='utf-8')"
)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed encoding')
