"""Test Open-Meteo API for gridded temperature"""
import requests
import json
from pathlib import Path

PROJ = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
OUT_DIR = PROJ / "data" / "raw" / "climate" / "temperature"
OUT_DIR.mkdir(parents=True, exist_ok=True)

lat, lon = 10.8, 76.95

print("Testing Open-Meteo Historical Weather API...")
url = (
    f"https://archive-api.open-meteo.com/v1/archive"
    f"?latitude={lat}&longitude={lon}"
    f"&start_date=2015-01-01&end_date=2024-12-31"
    f"&daily=temperature_2m_max,temperature_2m_min,temperature_2m_mean"
    f"&timezone=Asia/Kolkata"
)
r = requests.get(url, timeout=60)
print(f"Status: {r.status_code}")

if r.status_code == 200:
    data = r.json()
    d = data.get("daily", {})
    dates = d.get("time", [])
    tmean = [t for t in d.get("temperature_2m_mean", []) if t is not None]
    tmax = [t for t in d.get("temperature_2m_max", []) if t is not None]
    tmin = [t for t in d.get("temperature_2m_min", []) if t is not None]

    print(f"Date range: {dates[0]} to {dates[-1]}")
    print(f"Total days: {len(dates)}")
    print(f"T2M_MEAN: {min(tmean):.1f} to {max(tmean):.1f} C (avg {sum(tmean)/len(tmean):.1f})")
    print(f"T2M_MAX: {min(tmax):.1f} to {max(tmax):.1f} C (avg {sum(tmax)/len(tmax):.1f})")
    print(f"T2M_MIN: {min(tmin):.1f} to {max(tmin):.1f} C (avg {sum(tmin)/len(tmin):.1f})")

    # Save as JSON
    out = OUT_DIR / "open_meteo_daily_2015_2024.json"
    with open(out, "w") as f:
        json.dump(data, f)
    print(f"\nSaved: {out.name} ({out.stat().st_size/1024:.1f} KB)")

    # Convert to monthly summary
    from collections import defaultdict
    monthly = defaultdict(lambda: {"tmean": [], "tmax": [], "tmin": []})
    for i, date in enumerate(dates):
        ym = date[:7]  # YYYY-MM
        if d["temperature_2m_mean"][i] is not None:
            monthly[ym]["tmean"].append(d["temperature_2m_mean"][i])
        if d["temperature_2m_max"][i] is not None:
            monthly[ym]["tmax"].append(d["temperature_2m_max"][i])
        if d["temperature_2m_min"][i] is not None:
            monthly[ym]["tmin"].append(d["temperature_2m_min"][i])

    csv_path = OUT_DIR / "open_meteo_monthly_temperature.csv"
    with open(csv_path, "w") as f:
        f.write("date,t2m_mean_c,t2m_max_c,t2m_min_c\n")
        for ym in sorted(monthly.keys()):
            m = monthly[ym]
            if m["tmean"] and m["tmax"] and m["tmin"]:
                f.write(f"{ym},{sum(m['tmean'])/len(m['tmean']):.1f},"
                       f"{sum(m['tmax'])/len(m['tmax']):.1f},"
                       f"{sum(m['tmin'])/len(m['tmin']):.1f}\n")
    print(f"Saved monthly: {csv_path.name}")

    # Verify monthly data
    with open(csv_path) as f:
        lines = f.readlines()
    print(f"Monthly records: {len(lines)-1}")
else:
    print(f"Error: {r.text[:300]}")
