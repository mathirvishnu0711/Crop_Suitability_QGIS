r"""Phase 9/12A — QGIS Click-to-FastAPI Crop Suitability Selection Tool.

Recommended usage from the QGIS Python Console:

    import sys
    sys.path.insert(
        0,
        r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"
    )

    import importlib
    import qgis_integration.crop_location_click_tool as click_tool
    importlib.reload(click_tool)
    click_tool.activate()

The tool:
- captures a QGIS map click,
- converts the clicked point to EPSG:4326,
- sends it to the FastAPI shared-selection endpoint,
- retrieves the cell summary and crop recommendation,
- shows a temporary marker in QGIS,
- prints a compact summary in the QGIS Python Console,
- updates the persistent selected_cell.gpkg layer with exactly one feature.

FastAPI is expected at:
    http://127.0.0.1:8000
"""

import json
import math
import os
import traceback
import urllib.error
import urllib.request

from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsProject,
    QgsPointXY,
    QgsVectorLayer,
    QgsVectorFileWriter,
    QgsWkbTypes,
)
from qgis.gui import QgsMapToolEmitPoint, QgsVertexMarker
from qgis.utils import iface


BACKEND_URL = "http://127.0.0.1:8000"
TIMEOUT = 5
SESSION_ID = "demo"

_active_tool = None
_previous_tool = None

# Attribute names stored on the QGIS map canvas. Keeping the marker on the
# canvas object makes cleanup work even when this Python module is reloaded.
_CANVAS_MARKER_ATTR = "_crop_suitability_selection_marker"
_CANVAS_GPKG_LAYER_ATTR = "_crop_suitability_selected_cell_layer"

# Persistent GeoPackage path (relative to project root).
_GPKG_REL_PATH = os.path.join(
    "data", "processed", "visualization", "selected_cell.gpkg"
)


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def _api_request(method, path, body_dict=None, timeout=TIMEOUT):
    """Call the local FastAPI backend and return a decoded JSON dictionary."""
    url = f"{BACKEND_URL}{path}"
    data = None
    headers = {}

    if body_dict is not None:
        data = json.dumps(body_dict).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method.upper(),
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            if not raw:
                return {}
            return json.loads(raw)

    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read().decode("utf-8")
            payload = json.loads(raw) if raw else {}
            if isinstance(payload, dict):
                payload.setdefault("status", exc.code)
                return payload
        except Exception:
            pass

        return {
            "error": str(exc),
            "status": exc.code,
        }

    except urllib.error.URLError as exc:
        return {
            "error": f"Backend unavailable: {exc.reason}",
        }

    except Exception as exc:
        return {
            "error": str(exc),
        }


def _api_post(path, body_dict, timeout=TIMEOUT):
    return _api_request(
        "POST",
        path,
        body_dict=body_dict,
        timeout=timeout,
    )


def _api_get(path, timeout=TIMEOUT):
    return _api_request(
        "GET",
        path,
        body_dict=None,
        timeout=timeout,
    )


def _extract_error(payload):
    """Return an API error message, or None when the payload looks successful."""
    if not isinstance(payload, dict):
        return "Invalid response received from the backend."

    if "error" in payload:
        return str(payload.get("error"))

    if "detail" in payload:
        detail = payload.get("detail")
        if isinstance(detail, dict):
            for key in ("message", "detail", "error"):
                if key in detail:
                    return str(detail[key])
        return str(detail)

    return None


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _fmt_number(value, digits=6):
    """Safely format API numeric values that may arrive as strings."""
    if value is None or value == "":
        return "?"

    try:
        return f"{float(value):.{digits}f}"
    except (TypeError, ValueError):
        return str(value)


