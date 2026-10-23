import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore/scripts')
from phase4a_click_location_engine import SuitabilityEngine

eng = SuitabilityEngine()
eng.load()

tests = [
    ('Central plains (agricultural)', 725875, 1216625),
    ('Western Ghats (high terrain)', 690000, 1250000),
    ('Southern/Pollachi area', 725000, 1155000),
    ('Eastern agricultural', 745000, 1200000),
    ('Northern transition', 735000, 1240000),
]

print('=' * 70)
print('CLICK-LOCATION ENGINE TEST')
print('=' * 70)

for label, x, y in tests:
    result = eng.query_by_xy(x, y)
    print()
    print(f'--- {label} ---')
    cid = result['cell_id']
    xv = result['x_utm']
    yv = result['y_utm']
    print(f'  Cell ID: {cid}')
    print(f'  Location: x={xv:.0f}, y={yv:.0f}')
    env = result['environmental']
    ph = env['soil_ph']
    sand = env['soil_sand']
    clay = env['soil_clay']
    slope = env['slope_degrees']
    rain = env['rainfall_mm']
    elev = env['elevation_m']
    print(f'  Environmental:')
    print(f'    pH={ph:.1f}, Sand={sand:.0f}%, Clay={clay:.0f}%')
    print(f'    Slope={slope:.1f} deg, Rain={rain:.0f} mm/yr, Elev={elev:.0f} m')
    best = result['best_crop']
    bs = result['best_score']
    print(f'  Best crop: {best} ({bs:.4f})')
    top3 = result['top_crops']
    print(f'  Top 3:')
    for tc in top3:
        rank = tc['rank']
        crop = tc['crop']
        score = tc['score']
        margin_str = ''
        if rank == 1 and len(top3) > 1:
            margin = score - top3[1]['score']
            margin_str = f' (margin={margin:.4f})'
        comps = tc['components']
        print(f'    #{rank} {crop}: {score:.4f}{margin_str}')
        print(f'       ph={comps["ph"]:.2f} rf={comps["rainfall"]:.2f} tex={comps["texture"]:.2f} slope={comps["slope"]:.2f}')
    ec = result['evidence_completeness']
    print(f'  Evidence completeness: {ec}')

print()
print('=' * 70)
print('ENGINE TEST COMPLETE')
print('=' * 70)
