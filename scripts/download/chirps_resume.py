"""
Resume CHIRPS download for remaining months only.
Fixes: lower file-size threshold, skip existing crops.
"""
import gzip
import shutil
import json
import time
import traceback
from pathlib import Path
from datetime import datetime

import rasterio
from rasterio.windows import from_bounds
import numpy as np
import requests

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
GLOBAL_DIR = PROJECT_ROOT / "data" / "raw" / "climate" / "chirps_monthly"
CROPPED_DIR = PROJECT_ROOT / "data" / "processed" / "climate" / "chirps_monthly_cropped"

GLOBAL_DIR.mkdir(parents=True, exist_ok=True)
CROPPED_DIR.mkdir(parents=True, exist_ok=True)

BBOX = {"min_lon": 76.6474, "min_lat": 10.2087, "max_lon": 77.1690, "max_lat": 11.3968}
BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/"
CHIRPS_PIXEL = 0.05
MAX_RETRIES = 5
INITIAL_BACKOFF = 5


def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print("[{}] {}".format(ts, msg), flush=True)


def validate_crop(path):
    try:
        with rasterio.open(path) as src:
            data = src.read(1)
            b = src.bounds
            tol = CHIRPS_PIXEL * 1.5
            covers = (b.left <= BBOX["min_lon"] + tol and
                     b.bottom <= BBOX["min_lat"] + tol and
                     b.right >= BBOX["max_lon"] - tol and
                     b.top >= BBOX["max_lat"] - tol)
            rain_pos = data[data > 0]
            return {
                "valid": True, "covers": covers,
                "has_data": len(rain_pos) > 0,
                "w": src.width, "h": src.height,
                "min": float(rain_pos.min()) if len(rain_pos) > 0 else 0,
                "max": float(rain_pos.max()) if len(rain_pos) > 0 else 0,
            }
    except Exception as e:
        return {"valid": False, "error": str(e)[:100]}


def get_completed():
    completed = set()
    for f in CROPPED_DIR.glob("chirps-v2.0.*.tif"):
        if f.stat().st_size > 200:  # Very low threshold - even 1 pixel is valid
            val = validate_crop(f)
            if val.get("valid") and val.get("covers"):
                completed.add(f.stem)
    return completed


def download_retry(url, dest):
    backoff = INITIAL_BACKOFF
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            r = requests.get(url, timeout=(30, 120), stream=True)
            if r.status_code == 200:
                with open(dest, 'wb') as f:
                    for chunk in r.iter_content(65536):
                        f.write(chunk)
                return True
            elif r.status_code == 404:
                return False
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            log("    Retry {}/{} in {}s".format(attempt, MAX_RETRIES, backoff))
        except Exception as e:
            log("    Retry {}/{}: {}".format(attempt, MAX_RETRIES, str(e)[:50]))
        if attempt < MAX_RETRIES:
            time.sleep(backoff)
            backoff = min(backoff * 2, 120)
    return False


def process_one(year, month):
    base = "chirps-v2.0.{}.{:02d}".format(year, month)
    cropped = CROPPED_DIR / (base + ".tif")
    gz = GLOBAL_DIR / (base + ".tif.gz")
    gtif = GLOBAL_DIR / (base + ".tif")

    # Skip if already valid
    if cropped.exists() and cropped.stat().st_size > 200:
        val = validate_crop(cropped)
        if val.get("valid") and val.get("covers"):
            return "skip"

    # Download
    url = BASE_URL + base + ".tif.gz"
    log("  Downloading {}...".format(base + ".tif.gz"))
    if not download_retry(url, gz):
        log("  FAILED download")
        return "download_failed"

    if gz.stat().st_size < 1000:
        log("  Too small ({} B), likely 404".format(gz.stat().st_size))
        gz.unlink(missing_ok=True)
        return "download_failed"

    # Decompress
    try:
        with gzip.open(gz, 'rb') as fi:
            with open(gtif, 'wb') as fo:
                shutil.copyfileobj(fi, fo)
    except Exception as e:
        log("  Decompress failed: {}".format(str(e)[:60]))
        gz.unlink(missing_ok=True)
        gtif.unlink(missing_ok=True)
        return "decompress_failed"
    gz.unlink(missing_ok=True)

    if gtif.stat().st_size < 100000:
        log("  Decompressed too small ({} B)".format(gtif.stat().st_size))
        gtif.unlink(missing_ok=True)
        return "decompress_failed"

    # Crop
    try:
        with rasterio.open(gtif) as src:
            window = from_bounds(
                BBOX["min_lon"] - CHIRPS_PIXEL, BBOX["min_lat"] - CHIRPS_PIXEL,
                BBOX["max_lon"] + CHIRPS_PIXEL, BBOX["max_lat"] + CHIRPS_PIXEL,
                src.transform
            )
            window = rasterio.windows.Window(
                max(0, int(window.col_off)),
                max(0, int(window.row_off)),
                int(np.ceil(window.width)) + 1,
                int(np.ceil(window.height)) + 1
            )
            window = rasterio.windows.Window(
                window.col_off, window.row_off,
                min(window.width, src.width - window.col_off),
                min(window.height, src.height - window.row_off)
            )
            data = src.read(1, window=window)
            transform = src.window_transform(window)
            profile = src.profile.copy()
            profile.update(width=data.shape[1], height=data.shape[0],
                          transform=transform, compress='deflate')
            with rasterio.open(cropped, 'w', **profile) as dst:
                dst.write(data, 1)
    except Exception as e:
        log("  Crop failed: {}".format(str(e)[:80]))
        gtif.unlink(missing_ok=True)
        cropped.unlink(missing_ok=True)
        return "crop_failed"

    gtif.unlink(missing_ok=True)

    val = validate_crop(cropped)
    if val.get("valid") and val.get("covers"):
        log("  OK: {}x{}, rainfall {:.1f}-{:.1f}mm".format(
            val["w"], val["h"], val["min"], val["max"]))
        return "ok"
    else:
        log("  Validation failed: {}".format(val))
        cropped.unlink(missing_ok=True)
        return "validate_failed"


def main():
    log("=" * 60)
    log("CHIRPS RESUME - Remaining months only")
    log("=" * 60)

    completed = get_completed()
    log("Already completed: {} / 120 months".format(len(completed)))

    stats = {"ok": 0, "skip": 0, "failed": 0, "failed_months": []}

    for year in range(2015, 2025):
        for month in range(1, 13):
            base = "chirps-v2.0.{}.{:02d}".format(year, month)
            if base in completed:
                stats["skip"] += 1
                continue

            log("[{:04d}-{:02d}]".format(year, month))
            result = process_one(year, month)

            if result == "ok":
                stats["ok"] += 1
            elif result == "skip":
                stats["skip"] += 1
            else:
                stats["failed"] += 1
                stats["failed_months"].append(base)

            time.sleep(0.5)

    log("\n" + "=" * 60)
    log("SUMMARY")
    log("=" * 60)
    log("New downloads: {}".format(stats["ok"]))
    log("Already done: {}".format(stats["skip"]))
    log("Failed: {}".format(stats["failed"]))
    if stats["failed_months"]:
        log("Failed: {}".format(stats["failed_months"]))

    total = list(CROPPED_DIR.glob("chirps-v2.0.*.tif"))
    valid_total = sum(1 for f in total if validate_crop(f).get("covers"))
    log("Total valid cropped: {} / 120".format(valid_total))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Interrupted. Progress preserved.")
    except Exception as e:
        log("FATAL: {}".format(e))
        traceback.print_exc()