def _format_summary(cell_data, rec_data):
    """Build a compact console summary without assuming JSON numbers are floats."""
    parts = []

    cell_data = cell_data if isinstance(cell_data, dict) else {}
    rec_data = rec_data if isinstance(rec_data, dict) else {}

    loc = cell_data.get("location", {}) or {}

    parts.append("=== CELL SELECTION ===")
    parts.append(f"Cell ID:     {loc.get('cell_id', '?')}")
    parts.append(f"Latitude:    {_fmt_number(loc.get('latitude'), 6)}")
    parts.append(f"Longitude:   {_fmt_number(loc.get('longitude'), 6)}")

    lt = rec_data.get("long_term_recommendation", {}) or {}
    if isinstance(lt, dict) and lt:
        parts.append("")
        parts.append("--- Long-term Best Crop ---")
        parts.append(f"Best crop:   {lt.get('best_crop', '?')}")
        parts.append(f"Score:       {_fmt_number(lt.get('score'), 4)}")
        parts.append(f"Confidence:  {lt.get('confidence', '?')}")
        parts.append(f"Margin:      {_fmt_number(lt.get('margin'), 4)}")

        alternatives = lt.get("alternatives", []) or []
        if isinstance(alternatives, list):
            for alt in alternatives:
                if not isinstance(alt, dict):
                    continue
                parts.append(
                    "  Alt:       "
                    f"{alt.get('crop', '?')} "
                    f"({_fmt_number(alt.get('score'), 4)})"
                )

    seasonal = rec_data.get("seasonal_recommendation", {}) or {}
    if isinstance(seasonal, dict) and seasonal:
        parts.append("")
        parts.append("--- Seasonal Best ---")
        parts.append(
            "Best crop:   "
            f"{seasonal.get('best_seasonal_crop', '?')}"
        )

        best_seasonal_score = seasonal.get("best_seasonal_score")
        if best_seasonal_score is None:
            parts.append("Score:       N/A")
        else:
            parts.append(
                f"Score:       {_fmt_number(best_seasonal_score, 4)}"
            )

        crops = seasonal.get("crops", {}) or {}
        if isinstance(crops, dict):
            for crop_name, crop_data in crops.items():
                if not isinstance(crop_data, dict):
                    continue

                status = (
                    "YES"
                    if crop_data.get("plant_now_eligible")
                    else "no"
                )

                parts.append(
                    f"  {str(crop_name):12s} "
                    f"plant_now={status}  "
                    f"next={crop_data.get('next_window', '?')}"
                )

    plant_now = rec_data.get("plant_now_recommendation", {}) or {}
    if isinstance(plant_now, dict) and plant_now:
        parts.append("")
        parts.append("--- Plant Now ---")
        parts.append(
            "Available:   "
            f"{plant_now.get('annual_crop_available_now', 'None')}"
        )
        parts.append(
            "Perennial:   "
            f"{plant_now.get('perennial_option', 'None')}"
        )
        parts.append(
            "Advice:      "
            f"{plant_now.get('recommendation', '?')}"
        )

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# QGIS marker helpers
# ---------------------------------------------------------------------------

def _get_canvas_marker():
    canvas = iface.mapCanvas()
    return getattr(canvas, _CANVAS_MARKER_ATTR, None)


def _set_canvas_marker(marker):
    canvas = iface.mapCanvas()
    setattr(canvas, _CANVAS_MARKER_ATTR, marker)


def _clear_marker():
    """Remove the crop-selection marker, including markers from a prior reload."""
    canvas = iface.mapCanvas()
    marker = _get_canvas_marker()

    if marker is not None:
        try:
            canvas.scene().removeItem(marker)
        except Exception:
            pass

    _set_canvas_marker(None)


def _show_marker(map_point, color_r=0, color_g=180, color_b=0):
    """Show one temporary marker using coordinates in the current QGIS canvas CRS."""
    _clear_marker()

    canvas = iface.mapCanvas()
    marker = QgsVertexMarker(canvas)
    marker.setCenter(QgsPointXY(map_point))
    marker.setColor(QColor(color_r, color_g, color_b))
    marker.setIconSize(18)
    marker.setIconType(QgsVertexMarker.ICON_CROSS)
    marker.setPenWidth(3)

    _set_canvas_marker(marker)


# ---------------------------------------------------------------------------
# Persistent selected-cell GeoPackage helpers
# ---------------------------------------------------------------------------

def _resolve_gpkg_path():
    """Return the absolute path to the selected_cell GeoPackage."""
    project_root = QgsProject.instance().homePath()
    if not project_root:
        project_root = os.getcwd()
    return os.path.join(project_root, _GPKG_REL_PATH)


