import rasterio, numpy as np, sys, os
sys.stdout.reconfigure(encoding='utf-8')

ref_path = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\rainfall\rainfall_annual_mean_250m.tif'
annual = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\climate\temperature\temperature_mean_annual_250m.tif'

with rasterio.open(ref_path) as ref:
    ref_bounds = ref.bounds
    ref_shape = (ref.height, ref.width)
    ref_crs = ref.crs
    ref_res = ref.res
    print('Reference: CRS=%s shape=%dx%d res=(%.1f, %.1f)' % (ref_crs, ref.width, ref.height, ref_res[0], ref_res[1]))

with rasterio.open(annual) as src:
    b = src.bounds
    crs_ok = str(src.crs) == str(ref_crs)
    shape_ok = (src.height, src.width) == ref_shape
    bounds_ok = (abs(b.left - ref_bounds.left) < 1.0 and abs(b.bottom - ref_bounds.bottom) < 1.0 and abs(b.right - ref_bounds.right) < 1.0 and abs(b.top - ref_bounds.top) < 1.0)
    res_ok = (abs(src.res[0] - ref_res[0]) < 0.1 and abs(src.res[1] - ref_res[1]) < 0.1)
    
    print('Temperature: CRS=%s shape=%dx%d res=(%.1f, %.1f)' % (src.crs, src.width, src.height, src.res[0], src.res[1]))
    print()
    print('ALIGNMENT CHECK:')
    print('  CRS:     %s' % ('PASS' if crs_ok else 'FAIL'))
    print('  Shape:   %s (%dx%d vs %dx%d)' % ('PASS' if shape_ok else 'FAIL', src.height, src.width, ref_shape[0], ref_shape[1]))
    print('  Bounds:  %s' % ('PASS' if bounds_ok else 'FAIL'))
    print('  Res:     %s (%.1f,%.1f vs %.1f,%.1f)' % ('PASS' if res_ok else 'FAIL', src.res[0], src.res[1], ref_res[0], ref_res[1]))
    overall = 'PASS' if all([crs_ok, shape_ok, bounds_ok, res_ok]) else 'FAIL'
    print('  OVERALL: %s' % overall)
