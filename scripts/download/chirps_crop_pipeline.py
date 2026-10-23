"""
CHIRPS Phase 2: Crop existing .gz files + download missing months
Uses lenient coverage check (within 1 CHIRPS pixel of bbox).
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
LOG_FILE = PROJECT_ROOT / "reports" / "chirps_download_log.json"

GLOBAL_DIR.mkdir(parents=True, exist_ok=True)
CROPPED_DIR.mkdir(parents=True, exist_ok=True)
(PROJECT_ROOT / "reports").mkdir(parents=True, exist_ok=True)

# Coimbatore bounding box
BBOX = {"min_lon": 76.6474, "min_lat": 10.2087, "max_lon": 77.1690, "max_lat": 11.3968}

BASE_URL = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/"

CHIRPS_PIXEL = 0.05  # ~5.5km resolution


def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print("[{}] {}".format(ts, msg), flush=True)


def validate_geotiff_lenient(path):
    """Validate with 1-pixel tolerance for coverage."""
    try:
        with rasterio.open(path) as src:
            data = src.read(1)
            b = src.bounds
            tol = CHIRPS_PIXEL * 1.5  # tolerance = 1.5 pixels
            covers = (b.left <= BBOX["min_lon"] + tol and
                     b.bottom <= BBOX["min_lat"] + tol and
                     b.right >= BBOX["max_lon"] - tol and
                     b.top >= BBOX["max_lat"] - tol)
            has_data = np.sum(data > 0) > 0
            return {
                "valid": True,
                "covers": covers,
                "has_data": has_data,
                "width": src.width,
                "height": src.height,
                "bounds": [b.left, b.bottom, b.right, b.top],
                "min": float(data[data > 0].min()) if has_data else 0,
                "max": float(data[data > 0].max()) if has_data else 0,
                "mean": float(data[data > 0].mean()) if has_data else 0,
            }
    except Exception as e:
        return {"valid": False, "error": str(e)[:200]}


def crop_to_bbox(global_tif, cropped_tif):
    """Crop global raster to Coimbatore bbox with 1-pixel buffer."""
    with rasterio.open(global_tif) as src:
        # Add 1-pixel buffer on each side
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
        # Clamp to raster bounds
        window = rasterio.windows.Window(
            window.col_off,
            window.row_off,
            min(window.width, src.width - window.col_off),
            min(window.height, src.height - window.row_off)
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

    # Validate
    val = validate_geotiff_lenient(cropped_tif)
    if val["valid"] and val["covers"] and val["has_data"]:
        return True, val
    return False, val


def decompress_gzip(gz_path, out_path):
    try:
        with gzip.open(gz_path, 'rb') as f_in:
            with open(out_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        return True
    except Exception as e:
        log("  Decompress error: {}".format(str(e)[:100]))
        return False


def download_with_retry(url, dest_path, max_retries=5, initial_backoff=5):
    backoff = initial_backoff
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=(30, 120), stream=True)
            if response.status_code == 200:
                with open(dest_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=65536):
                        f.write(chunk)
                return True
            elif response.status_code == 404:
                return False
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            log("  Attempt {}/{} failed: {}".format(attempt, max_retries, type(e).__name__))
        except Exception as e:
            log("  Attempt {}/{} failed: {}".format(attempt, max_retries, str(e)[:60]))
        if attempt < max_retries:
            time.sleep(backoff)
            backoff = min(backoff * 2, 120)
    return False


def process_existing_gz():
    """Process all existing .gz files: decompress, crop, delete global."""
    gz_files = sorted(GLOBAL_DIR.glob("chirps-v2.0.*.tif.gz"))
    log("Found {} existing .gz files to process".format(len(gz_files)))

    for gz_path in gz_files:
        # Extract year.month from filename
        parts = gz_path.stem.replace("chirps-v2.0.", "").split(".")
        year, month = int(parts[0]), int(parts[1])
        base_name = "chirps-v2.0.{}.{:02d}".format(year, month)
        cropped_tif = CROPPED_DIR / (base_name + ".tif")

        # Skip if already cropped and valid
        if cropped_tif.exists() and cropped_tif.stat().st_size > 5000:
            val = validate_geotiff_lenient(cropped_tif)
            if val["valid"] and val["covers"]:
                log("[{:04d}-{:02d}] Already cropped, skipping".format(year, month))
                # Delete the .gz to save space
                gz_path.unlink(missing_ok=True)
                continue

        log("[{:04d}-{:02d}] Processing existing .gz...".format(year, month))

        # Decompress
        global_tif = GLOBAL_DIR / (base_name + ".tif")
        if not decompress_gzip(gz_path, global_tif):
            gz_path.unlink(missing_ok=True)
            continue

        # Verify gzip was complete
        if global_tif.stat().st_size < 100000:
            log("  Decompressed file too small, likely corrupt")
            global_tif.unlink(missing_ok=True)
            gz_path.unlink(missing_ok=True)
            continue

        # Crop
        success, val = crop_to_bbox(global_tif, cropped_tif)
        if success:
            size_kb = cropped_tif.stat().st_size / 1024
            log("  OK: {} ({:.1f} KB, {}x{}, rainfall range {:.1f}-{:.1f}mm)".format(
                cropped_tif.name, size_kb, val["width"], val["height"], val["min"], val["max"]))
        else:
            log("  Crop failed: {}".format(val))
            cropped_tif.unlink(missing_ok=True)

        # Clean up global files
        global_tif.unlink(missing_ok=True)
        gz_path.unlink(missing_ok=True)


def download_missing_months():
    """Download months that don't have cropped output yet."""
    completed = set()
    for f in CROPPED_DIR.glob("chirps-v2.0.*.tif"):
        if f.stat().st_size > 5000:
            completed.add(f.stem)

    log("Already completed: {} months".format(len(completed)))
    total_needed = 120  # 2015-2024
    remaining = total_needed - len(completed)
    log("Remaining to download: {} months".format(remaining))

    for year in range(2015, 2025):
        for month in range(1, 13):
            base_name = "chirps-v2.0.{}.{:02d}".format(year, month)
            if base_name in completed:
                continue

            cropped_tif = CROPPED_DIR / (base_name + ".tif")
            gz_name = base_name + ".tif.gz"
            global_tif = GLOBAL_DIR / (base_name + ".tif")
            gz_path = GLOBAL_DIR / gz_name

            log("[{:04d}-{:02d}] Downloading...".format(year, month))

            # Download
            url = BASE_URL + gz_name
            if not download_with_retry(url, gz_path):
                log("  FAILED to download")
                continue

            if gz_path.stat().st_size < 1000:
                log("  Downloaded file too small ({} bytes)".format(gz_path.stat().st_size))
                gz_path.unlink(missing_ok=True)
                continue

            # Decompress
            if not decompress_gzip(gz_path, global_tif):
                gz_path.unlink(missing_ok=True)
                continue

            # Crop
            success, val = crop_to_bbox(global_tif, cropped_tif)
            if success:
                size_kb = cropped_tif.stat().st_size / 1024
                log("  OK: {} ({:.1f} KB, {}x{}, rainfall {:.1f}-{:.1f}mm)".format(
                    cropped_tif.name, size_kb, val["width"], val["height"], val["min"], val["max"]))
            else:
                log("  Crop failed: {}".format(val))
                cropped_tif.unlink(missing_ok=True)

            # Clean up
            global_tif.unlink(missing_ok=True)
            gz_path.unlink(missing_ok=True)

            time.sleep(1)  # Be nice to server