def _ensure_gpkg_layer():
    """Load (or create) the selected_cell GeoPackage layer in QGIS.

    Returns the QgsVectorLayer, or None on failure.
    """
    gpkg_path = _resolve_gpkg_path()
    layer_name = "selected_cell"

    # Check if already loaded
    existing = QgsProject.instance().mapLayersByName(layer_name)
    if existing:
        layer = existing[0]
        canvas = iface.mapCanvas()
        setattr(canvas, _CANVAS_GPKG_LAYER_ATTR, layer)
        return layer

    # If the GeoPackage file does not exist yet, create it with native QGIS.
    if not os.path.exists(gpkg_path):
        try:
            from qgis.core import QgsVectorFileWriter
            from qgis.PyQt.QtCore import QVariant

            os.makedirs(os.path.dirname(gpkg_path), exist_ok=True)

            fields = [
                QgsField("cell_id", QVariant.Int),
                QgsField("latitude", QVariant.Double),
                QgsField("longitude", QVariant.Double),
                QgsField("top_crop", QVariant.String),
                QgsField("top_score", QVariant.Double),
            ]

            writer = QgsVectorFileWriter(
                gpkg_path,
                "UTF-8",
                fields,
                QgsWkbTypes.Point,
                QgsCoordinateReferenceSystem("EPSG:32643"),
                "GPKG",
            )
            if writer.hasError() != QgsVectorFileWriter.NoError:
                print(f"GeoPackage creation error: {writer.errorMessage()}")
                return None
            del writer  # close the file
        except Exception:
            traceback.print_exc()
            iface.messageBar().pushMessage(
                "Crop Selection",
                f"Could not create GeoPackage at {gpkg_path}.",
                Qgis.Warning,
            )
            return None

    # Load the GeoPackage into QGIS as a vector layer.
    uri = f"{gpkg_path}|layername={layer_name}"
    layer = QgsVectorLayer(uri, layer_name, "ogr")

    if not layer.isValid():
        iface.messageBar().pushMessage(
            "Crop Selection",
            f"selected_cell GeoPackage layer is not valid: {gpkg_path}",
            Qgis.Warning,
        )
        return None

    # Apply red star styling (safe — never blocks layer loading).
    try:
        _apply_gpkg_style(layer)
    except Exception:
        traceback.print_exc()

    # Add to project if not already there.
    if not QgsProject.instance().mapLayersByName(layer_name):
        QgsProject.instance().addMapLayer(layer, False)
        root = QgsProject.instance().layerTreeRoot()
        root.addLayer(layer)

    canvas = iface.mapCanvas()
    setattr(canvas, _CANVAS_GPKG_LAYER_ATTR, layer)

    return layer


def _apply_gpkg_style(layer):
    """Apply a red marker with cell_id labels to the selected_cell layer."""
    from qgis.core import (
        QgsMarkerSymbol,
        QgsPalLayerSettings,
        QgsVectorLayerSimpleLabeling,
        QgsTextFormat,
        QgsTextBufferSettings,
    )

    # --- Red marker symbol ---
    # "star" via createSimple sets the shape directly; no setName needed.
    # Wrap in try/except so styling never prevents layer activation.
    try:
        symbol = QgsMarkerSymbol.createSimple({
            "name": "star",
            "color": "255,0,0,255",
            "size": "6",
            "outline_style": "solid",
            "outline_color": "255,255,255,255",
            "outline_width": "0.7",
        })
    except Exception:
        symbol = QgsMarkerSymbol.createSimple({
            "name": "circle",
            "color": "255,0,0,255",
            "size": "6",
            "outline_style": "solid",
            "outline_color": "255,255,255,255",
            "outline_width": "0.7",
        })

    layer.renderer().setSymbol(symbol)

    # --- Label with cell_id ---
    settings = QgsPalLayerSettings()
    settings.fieldName = "'Cell ' || cell_id || '\n' || top_crop"
    settings.isExpression = True

    text_format = QgsTextFormat()
    text_format.setSize(9)
    text_format.setColor(QColor(255, 255, 255))

    buffer_settings = QgsTextBufferSettings()
    buffer_settings.setEnabled(True)
    buffer_settings.setSize(1.5)
    buffer_settings.setColor(QColor(0, 0, 0, 200))
    text_format.setBuffer(buffer_settings)

    settings.setFormat(text_format)
    labeling = QgsVectorLayerSimpleLabeling(settings)
    layer.setLabeling(labeling)
    layer.setLabelsEnabled(True)

    layer.triggerRepaint()


