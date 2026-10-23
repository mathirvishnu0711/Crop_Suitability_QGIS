"""
CHIRPS Monthly Interrupt-Safe Download + Crop to Coimbatore BBOX
=================================================================
- Skips already-cropped outputs
- Downloads one month at a time
- Crops immediately after download
- Deletes global file after successful crop
- Retries with exponential backoff
- Validates gzip, GeoTIFF, geographic coverage
- Preserves progress on interruption
"""
import requests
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

PROJECT_ROOT = Path(r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore")
GLOBAL_DIR = PROJECT_ROOT / "data" / "raw" / "climate" / "chirps_monthly"
CROPPED_DIR = PROJECT_ROOT / "data" / "processed" / "climate" / "chirps_monthly_cropped"
LOG_FILE = PROJECT_ROOT / "reports" / "chirps_download_log.json"

GLOBAL_DIR.mkdir(parents=True, exist_ok=True)
CROPPED_DIR.mkdir(parents=True, exist_ok=True)
(PROJECT_ROOT / "reports").mkdir(parents=True, exist_ok=True)

# Coimbatore bounding box (GADM verified)
BBOX = {"min_lon": 76.6474, "min_lat": 10.2087, "max_lon": 77.1690, "max_lat": 11.3968}

BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/"

MAX_RETRIES = 5
INITIAL_BACKOFF = 5  # seconds


def log(msg, log_data=None):
    ts = datetime.now().strftime("%H:%M:%S")
    print("[{}] {}".format(ts, msg))
    if log_data:
        _append_log(log_data)


def _append_log(entry):
    existing = []
    if LOG_FILE.exists():
        try:
            existing = json.loads(LOG_FILE.read_text())
        except:
            existing = []
    existing.append(entry)
    LOG_FILE.write_text(json.dumps(existing, indent=2))


def get_expected_months():
    months = []
    for year in range(2015, 2025):
        for month in range(1, 13):
            months.append((year, month))
    return months


def get_completed_cropped():
    completed = set()
    for f in CROPPED_DIR.glob("chirps-v2.0.*.tif"):
        name = f.stem
        if f.stat().st_size > 5000:
            completed.add(name)
    return completed


def validate_geotiff(path):
    try:
        with rasterio.open(path) as src:
            data = src.read(1)
            bounds = src.bounds
            covers = (bounds.left <= BBOX["min_lon"] and
                     bounds.bottom <= BBOX["min_lat"] and
                     bounds.right >= BBOX["max_lon"] and
                     bounds.top >= BBOX["max_lat"])
            has_data = np.sum(data > 0) > 0
            return {
                "valid": True,
                "covers": covers,
                "has_data": has_data,
                "width": src.width,
                "height": src.height,
                "crs": str(src.crs),
                "bounds": [bounds.left, bounds.bottom, bounds.right, bounds.top],
                "min": float(data.min()),
                "max": float(data.max()),
            }
    except Exception as e:
        return {"valid": False, "error": str(e)[:200]}


def download_with_retry(url, dest_path):
    backoff = INITIAL_BACKOFF
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=(30, 120), stream=True)
            if response.status_code == 200:
                with open(dest_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=65536):
                        f.write(chunk)
                return True
            elif response.status_code == 404:
                return False  # File doesn't exist, no retry
            else:
                log("  Attempt {} failed: HTTP {}".format(attempt, response.status_code))
        except requests.exceptions.ConnectionError as e:
            log("  Attempt {} failed: Connection error".format(attempt))
        except requests.exceptions.Timeout:
            log("  Attempt {} failed: Timeout".format(attempt))
        except Exception as e:
            log("  Attempt {} failed: {}".format(attempt, str(e)[:80]))

        if attempt < MAX_RETRIES:
            log("  Retrying in {}s...".format(backoff))
            time.sleep(backoff)
            backoff = min(backoff * 2, 120)
    return False


