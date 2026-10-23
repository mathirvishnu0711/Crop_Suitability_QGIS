"""Phase 9 — HTTP client for FastAPI backend communication."""
import json
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT = 5


def health_check(timeout=DEFAULT_TIMEOUT):
    """GET /api/v1/health. Returns dict or None."""
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/v1/health")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except Exception:
        return None


def resolve_location(latitude, longitude, timeout=DEFAULT_TIMEOUT):
    """POST /api/v1/location/resolve. Returns dict or None."""
    data = json.dumps({"latitude": latitude, "longitude": longitude}).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/api/v1/location/resolve", data=data,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"error": str(e)}
    except Exception:
        return None


def set_selection(session_id, latitude, longitude, timeout=DEFAULT_TIMEOUT):
    """POST /api/v1/selection. Returns dict or None."""
    data = json.dumps({
        "session_id": session_id, "latitude": latitude, "longitude": longitude,
    }).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/api/v1/selection", data=data,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"error": str(e)}
    except Exception:
        return None


def get_selection(session_id, timeout=DEFAULT_TIMEOUT):
    """GET /api/v1/selection/{session_id}. Returns dict or None."""
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/v1/selection/{session_id}")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"error": str(e)}
    except Exception:
        return None


def get_cell_summary(cell_id, timeout=DEFAULT_TIMEOUT):
    """GET /api/v1/cells/{cell_id}. Returns dict or None."""
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/v1/cells/{cell_id}")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"error": str(e)}
    except Exception:
        return None


def get_recommendation(cell_id, timeout=DEFAULT_TIMEOUT):
    """POST /api/v1/recommend. Returns dict or None."""
    data = json.dumps({"cell_id": cell_id}).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/api/v1/recommend", data=data,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except Exception:
        return None