def _update_gpkg_feature(cell_id, latitude, longitude, top_crop, top_score,
                         utm_x=None, utm_y=None):
    """Write exactly one feature to the selected_cell GeoPackage layer.

    Uses native PyQGIS APIs only (no fiona/shapely).
    Uses provider-based editing for reliability in QGIS 4.
    Verifies the write by opening a fresh QgsVectorLayer from disk.

    If utm_x/utm_y are provided they are used directly as the geometry.
    Otherwise the longitude/latitude pair is transformed from EPSG:4326
    to EPSG:32643.
    """
    gpkg_path = _resolve_gpkg_path()
    layer_name = "selected_cell"

    # Compute UTM coordinates if not supplied.
    if utm_x is None or utm_y is None:
        wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
        utm = QgsCoordinateReferenceSystem("EPSG:32643")
        transform = QgsCoordinateTransform(wgs84, utm, QgsProject.instance())
        pt_wgs84 = QgsPointXY(longitude, latitude)
        pt_utm = transform.transform(pt_wgs84)
        utm_x = pt_utm.x()
        utm_y = pt_utm.y()

    # --- Remove QGIS layer to release any file lock ---
    existing = QgsProject.instance().mapLayersByName(layer_name)
    if existing:
        QgsProject.instance().removeMapLayer(existing[0].id())

    # --- Open a fresh, temporary layer from disk for writing ---
    uri = f"{gpkg_path}|layername={layer_name}"
    layer = QgsVectorLayer(uri, layer_name, "ogr")

    if not layer.isValid():
        print(f"GPKG_WRITE_FAILED: layer not valid at {gpkg_path}")
        return

    provider = layer.dataProvider()

    # --- Diagnose: print layer info before writing ---
    print(f"LAYER VALID: True")
    print(f"LAYER EDITABLE: {layer.isEditable()}")
    print(f"PROVIDER: {provider.name()}")
    print(f"PROVIDER CAPABILITIES: delete={provider.capabilities() & provider.DeleteFeatures}, add={provider.capabilities() & provider.AddFeatures}")
    print(f"GEOMETRY TYPE: {QgsWkbTypes.displayString(layer.wkbType())}")
    print(f"FIELD NAMES: {[f.name() for f in layer.fields()]}")

    # --- Delete all existing features via provider ---
    fids = [f.id() for f in layer.getFeatures()]
    if fids:
        delete_result = provider.deleteFeatures(fids)
        if not delete_result:
            print(f"GPKG_WRITE_FAILED: provider.deleteFeatures returned False")
            return
        print(f"  deleted {len(fids)} existing features")

    # --- Build the new feature using field names ---
    feature = QgsFeature(layer.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(float(utm_x), float(utm_y))))
    feature.setAttribute("cell_id", int(cell_id))
    feature.setAttribute("latitude", float(latitude))
    feature.setAttribute("longitude", float(longitude))
    feature.setAttribute("top_crop", str(top_crop))
    feature.setAttribute("top_score", float(top_score))

    # --- Diagnose: print feature info before adding ---
    print(f"FEATURE GEOMETRY TYPE: {QgsWkbTypes.displayString(feature.geometry().wkbType())}")
    print(f"FEATURE ATTRIBUTES: {feature.attributes()}")

    # --- Add feature via provider ---
    add_result, new_fids = provider.addFeatures([feature])
    if not add_result:
        print(f"GPKG_WRITE_FAILED: provider.addFeatures returned False")
        print(f"  provider errors: {provider.lastError()}")
        return

    print(f"  added feature with fids={new_fids}")

    # --- Reload to flush to disk ---
    provider.reloadData()

    # --- Verify from a FRESH QgsVectorLayer opened from disk ---
    verify_layer = QgsVectorLayer(uri, layer_name + "_verify", "ogr")
    if not verify_layer.isValid():
        print(f"GPKG_VERIFY_FAILED: fresh layer not valid")
        return

    count = verify_layer.featureCount()
    if count != 1:
        print(f"GPKG_VERIFY_FAILED: featureCount={count}, expected 1")
        return

    features = list(verify_layer.getFeatures())
    if features:
        f = features[0]
        disk_cell_id = f.attribute("cell_id")
        disk_lat = f.attribute("latitude")
        disk_lon = f.attribute("longitude")
        disk_crop = f.attribute("top_crop")
        disk_score = f.attribute("top_score")

        ok = True
        if int(disk_cell_id) != int(cell_id):
            print(f"GPKG_VERIFY_FAILED: disk cell_id={disk_cell_id}, expected {cell_id}")
            ok = False
        if abs(float(disk_lat) - float(latitude)) > 0.001:
            print(f"GPKG_VERIFY_FAILED: disk latitude={disk_lat}, expected {latitude}")
            ok = False
        if abs(float(disk_lon) - float(longitude)) > 0.001:
            print(f"GPKG_VERIFY_FAILED: disk longitude={disk_lon}, expected {longitude}")
            ok = False
        if str(disk_crop) != str(top_crop):
            print(f"GPKG_VERIFY_FAILED: disk top_crop={disk_crop}, expected {top_crop}")
            ok = False
        if abs(float(disk_score) - float(top_score)) > 0.001:
            print(f"GPKG_VERIFY_FAILED: disk top_score={disk_score}, expected {top_score}")
            ok = False

        # Verify geometry back-transforms to stored lat/lon.
        geom = f.geometry()
        if geom and not geom.isNull():
            pt_utm = geom.asPoint()
            to_wgs = QgsCoordinateTransform(
                QgsCoordinateReferenceSystem("EPSG:32643"),
                QgsCoordinateReferenceSystem("EPSG:4326"),
                QgsProject.instance(),
            )
            pt_wgs = to_wgs.transform(pt_utm)
            if abs(pt_wgs.y() - float(latitude)) > 0.001:
                print(f"GPKG_VERIFY_FAILED: geom lat={pt_wgs.y()}, expected {latitude}")
                ok = False
            if abs(pt_wgs.x() - float(longitude)) > 0.001:
                print(f"GPKG_VERIFY_FAILED: geom lon={pt_wgs.x()}, expected {longitude}")
                ok = False

        if ok:
            print(f"GPKG_UPDATE_OK: cell_id={cell_id}")
            print(f"GPKG_FEATURE_COUNT: 1")
    else:
        print(f"GPKG_VERIFY_FAILED: no features readable from disk")

    del verify_layer

    # --- Re-add to the QGIS project ---
    _ensure_gpkg_layer()


