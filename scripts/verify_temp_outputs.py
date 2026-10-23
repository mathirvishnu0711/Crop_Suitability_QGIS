import rasterio, numpy as np, sys, os, glob
sys.stdout.reconfigure(encoding='utf-8')
out_dir = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\climate\temperature'
tifs = sorted(glob.glob(os.path.join(out_dir, '*.tif')))
print('Files created:', len(tifs))
print()
for f in tifs:
    with rasterio.open(f) as src:
        data = src.read(1)
        nodata = src.nodata
        if nodata is not None:
            valid = data[data != nodata]
        else:
            valid = data[~np.isnan(data)]
        name = os.path.basename(f)
        print(f'{name:45s} {src.width}x{src.height} {src.crs} res={src.res[0]:.4f} min={valid.min():.1f} max={valid.max():.1f} mean={valid.mean():.1f}')

ref_path = r'C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore\data\processed\rainfall\rainfall_annual_mean.tif'
with rasterio.open(ref_path) as ref:
    ref_bounds = ref.bounds
    ref_shape = (ref.height, ref.width)
    ref_crs = ref.crs
    ref_res = ref.res

print()
print('ALIGNMENT CHECK vs Phase 2 reference:')
annual = os.path.join(out_dir, 'temperature_mean_annual_250m.tif')
with rasterio.open(annual) as src:
    crs_ok = str(src.crs) == str(ref_crs)
    shape_ok = (src.height, src.width) == ref_shape
    b = src.bounds
    bounds_ok = (abs(b.left - ref_bounds.left) < 1.0 and abs(b.bottom - ref_bounds.bottom) < 1.0 and abs(b.right - ref_bounds.right) < 1.0 and abs(b.top - ref_bounds.top) < 1.0)
    res_ok = (abs(src.res[0] - ref_res[0]) < 0.1 and abs(src.res[1] - ref_res[1]) < 0.1)
    crs_pass = 'PASS' if crs_ok else 'FAIL'
    shape_pass = 'PASS' if shape_ok else 'FAIL'
    bounds_pass = 'PASS' if bounds_ok else 'FAIL'
    res_pass = 'PASS' if res_ok else 'FAIL'
    overall = 'PASS' if all([crs_ok, shape_ok, bounds_ok, res_ok]) else 'FAIL'
    print(f'  CRS match:     {crs_pass} ({src.crs} vs {ref_crs})')
    print(f'  Shape match:   {shape_pass} ({(src.height, src.width)} vs {ref_shape})')
    print(f'  Bounds match:  {bounds_pass}')
    print(f'  Resolution:    {res_pass} ({src.res} vs {ref_res})')
    print(f'  OVERALL:       {overall}')
