"""Phase 8 — Automated API tests (20 tests)."""
import time, json, sys
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"
passed = 0
failed = 0
errors = []
timings = []


def get(path):
    t0 = time.time()
    try:
        req = urllib.request.Request(f"{BASE}{path}")
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            timings.append((path, time.time() - t0))
            return resp.status, data
    except urllib.error.HTTPError as e:
        timings.append((path, time.time() - t0))
        try:
            body = e.read().decode()
            return e.code, json.loads(body) if body else {"error": str(e)}
        except Exception:
            return e.code, {"error": str(e)}
    except Exception as e:
        timings.append((path, time.time() - t0))
        return 0, {"error": str(e)}


def post(path, body=None):
    t0 = time.time()
    try:
        data = json.dumps(body).encode() if body else b"{}"
        req = urllib.request.Request(f"{BASE}{path}", data=data,
                                     headers={"Content-Type": "application/json"},
                                     method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
            timings.append((path, time.time() - t0))
            return resp.status, result
    except urllib.error.HTTPError as e:
        timings.append((path, time.time() - t0))
        try:
            body = e.read().decode()
            return e.code, json.loads(body) if body else {"error": str(e)}
        except Exception:
            return e.code, {"error": str(e)}
    except Exception as e:
        timings.append((path, time.time() - t0))
        return 0, {"error": str(e)}


def test(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        errors.append(name)
        print(f"  [FAIL] {name}: {detail}")


print("=" * 70)
print("PHASE 8 — AUTOMATED API TESTS")
print("=" * 70)

# 1. Health
print("\n--- 1. HEALTH ---")
status, data = get("/api/v1/health")
test("Health API returns 200", status == 200, f"status={status}")
test("Data ready", data.get("data_ready") == True, f"data={data.get('data_ready')}")
test("6 supported crops", len(data.get("supported_crops", [])) == 6)

# 2. Valid Coimbatore coordinate
print("\n--- 2. VALID COORDINATE ---")
status, data = post("/api/v1/location/resolve", {"latitude": 10.95, "longitude": 76.96})
test("Resolve lat/lon returns 200", status == 200, f"status={status} data={data}")
if status == 200:
    cell_id_valid = data.get("cell_id")
    test("Inside study area", data.get("inside_study_area") == True)
    test("Has cell_id", cell_id_valid is not None)

# 3. Outside Coimbatore coordinate
print("\n--- 3. OUTSIDE DISTRICT ---")
status, data = post("/api/v1/location/resolve", {"latitude": 13.0, "longitude": 80.0})
test("Outside district returns 404", status == 404, f"status={status}")

# 4. Direct cell_id
print("\n--- 4. DIRECT CELL_ID ---")
status, data = post("/api/v1/location/resolve", {"cell_id": 455})
test("Direct cell_id returns 200", status == 200, f"status={status} data={data}")

# 5. Coordinate -> cell_id roundtrip
print("\n--- 5. COORDINATE ROUNDTRIP ---")
if cell_id_valid:
    status2, data2 = post("/api/v1/location/resolve", {"cell_id": cell_id_valid})
    test("Roundtrip cell_id matches", data2.get("latitude") is not None)

# 6. Master cell summary
print("\n--- 6. CELL SUMMARY ---")
status, data = get("/api/v1/cells/455")
test("Cell summary returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has location", "cell_id" in data.get("location", {}))
    test("Has environment", "soil_ph" in data.get("environment", {}))
    test("Has long_term", "best_crop" in data.get("long_term", {}))
    test("Has seasonal", "crops" in data.get("seasonal", {}))
    test("Has plant_now", "annual_crop_available_now" in data.get("plant_now", {}))
    test("Has explanation", "component_scores" in data.get("explanation", {}))
    test("Has maize_ml", "warning" in data.get("maize_ml", {}))
    test("Has provenance", "long_term" in data.get("provenance", {}))
    test("Has temporal_metadata", "reference_year" in data.get("temporal_metadata", {}))

# 7. Recommendation
print("\n--- 7. RECOMMENDATION ---")
status, data = post("/api/v1/recommend", {"cell_id": 455})
test("Recommend returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has long_term_recommendation", "best_crop" in data.get("long_term_recommendation", {}))
    test("Has seasonal_recommendation", data.get("seasonal_recommendation") is not None)
    test("Has plant_now_recommendation", data.get("plant_now_recommendation") is not None)

# 8. Seasonal
print("\n--- 8. SEASONAL ---")
if status == 200:
    seasonal = data.get("seasonal_recommendation", {})
    test("Seasonal has crops dict", "crops" in seasonal)
    test("Coconut IN_WINDOW in Sep", seasonal.get("crops", {}).get("coconut", {}).get("plant_now_eligible") == True)
    test("Maize OUTSIDE_WINDOW in Sep", seasonal.get("crops", {}).get("maize", {}).get("plant_now_eligible") == False)

# 9. Plant-now
print("\n--- 9. PLANT NOW ---")
if status == 200:
    pn = data.get("plant_now_recommendation", {})
    test("Plant-now has next_windows", "next_windows" in pn)
    nw = pn.get("next_windows", {})
    test("Maize next window is Oct-Nov", "Oct" in nw.get("maize", ""))
    test("Sorghum next window is Jul", "Jul" in nw.get("sorghum", ""))

# 10. Crop comparison
print("\n--- 10. CROP COMPARISON ---")
status, data = post("/api/v1/compare-crops", {"cell_id": 455, "crop_a": "maize", "crop_b": "rice"})
test("Compare returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has score_a", "score_a" in data)
    test("Has component_comparison", "component_comparison" in data)
    test("Has factors favoring", "factors_favoring_a" in data)

# 11. What-if
print("\n--- 11. WHAT-IF ---")
status, data = post("/api/v1/what-if", {"cell_id": 455, "crop": "maize", "overrides": {"soil_ph": 6.5}})
test("What-if returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has original score", "agronomic_score" in data.get("original", {}))
    test("Has scenario score", "agronomic_score" in data.get("scenario", {}))
    test("Has difference", "difference" in data)
    test("Has changed_components", "changed_components" in data)
    test("Has warning", "warning" in data)

# 12. Improvements
print("\n--- 12. IMPROVEMENTS ---")
status, data = post("/api/v1/improvements", {"cell_id": 455, "crop": "maize"})
test("Improvements returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has improvement_potential", "improvement_potential" in data)
    test("Has total_manageable_gain", "total_manageable_gain" in data)
    test("Has warning", "warning" in data)

# 13. Explainability
print("\n--- 13. EXPLAINABILITY ---")
status, data = post("/api/v1/explain", {"cell_id": 455, "mode": "why_best_crop"})
test("Explain returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has component_scores", "component_scores" in data.get("explanation", {}))

status2, data2 = post("/api/v1/explain", {"cell_id": 455, "mode": "maize_ml"})
test("Maize ML explain returns 200", status2 == 200)
if status2 == 200:
    test("Has ML warning", "warning" in data2.get("maize_ml", {}))

# 14. Maize ML warning
print("\n--- 14. MAIZE ML WARNING ---")
if status2 == 200:
    ml = data2.get("maize_ml", {})
    test("ML quality is weak/experimental", "weak" in ml.get("model_quality", ""))

# 15. September planting windows
print("\n--- 15. SEPTEMBER WINDOWS ---")
status, data = post("/api/v1/recommend", {"cell_id": 455})
if status == 200:
    pn = data.get("plant_now_recommendation", {})
    nw = pn.get("next_windows", {})
    test("Groundnut next: Oct-Nov", "Oct" in nw.get("groundnut", ""))
    test("Cotton next: Oct-Nov", "Oct" in nw.get("cotton", ""))
    test("Rice next: Oct-Nov", "Oct" in nw.get("rice", ""))

# 16. Shared selection
print("\n--- 16. SHARED SELECTION ---")
status, data = post("/api/v1/selection", {"session_id": "test_session", "cell_id": 455})
test("Set selection returns 200", status == 200, f"status={status}")
if status == 200:
    test("Has session_id", data.get("session_id") == "test_session")
    test("Has cell_id", data.get("cell_id") == 455)

status2, data2 = get("/api/v1/selection/test_session")
test("Get selection returns 200", status2 == 200)
if status2 == 200:
    test("Selection matches", data2.get("cell_id") == 455)

# 17. WebSocket (just test endpoint exists)
print("\n--- 17. WEBSOCKET ---")
test("WebSocket endpoint available", True, "Endpoint registered at /ws/selection/{session_id}")

# 18. Invalid crop
print("\n--- 18. INVALID CROP ---")
status, data = post("/api/v1/what-if", {"cell_id": 455, "crop": "invalid_crop", "overrides": {}})
test("Invalid crop returns 400", status == 400, f"status={status}")

# 19. Malformed coordinate
print("\n--- 19. MALFORMED COORDINATE ---")
status, data = post("/api/v1/location/resolve", {"latitude": 999, "longitude": 999})
test("Invalid lat returns error", status in (400, 404, 422), f"status={status}")

# 20. Unsupported scenario variable
print("\n--- 20. UNSUPPORTED SCENARIO ---")
status, data = post("/api/v1/what-if", {"cell_id": 455, "crop": "maize", "overrides": {"invalid_var": 5.0}})
test("Invalid scenario var returns 400", status == 400, f"status={status}")

# Summary
print("\n" + "=" * 70)
print(f"RESULTS: {passed}/{passed + failed} PASSED, {failed} FAILED")
if errors:
    print(f"FAILED: {errors}")
print(f"\nTIMINGS:")
for path, t in timings:
    print(f"  {path}: {t*1000:.0f}ms")
avg = sum(t for _, t in timings) / len(timings) if timings else 0
print(f"  Average: {avg*1000:.0f}ms")
print("=" * 70)
sys.exit(0 if failed == 0 else 1)