# ---------------------------------------------------------------------------
# QGIS click tool
# ---------------------------------------------------------------------------

class CropLocationClickTool(QgsMapToolEmitPoint):
    """Click the QGIS canvas and send the selected location to FastAPI."""

    def __init__(self, canvas=None):
        super().__init__(canvas or iface.mapCanvas())
        self.canvas = canvas or iface.mapCanvas()

    def canvasReleaseEvent(self, event):
        try:
            self._handle_click(event)
        except Exception as exc:
            # Catch unexpected errors so QGIS does not display an unhandled
            # Python exception banner for a recoverable client-side issue.
            traceback.print_exc()
            iface.messageBar().pushMessage(
                "Crop Selection",
                f"Unexpected click-tool error: {exc}",
                Qgis.Critical,
                5,
            )

    def _handle_click(self, event):
        click_point = event.mapPoint()

        # Clear any previous Crop Selection messages so stale warnings
        # do not linger after a new click.
        try:
            iface.messageBar().clearWidgets()
        except Exception:
            pass

        # event.mapPoint() is expressed in the map canvas destination CRS.
        source_crs = self.canvas.mapSettings().destinationCrs()
        wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
        utm43n = QgsCoordinateReferenceSystem("EPSG:32643")

        if not source_crs.isValid():
            iface.messageBar().pushMessage(
                "Crop Selection",
                "The QGIS map canvas CRS is invalid.",
                Qgis.Critical,
                5,
            )
            return

        # Transform click point to WGS84 for the API.
        if source_crs.authid() != "EPSG:4326":
            to_wgs84 = QgsCoordinateTransform(
                source_crs,
                wgs84,
                QgsProject.instance(),
            )
            wgs84_point = to_wgs84.transform(click_point)
        else:
            wgs84_point = click_point

        lon = float(wgs84_point.x())
        lat = float(wgs84_point.y())

        if (
            math.isnan(lat)
            or math.isnan(lon)
            or math.isinf(lat)
            or math.isinf(lon)
            or lat < -90
            or lat > 90
            or lon < -180
            or lon > 180
        ):
            iface.messageBar().pushMessage(
                "Crop Selection",
                "Invalid coordinates obtained from the QGIS click.",
                Qgis.Critical,
                5,
            )
            return

        # --- Step 1: POST selection to FastAPI (unchanged) ---
        selection_result = _api_post(
            "/api/v1/selection",
            {
                "session_id": SESSION_ID,
                "latitude": lat,
                "longitude": lon,
            },
        )

        error_message = _extract_error(selection_result)
        if error_message:
            lowered = error_message.lower()

            if "outside" in lowered and "coimbatore" in lowered:
                print("OUTSIDE_BRANCH_A")
                print(f"  error_message: {error_message}")
                print(f"  selection_result keys: {list(selection_result.keys())}")
                iface.messageBar().pushMessage(
                    "Crop Selection",
                    "Selected point is outside the Coimbatore study area.",
                    Qgis.Warning,
                    5,
                )
            elif (
                "environment" in lowered
                or "coverage" in lowered
                or "feature" in lowered
            ):
                iface.messageBar().pushMessage(
                    "Crop Selection",
                    "Location is inside Coimbatore District, but complete "
                    "environmental data is unavailable for this cell.",
                    Qgis.Warning,
                    5,
                )
            else:
                iface.messageBar().pushMessage(
                    "Crop Selection",
                    error_message,
                    Qgis.Critical,
                    5,
                )
            return

        if selection_result.get("inside_study_area") is False:
            print("OUTSIDE_BRANCH_B")
            print(f"  inside_study_area: {selection_result.get('inside_study_area')}")
            print(f"  selection_result keys: {list(selection_result.keys())}")
            iface.messageBar().pushMessage(
                "Crop Selection",
                "Selected point is outside the Coimbatore study area.",
                Qgis.Warning,
                5,
            )
            return

        if selection_result.get("valid_environmental_cell") is False:
            iface.messageBar().pushMessage(
                "Crop Selection",
                "Location is inside Coimbatore District, but complete "
                "environmental data is unavailable for this cell.",
                Qgis.Warning,
                5,
            )
            return

        cell_id = selection_result.get("cell_id")

        if cell_id is None:
            print("BACKEND_RETURNED_NO_CELL_ID")
            print(f"  selection_result: {selection_result}")
            iface.messageBar().pushMessage(
                "Crop Selection",
                "The backend did not return a cell_id for this location.",
                Qgis.Critical,
                5,
            )
            return

        print(f"BACKEND_OK: cell_id={cell_id}")

        # --- Step 2: Show temporary marker (unchanged) ---
        _show_marker(click_point)

        # --- Step 3: Fetch cell summary and recommendation (unchanged) ---
        cell_summary = _api_get(f"/api/v1/cells/{cell_id}")
        cell_error = _extract_error(cell_summary)

        if cell_error:
            iface.messageBar().pushMessage(
                "Crop Selection",
                f"Cell {cell_id} selected, but the cell summary could not "
                f"be loaded: {cell_error}",
                Qgis.Warning,
                5,
            )
            cell_summary = {}

        rec_data = _api_post(
            "/api/v1/recommend",
            {"cell_id": cell_id},
        )
        rec_error = _extract_error(rec_data)

        if rec_error:
            iface.messageBar().pushMessage(
                "Crop Selection",
                f"Cell {cell_id} selected, but recommendation retrieval "
                f"failed: {rec_error}",
                Qgis.Warning,
                5,
            )
            rec_data = {}

        # --- Step 4: Print summary (unchanged) ---
        summary = _format_summary(cell_summary, rec_data)

        iface.messageBar().pushMessage(
            "Crop Selection",
            f"Cell {cell_id} selected — see the QGIS Python Console.",
            Qgis.Info,
            5,
        )

        print("")
        print(summary)
        print("")

        # --- Step 5: Update persistent GeoPackage (NEW — Phase 12A) ---
        top_crop = ""
        top_score = 0.0

        lt = rec_data.get("long_term_recommendation", {}) or {}
        if isinstance(lt, dict):
            top_crop = lt.get("best_crop", "")
            try:
                top_score = float(lt.get("score", 0) or 0)
            except (TypeError, ValueError):
                top_score = 0.0

        # Use AUTHORITATIVE backend coordinates, not the raw click point.
        selected_lat = float(selection_result.get("latitude", lat))
        selected_lon = float(selection_result.get("longitude", lon))

        print(f"WRITE_CELL_ID: {cell_id}")
        print(f"WRITE_LAT: {selected_lat}")
        print(f"WRITE_LON: {selected_lon}")
        print(f"WRITE_TOP_CROP: {top_crop}")
        print(f"WRITE_TOP_SCORE: {top_score}")

        # Transform authoritative WGS84 coords to UTM for the geometry.
        to_utm_auth = QgsCoordinateTransform(
            wgs84,
            utm43n,
            QgsProject.instance(),
        )
        utm_point_auth = to_utm_auth.transform(QgsPointXY(selected_lon, selected_lat))

        try:
            _update_gpkg_feature(
                cell_id=cell_id,
                latitude=selected_lat,
                longitude=selected_lon,
                top_crop=top_crop,
                top_score=top_score,
                utm_x=float(utm_point_auth.x()),
                utm_y=float(utm_point_auth.y()),
            )
        except Exception:
            traceback.print_exc()
            iface.messageBar().pushMessage(
                "Crop Selection",
                f"Cell {cell_id} selected, but the GeoPackage "
                f"update failed. See Python Console for details.",
                Qgis.Warning,
                5,
            )