def decompress_gzip(gz_path, out_path):
    try:
        with gzip.open(gz_path, 'rb') as f_in:
            with open(out_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        return True
    except gzip.BadGzipFile:
        log("  Bad gzip file: {}".format(gz_path.name))
        return False
    except Exception as e:
        log("  Decompress error: {}".format(str(e)[:100]))
        return False


def crop_to_bbox(global_tif, cropped_tif, year, month):
    try:
        with rasterio.open(global_tif) as src:
            window = from_bounds(
                BBOX["min_lon"], BBOX["min_lat"],
                BBOX["max_lon"], BBOX["max_lat"],
                src.transform
            )
            # Round window to integer pixels
            window = rasterio.windows.Window(
                int(window.col_off), int(window.row_off),
                int(window.width), int(window.height)
            )
            data = src.read(1, window=window)
            transform = src.window_transform(window)

            profile = src.profile.copy()
            profile.update({
                'width': data.shape[1],
                'height': data.shape[0],
                'transform': transform,
                'compress': 'deflate',
            })

            with rasterio.open(cropped_tif, 'w', **profile) as dst:
                dst.write(data, 1)

        # Validate the cropped file
        val = validate_geotiff(cropped_tif)
        if val["valid"] and val["covers"] and val["has_data"]:
            return True
        else:
            log("  Cropped file validation failed: {}".format(val))
            return False
    except Exception as e:
        log("  Crop error: {}".format(str(e)[:100]))
        return False


def process_month(year, month):
    base_name = "chirps-v2.0.{}.{:02d}".format(year, month)
    gz_name = base_name + ".tif.gz"
    global_tif_name = base_name + ".tif"
    cropped_tif_name = base_name + ".tif"

    cropped_path = CROPPED_DIR / cropped_tif_name
    global_path = GLOBAL_DIR / global_tif_name
    gz_path = GLOBAL_DIR / gz_name

    # Skip if already cropped and valid
    if cropped_path.exists() and cropped_path.stat().st_size > 5000:
        val = validate_geotiff(cropped_path)
        if val["valid"] and val["covers"]:
            return "skip"

    # Step 1: Download global .tif.gz
    url = BASE_URL + gz_name
    log("  Downloading {}...".format(gz_name))

    if not download_with_retry(url, gz_path):
        log("  FAILED to download {}".format(gz_name))
        return "download_failed"

    # Step 2: Verify gzip integrity
    if gz_path.stat().st_size < 1000:
        log("  Downloaded file too small ({} bytes), likely 404 page".format(gz_path.stat().st_size))
        gz_path.unlink(missing_ok=True)
        return "download_failed"

    # Step 3: Decompress
    log("  Decompressing...")
    if not decompress_gzip(gz_path, global_path):
        gz_path.unlink(missing_ok=True)
        global_path.unlink(missing_ok=True)
        return "decompress_failed"

    # Step 4: Validate global GeoTIFF
    val = validate_geotiff(global_path)
    if not val["valid"] or not val["covers"]:
        log("  Global file validation failed: {}".format(val))
        gz_path.unlink(missing_ok=True)
        global_path.unlink(missing_ok=True)
        return "validate_failed"

    # Step 5: Crop to Coimbatore bbox
    log("  Cropping to Coimbatore bbox...")
    if not crop_to_bbox(global_path, cropped_path, year, month):
        global_path.unlink(missing_ok=True)
        cropped_path.unlink(missing_ok=True)
        return "crop_failed"

    # Step 6: Delete global file to save space
    global_path.unlink(missing_ok=True)
    gz_path.unlink(missing_ok=True)

    # Get cropped file size
    size_kb = cropped_path.stat().st_size / 1024
    log("  DONE: {} ({:.1f} KB)".format(cropped_tif_name, size_kb))
    return "ok"


def main():
    log("CHIRPS Monthly Download + Crop (Interrupt-Safe)")
    log("Bounding box: {}".format(BBOX))

    completed = get_completed_cropped()
    log("Already completed: {} months".format(len(completed)))

    months = get_expected_months()
    stats = {"ok": 0, "skip": 0, "failed": 0, "failed_months": []}

    for year, month in months:
        base_name = "chirps-v2.0.{}.{:02d}".format(year, month)

        if base_name in completed:
            stats["skip"] += 1
            continue

        log("[{:04d}-{:02d}] Processing...".format(year, month))
        result = process_month(year, month)

        if result == "ok":
            stats["ok"] += 1
        elif result == "skip":
            stats["skip"] += 1
        else:
            stats["failed"] += 1
            stats["failed_months"].append(base_name)
            log("  FAILED: {}".format(result))

        # Brief pause between downloads
        time.sleep(1)

    log("=" * 50)
    log("SUMMARY")
    log("=" * 50)
    log("Newly downloaded+cropped: {}".format(stats["ok"]))
    log("Already completed (skipped): {}".format(stats["skip"]))
    log("Failed: {}".format(stats["failed"]))

    if stats["failed_months"]:
        log("Failed months: {}".format(stats["failed_months"]))

    # Count final files
    final_files = list(CROPPED_DIR.glob("chirps-v2.0.*.tif"))
    log("Total cropped files: {}".format(len(final_files)))

    # Save summary
    summary = {
        "date": datetime.now().isoformat(),
        "bbox": BBOX,
        "period": "2015-2024",
        "stats": stats,
        "total_cropped_files": len(final_files),
    }
    (PROJECT_ROOT / "reports" / "chirps_monthly_summary.json").write_text(
        json.dumps(summary, indent=2)
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("\nInterrupted by user. Progress preserved.")
    except Exception as e:
        log("\nFATAL ERROR: {}".format(str(e)))
        traceback.print_exc()