def main():
    log("=" * 60)
    log("CHIRPS Monthly Crop Pipeline (Interrupt-Safe)")
    log("=" * 60)
    log("Bounding box: {}".format(BBOX))

    # Phase 1: Process existing .gz files locally (no network)
    log("\n--- PHASE 1: Process existing .gz files ---")
    process_existing_gz()

    # Phase 2: Download remaining months
    log("\n--- PHASE 2: Download remaining months ---")
    download_missing_months()

    # Final summary
    cropped_files = sorted(CROPPED_DIR.glob("chirps-v2.0.*.tif"))
    valid_count = 0
    for f in cropped_files:
        val = validate_geotiff_lenient(f)
        if val["valid"] and val["covers"]:
            valid_count += 1

    log("\n" + "=" * 60)
    log("FINAL SUMMARY")
    log("=" * 60)
    log("Total cropped files: {}".format(len(cropped_files)))
    log("Valid & covering Coimbatore: {}".format(valid_count))
    log("Missing: {}".format(120 - valid_count))

    # Clean up any remaining .gz
    for gz in GLOBAL_DIR.glob("*.gz"):
        gz.unlink(missing_ok=True)

    summary = {
        "date": datetime.now().isoformat(),
        "bbox": BBOX,
        "total_cropped": len(cropped_files),
        "valid": valid_count,
        "missing": 120 - valid_count,
    }
    (PROJECT_ROOT / "reports" / "chirps_monthly_summary.json").write_text(
        json.dumps(summary, indent=2)
    )
    log("Report saved: chirps_monthly_summary.json")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("\nInterrupted. Progress preserved.")
    except Exception as e:
        log("\nFATAL: {}".format(e))
        traceback.print_exc()