# ---------------------------------------------------------------------------
# Activation helpers
# ---------------------------------------------------------------------------

def backend_is_available():
    """Return True when the FastAPI health endpoint responds successfully."""
    health = _api_get("/api/v1/health", timeout=2)
    return _extract_error(health) is None


def activate():
    """Activate the crop-location click tool."""
    global _active_tool, _previous_tool

    canvas = iface.mapCanvas()

    health = _api_get("/api/v1/health", timeout=2)
    health_error = _extract_error(health)

    if health_error:
        iface.messageBar().pushMessage(
            "Crop Selection",
            "Crop suitability backend is unavailable at "
            f"{BACKEND_URL}. Start FastAPI before activating the tool.",
            Qgis.Critical,
        )
        print(f"[Crop Selection] Backend check failed: {health_error}")
        return None

    # Ensure the persistent GeoPackage layer is loaded.
    gpkg_layer = _ensure_gpkg_layer()
    if gpkg_layer is not None:
        print(
            "[Crop Selection] Persistent selected_cell layer loaded: "
            f"{_resolve_gpkg_path()}"
        )
    else:
        print(
            "[Crop Selection] WARNING: selected_cell GeoPackage could not "
            "be loaded. Click tool will still work but GeoPackage will not "
            "be updated."
        )

    # Preserve the user's current QGIS map tool so deactivate() can restore it.
    current_tool = canvas.mapTool()
    if current_tool is not _active_tool:
        _previous_tool = current_tool

    # Replace any previously active instance from this module.
    if _active_tool is not None:
        try:
            canvas.unsetMapTool(_active_tool)
        except Exception:
            pass

    _active_tool = CropLocationClickTool(canvas)
    canvas.setMapTool(_active_tool)

    iface.messageBar().pushMessage(
        "Crop Selection",
        "Click anywhere inside Coimbatore to select a 250 m crop cell.",
        Qgis.Info,
    )

    print(
        "[Crop Selection] Tool activated. "
        "Click a valid point inside Coimbatore District."
    )

    return _active_tool


def deactivate(clear_marker=True):
    """Deactivate the crop-location click tool and restore the previous map tool."""
    global _active_tool, _previous_tool

    canvas = iface.mapCanvas()

    if _active_tool is not None:
        try:
            if canvas.mapTool() is _active_tool:
                canvas.unsetMapTool(_active_tool)
        except Exception:
            pass

    if _previous_tool is not None:
        try:
            canvas.setMapTool(_previous_tool)
        except Exception:
            pass

    _active_tool = None
    _previous_tool = None

    if clear_marker:
        _clear_marker()

    iface.messageBar().pushMessage(
        "Crop Selection",
        "Crop selection tool deactivated.",
        Qgis.Info,
    )

    print("[Crop Selection] Tool deactivated.")
