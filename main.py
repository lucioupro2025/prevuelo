"""
Reporte Predictivo de Rentabilidad Agricola
===========================================

Servidor Flask que analiza un lote real en formato KML y calcula un informe
de rentabilidad pre-aplicacion: superficie, caldo necesario, tiempo de labor,
costo operativo, ahorro estimado, ROI y riesgo de deriva.

No incluye simulacion de vuelo ni control de aeronave.
"""

import copy
import io
import json
import math
import os
import re
import secrets
import time
from datetime import datetime
from xml.sax.saxutils import escape

from flask import Flask, jsonify, redirect, render_template, request, send_file, session, url_for
from flask_cors import CORS
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, Image

import database
import observability
from core.kml_parser import parse_kml

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Cargar configuración de entorno (antes de inicializar BD)
def _load_env():
    """Lee .env y establece variables globales usadas por database.py."""
    env_path = os.path.join(BASE_DIR, ".env")
    if os.path.isfile(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    os.environ.setdefault(key, val)
        print("Configuración .env cargada.")

_load_env()
# Inicializar base de datos (usará MySQL si viene configurado, SQLite en otro caso)
database.init_db()
_admin_email = os.environ.get("ADMIN_EMAIL", "").strip()
_admin_password = os.environ.get("ADMIN_PASSWORD", "").strip()
if _admin_email and _admin_password:
    database.ensure_admin_user(
        _admin_email,
        _admin_password,
        os.environ.get("ADMIN_NAME", "Administrador"),
        os.environ.get("ADMIN_PHONE", ""),
    )

# Fuentes del tema "Plano de campo" para ReportLab (los TTF se generan desde
# los woff2 auto-hospedados; si falta alguno se cae a Helvetica/Courier).
PDF_UI_FONT = "Helvetica"
PDF_UI_BOLD = "Helvetica-Bold"
PDF_MONO_FONT = "Courier"
PDF_MONO_BOLD = "Courier-Bold"
_FONT_DIR = os.path.join(BASE_DIR, "static", "fonts")
for _font_name, _font_file in (
    ("Archivo", "archivo-400.ttf"),
    ("Archivo-Bold", "archivo-600.ttf"),
    ("PVMono", "ibm-plex-mono-400.ttf"),
    ("PVMono-Bold", "ibm-plex-mono-600.ttf"),
):
    _font_path = os.path.join(_FONT_DIR, _font_file)
    if os.path.isfile(_font_path):
        try:
            pdfmetrics.registerFont(TTFont(_font_name, _font_path))
        except Exception as _font_exc:
            print(f"Aviso: no se pudo registrar {_font_file}: {_font_exc}")
if "Archivo" in pdfmetrics.getRegisteredFontNames():
    PDF_UI_FONT = "Archivo"
if "Archivo-Bold" in pdfmetrics.getRegisteredFontNames():
    PDF_UI_BOLD = "Archivo-Bold"
if "PVMono" in pdfmetrics.getRegisteredFontNames():
    PDF_MONO_FONT = "PVMono"
if "PVMono-Bold" in pdfmetrics.getRegisteredFontNames():
    PDF_MONO_BOLD = "PVMono-Bold"
pdfmetrics.registerFontFamily(
    "Archivo", normal=PDF_UI_FONT, bold=PDF_UI_BOLD,
    italic=PDF_UI_FONT, boldItalic=PDF_UI_BOLD,
)

PDF_PAPER = colors.HexColor("#F4F1E8")
PDF_PAPER_RAISED = colors.HexColor("#FBF9F3")
PDF_INK = colors.HexColor("#161A12")
PDF_INK_3 = colors.HexColor("#5F5B4F")
PDF_GREEN = colors.HexColor("#1F5C3A")
PDF_OCHRE = colors.HexColor("#8A5A12")
PDF_RED = colors.HexColor("#A3331F")
PDF_RULE = colors.HexColor("#877F6C")
PDF_GRID = colors.HexColor("#C9C2B0")

app = Flask(__name__)
CORS(app)

# Puerto dinámico (Render inyecta PORT); 8080 para desarrollo local
PORT = int(os.environ.get("PORT", 8080))
DEBUG = False

DEFAULT_PARAMETERS = {
    "price_per_hectare": 200.0,   # USD por hectarea
    "savings_percent": 15.0,      # % de ahorro de caldo
    "application_speed": 6.5,     # m/s
    "swath_width": 8.0,           # m entre lineas de pasada
    "wind_speed": 4.0,            # m/s
    "droplet_diameter": 300.0,    # micrones (Diámetro estándar de gota)
}

DEFAULT_DOSE = 15.0               # L/ha si el KML no declara dosis
DEFAULT_SWATH = 8.0               # m si el KML no declara ancho de faja
DEFAULT_DROPLET = 300.0           # micrones si el KML no declara diámetro

# ----------------------------------------------------------------------
# Estado por visitante (sesiones aisladas)
# ----------------------------------------------------------------------
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

_SESSIONS = {}
SESSION_TTL = 3600  # 1 hora de inactividad
_last_cleanup = 0.0

# Plantilla con el lote de ejemplo, calculada una sola vez al arrancar.
_DEFAULT_STATE = None


def _new_state():
    """Estado inicial de un visitante: intenta cargar el último lote de la BD si hay usuario logueado, sino usa test_mapa.kml."""
    user_id = session.get("user_id")
    if user_id:
        try:
            parcel = database.get_latest_parcel_by_user(user_id)
            if parcel and parcel.get("kml_content"):
                parsed = parse_kml(parcel["kml_content"], default_name=parcel["name"])
                field = {
                    "doc_name": parsed["doc_name"],
                    "description": parsed["description"],
                    "hectares": parsed["hectares"],
                    "width": parsed["width"],
                    "height": parsed["height"],
                    "size": parsed["size"],
                    "total_area_m2": parsed["total_area_m2"],
                    "zones": parsed["zones"],
                    "obstacles": parsed["obstacles"],
                    "home_point": parsed["home_point"],
                    "gps_bounds": parsed["gps_bounds"],
                    "overlays": parsed.get("overlays", []),
                    "droplet_diameter": parsed.get("droplet_diameter", DEFAULT_DROPLET),
                }
                report = calcular_informe_predictivo(
                    parsed, DEFAULT_PARAMETERS, DEFAULT_PARAMETERS["wind_speed"]
                )
                return {
                    "field": field,
                    "parameters": dict(DEFAULT_PARAMETERS),
                    "predictive_report": report,
                    "source_file": parcel["name"],
                    "kml_raw": parcel["kml_content"],
                    "parcel_id": parcel["id"],
                    "updated_at": time.time(),
                }
        except Exception as exc:
            print(f"Aviso: no se pudo cargar lote de BD para usuario {user_id}: {exc}")

    global _DEFAULT_STATE
    if _DEFAULT_STATE is None:
        _init_default_state()
    state = copy.deepcopy(_DEFAULT_STATE)
    state["updated_at"] = time.time()
    return state


def _init_default_state():
    """Parsea test_mapa.kml una vez y prepara la plantilla base."""
    global _DEFAULT_STATE
    path = os.path.join(BASE_DIR, "test_mapa.kml")
    field = {}
    report = None
    if os.path.isfile(path):
        try:
            parsed = parse_kml(path, default_name="test_mapa.kml")
            field = {
                "doc_name": parsed["doc_name"],
                "description": parsed["description"],
                "hectares": parsed["hectares"],
                "width": parsed["width"],
                "height": parsed["height"],
                "size": parsed["size"],
                "total_area_m2": parsed["total_area_m2"],
                "zones": parsed["zones"],
                "obstacles": parsed["obstacles"],
                "home_point": parsed["home_point"],
                "gps_bounds": parsed["gps_bounds"],
                "overlays": parsed.get("overlays", []),
                "droplet_diameter": parsed.get("droplet_diameter", DEFAULT_DROPLET),
            }
            report = calcular_informe_predictivo(
                parsed, DEFAULT_PARAMETERS, DEFAULT_PARAMETERS["wind_speed"]
            )
            print(
                f"Lote inicial cargado: {report['hectares']} ha, "
                f"{report['total_liters']} L, ROI {report['roi_percent']}%."
            )
        except Exception as exc:
            print(f"Aviso: no se pudo cargar test_mapa.kml: {exc}")
    _DEFAULT_STATE = {
        "field": field,
        "parameters": dict(DEFAULT_PARAMETERS),
        "predictive_report": report,
        "source_file": "test_mapa.kml",
        "kml_raw": "",
        "parcel_id": None,
        "updated_at": time.time(),
    }


def _cleanup_sessions():
    """Descarta sesiones inactivas para no acumular memoria."""
    global _last_cleanup
    now = time.time()
    if now - _last_cleanup < 300:
        return
    _last_cleanup = now
    for sid in list(_SESSIONS):
        if now - _SESSIONS[sid]["updated_at"] > SESSION_TTL:
            _SESSIONS.pop(sid, None)


def get_state():
    """Devuelve el estado privado del visitante actual."""
    _cleanup_sessions()
    sid = session.get("sid")
    if not sid:
        sid = secrets.token_hex(16)
        session["sid"] = sid
    state = _SESSIONS.get(sid)
    if state is None or time.time() - state["updated_at"] > SESSION_TTL:
        state = _new_state()
        _SESSIONS[sid] = state
    state["updated_at"] = time.time()
    return state


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def _as_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _clamp(value, low, high):
    return max(low, min(high, value))


def _slug(text):
    clean = re.sub(r"[^A-Za-z0-9_-]+", "_", (text or "lote")).strip("_")
    return clean or "lote"


# ----------------------------------------------------------------------
# Motor de calculo
# ----------------------------------------------------------------------
def calcular_informe_predictivo(parsed_kml, parameters, wind_speed):
    """
    Calcula el informe de rentabilidad y la configuracion ideal de aplicacion.

    - El caldo total se obtiene sumando hectarea por dosis de cada ambiente.
    - El costo operativo usa el precio por hectarea configurado.
    - El ahorro aplica el porcentaje de ahorro sobre el caldo total.
    - El ROI relaciona el ahorro economico con el costo operativo.
    - El diametro de gota afecta la deriva y la cobertura según condiciones de viento.
    """
    hectares = max(0.0, _as_float(parsed_kml.get("hectares"), 0.0))
    zones = parsed_kml.get("zones") or []
    obstacles = parsed_kml.get("obstacles") or []

    price = max(0.01, _as_float(parameters.get("price_per_hectare"), 200.0))
    savings_pct = _clamp(_as_float(parameters.get("savings_percent"), 15.0), 0.0, 100.0)
    speed = max(0.5, _as_float(parameters.get("application_speed"), 6.5))
    swath = _clamp(_as_float(parameters.get("swath_width"), DEFAULT_SWATH), 4.0, 14.0)
    wind = max(0.0, _as_float(wind_speed, 4.0))
    droplet = max(50.0, min(800.0, _as_float(parameters.get("droplet_diameter"), DEFAULT_DROPLET)))

    total_liters = 0.0
    total_area_m2 = 0.0
    zone_breakdown = []

    for zone in zones:
        zone_ha = max(0.0, _as_float(zone.get("hectares"), 0.0))
        zone_dose = max(0.0, _as_float(zone.get("target_dose_l_ha"), DEFAULT_DOSE))
        zone_liters = zone_ha * zone_dose

        total_liters += zone_liters
        total_area_m2 += zone_ha * 10000.0
        zone_breakdown.append({
            "name": zone.get("name") or "Ambiente",
            "hectares": round(zone_ha, 2),
            "target_dose": round(zone_dose, 2),
            "liters": round(zone_liters, 1),
            "cost_usd": round(zone_ha * price, 2),
            "color": zone.get("color") or "#4cc38a",
        })

    if not zone_breakdown:
        total_liters = hectares * DEFAULT_DOSE
        total_area_m2 = hectares * 10000.0
        zone_breakdown.append({
            "name": "Lote completo",
            "hectares": round(hectares, 2),
            "target_dose": DEFAULT_DOSE,
            "liters": round(total_liters, 1),
            "cost_usd": round(hectares * price, 2),
            "color": "#4cc38a",
        })

    average_dose = (total_liters / hectares) if hectares > 0 else 0.0
    cost_total = hectares * price
    savings_liters = total_liters * (savings_pct / 100.0)
    price_per_liter = (price / average_dose) if average_dose > 0 else 0.0
    cost_savings = savings_liters * price_per_liter
    roi_percent = (cost_savings / cost_total * 100.0) if cost_total > 0 else 0.0
    drift_estimate = _clamp(wind * 5.0, 5.0, 30.0)
    
    # Ajuste de deriva según diámetro de gota (gotas más pequeñas = más deriva)
    droplet_factor = _clamp((400.0 - droplet) / 400.0, 0.5, 1.5)
    drift_estimate = _clamp(drift_estimate * droplet_factor, 5.0, 35.0)

    # Dimensiones reales del lote (el parser agrega 25 m de margen por lado).
    field_width = max(0.0, _as_float(parsed_kml.get("width"), 0.0) - 50.0)
    field_height = max(0.0, _as_float(parsed_kml.get("height"), 0.0) - 50.0)

    passes = 0
    distance_km = 0.0
    if field_width > 0 and field_height > 0:
        short_side = min(field_width, field_height)
        long_side = max(field_width, field_height)
        passes = int(math.ceil(short_side / swath))
        distance_km = passes * long_side / 1000.0
        application_time_hours = distance_km * 1000.0 / (speed * 3600.0)
    else:
        application_time_hours = total_area_m2 / max(0.1, swath * speed) / 3600.0

    # Configuracion ideal de aplicacion segun viento y dosis.
    if wind <= 4:
        wind_status, wind_label = "optimo", "Optimo para aplicar"
    elif wind <= 6:
        wind_status, wind_label = "aceptable", "Aceptable con control de deriva"
    elif wind <= 8:
        wind_status, wind_label = "precaucion", "Precaucion: viento alto"
    else:
        wind_status, wind_label = "no_aplicar", "No aplicar con este viento"

    if wind <= 3:
        recommended_speed = 7.0
    elif wind <= 5:
        recommended_speed = 6.5
    elif wind <= 7:
        recommended_speed = 6.0
    elif wind <= 8:
        recommended_speed = 5.5
    else:
        recommended_speed = 0.0

    if average_dose >= 22:
        recommended_swath = 7.0
    elif average_dose >= 18:
        recommended_swath = 8.0
    elif average_dose >= 14:
        recommended_swath = 9.0
    else:
        recommended_swath = 10.0

    altitude = 3.0
    if recommended_swath <= 7:
        altitude = 2.5
    elif recommended_swath >= 10:
        altitude = 3.5
    if wind > 6:
        altitude = max(2.0, altitude - 0.5)

    # Ajustar flujo según diámetro de gota (gotas más pequeñas = mayor superficie)
    droplet_surface_factor = _clamp(droplet / 200.0, 0.7, 1.4)
    flow_rate = average_dose * swath * speed * 0.006 * droplet_surface_factor
    tank_refills = int(math.ceil(total_liters / 40.0)) if total_liters > 0 else 0
    battery_cycles = int(math.ceil(application_time_hours * 60.0 / 12.0)) if application_time_hours > 0 else 0

    notes = []
    if wind > 8:
        notes.append("Viento por encima del limite operativo de 8 m/s: suspender la aplicacion.")
    elif wind > 5:
        notes.append("Reducir la altura de aplicacion y priorizar horarios de bajo viento.")
    if drift_estimate > 25:
        notes.append("Deriva estimada alta: usar boquillas antideriva, aumentar diámetro de gota y verificar la direccion del viento.")
    elif drift_estimate > 20:
        notes.append("Deriva moderada: considerar aumentar diámetro de gota si es posible.")
    if droplet < 200:
        notes.append("Diámetro de gota pequeño: aumentar riesgo de deriva. Considerar viento más calmado o gotas más grandes.")
    elif droplet > 500:
        notes.append("Diámetro de gota grande: mejor control de deriva pero menor cobertura. Asegurar suficiente superposición de pasadas.")
    if tank_refills > 0:
        notes.append(f"Prever {tank_refills} recargas de tanque de 40 L.")
    if len(zone_breakdown) > 1:
        notes.append("El lote tiene dosis variables por ambiente: respetar la prescripcion de cada zona.")
    if flow_rate > 24:
        notes.append("El caudal requerido supera el maximo de la maquina: reducir velocidad, dosis o aumentar diámetro de gota.")

    return {
        "hectares": round(hectares, 2),
        "target_dose": round(average_dose, 2),
        "total_liters": round(total_liters, 1),
        "application_time_hours": round(application_time_hours, 2),
        "swath_width": round(swath, 2),
        "cost_total_usd": round(cost_total, 2),
        "savings_liters": round(savings_liters, 1),
        "cost_savings_usd": round(cost_savings, 2),
        "roi_percent": round(roi_percent, 1),
        "drift_estimate_percent": round(drift_estimate, 1),
        "zone_count": len(zones),
        "obstacle_count": len(obstacles),
        "zones": zone_breakdown,
        "price_per_hectare": round(price, 2),
        "savings_percent": round(savings_pct, 1),
        "wind_speed": round(wind, 1),
        "application_speed": round(speed, 2),
        "field_width_m": round(field_width, 1),
        "field_height_m": round(field_height, 1),
        "droplet_diameter": round(droplet, 1),
        "recommended": {
            "altitude_m": round(altitude, 1),
            "speed_m_s": round(recommended_speed, 1),
            "swath_width_m": round(recommended_swath, 1),
            "flow_rate_l_min": round(flow_rate, 1),
            "passes": passes,
            "distance_km": round(distance_km, 2),
            "tank_refills": tank_refills,
            "battery_cycles": battery_cycles,
            "wind_status": wind_status,
            "wind_label": wind_label,
            "droplet_diameter_microns": round(droplet, 1),
            "drift_adjustment_factor": round(droplet_factor, 2),
            "notes": notes,
        },
    }


def build_payload(state, message=None):
    field = state["field"]
    user_info = None
    if session.get("user_id"):
        user = database.get_user_by_id(session["user_id"])
        if user:
            _, days_left, _ = database.check_user_access(user)
            user_info = {
                "id": user["id"],
                "name": user["full_name"],
                "email": user["email"],
                "role": user["role"],
                "subscription_status": user["subscription_status"],
                "days_left": days_left,
            }
    return {
        "status": "success",
        "message": message,
        "doc_name": field.get("doc_name", ""),
        "description": field.get("description", ""),
        "field": field,
        "parameters": state["parameters"],
        "predictive_report": state["predictive_report"],
        "report": state["predictive_report"],
        "source_file": state["source_file"],
        "parcel_id": state.get("parcel_id"),
        "user": user_info,
    }


def _record_report_history(state):
    """Guarda parámetros y métricas del informe activo si hay lote persistido."""
    user_id = session.get("user_id")
    parcel_id = state.get("parcel_id")
    if not user_id or not parcel_id:
        return
    try:
        database.save_report_history(
            parcel_id,
            user_id,
            json.dumps(state["parameters"], ensure_ascii=False, sort_keys=True, default=str),
            json.dumps(state["predictive_report"], ensure_ascii=False, sort_keys=True, default=str),
            hectares=float(state["predictive_report"].get("hectares", 0.0)),
            total_liters=float(state["predictive_report"].get("total_liters", 0.0)),
            cost_savings_usd=float(state["predictive_report"].get("cost_savings_usd", 0.0)),
            application_time_hours=float(state["predictive_report"].get("application_time_hours", 0.0)),
        )
    except Exception as exc:
        print(f"Aviso: no se pudo guardar el historial del reporte: {exc}")


def _safe_download_name(name):
    """Nombre de archivo seguro para el KML exportado."""
    cleaned = re.sub(r"[^A-Za-z0-9ÁÉÍÓÚáéíóúÑñ._-]+", "_", str(name or "lote")).strip("._")
    return cleaned[:120] or "lote"


def _parsed_to_geojson(parsed, parcel):
    """Convierte zonas, obstáculos y home point a GeoJSON para visores 2D/3D."""
    features = []

    for zone in parsed.get("zones", []):
        ring = [[float(lon), float(lat)] for lon, lat in zone.get("gps_coordinates", [])]
        if len(ring) >= 3:
            if ring[0] != ring[-1]:
                ring.append(ring[0])
            features.append({
                "type": "Feature",
                "id": f"zone-{len(features) + 1}",
                "geometry": {"type": "Polygon", "coordinates": [ring]},
                "properties": {
                    "kind": "zone",
                    "name": zone.get("name"),
                    "description": zone.get("description", ""),
                    "hectares": zone.get("hectares"),
                    "target_dose_l_ha": zone.get("target_dose_l_ha"),
                    "color": zone.get("color"),
                    "fill_opacity": zone.get("fill_opacity"),
                },
            })

    obstacles = list(parsed.get("obstacles", []))
    home_point = parsed.get("home_point")
    if home_point:
        obstacles = [{"label": home_point.get("label", "Home Base"), "description": home_point.get("description", ""), "type": "home", "gps": home_point.get("gps")}] + obstacles

    for obstacle in obstacles:
        gps = obstacle.get("gps")
        if not gps or len(gps) < 2:
            continue
        features.append({
            "type": "Feature",
            "id": obstacle.get("id") or f"point-{len(features) + 1}",
            "geometry": {"type": "Point", "coordinates": [float(gps[0]), float(gps[1])]},
            "properties": {
                "kind": obstacle.get("type", "point"),
                "name": obstacle.get("label") or obstacle.get("name"),
                "description": obstacle.get("description", ""),
                "radius_m": obstacle.get("radius"),
                "height_m": obstacle.get("height"),
            },
        })

    bbox = parsed.get("gps_bounds", {})
    bounds = [
        bbox.get("min_lon"), bbox.get("min_lat"),
        bbox.get("max_lon"), bbox.get("max_lat"),
    ]
    return {
        "type": "FeatureCollection",
        "name": parcel["name"],
        "bbox": bounds if None not in bounds else None,
        "metadata": {
            "parcel_id": parcel["id"],
            "doc_name": parsed.get("doc_name"),
            "description": parsed.get("description", ""),
            "hectares": parsed.get("hectares"),
            "source": "PreVuelo / parse_kml",
        },
        "features": features,
    }


def load_kml(state, kml_source, filename):
    """Parsea el KML, actualiza el estado del visitante y recalcula el informe."""
    parsed = parse_kml(kml_source, default_name=filename)
    state["field"] = {
        "doc_name": parsed["doc_name"],
        "description": parsed["description"],
        "hectares": parsed["hectares"],
        "width": parsed["width"],
        "height": parsed["height"],
        "size": parsed["size"],
        "total_area_m2": parsed["total_area_m2"],
        "zones": parsed["zones"],
        "obstacles": parsed["obstacles"],
        "home_point": parsed["home_point"],
        "gps_bounds": parsed["gps_bounds"],
        "overlays": parsed.get("overlays", []),
    }
    state["source_file"] = filename
    state["predictive_report"] = calcular_informe_predictivo(
        parsed,
        state["parameters"],
        state["parameters"]["wind_speed"],
    )
    return build_payload(state)


def recompute_report(state):
    state["predictive_report"] = calcular_informe_predictivo(
        state["field"],
        state["parameters"],
        state["parameters"]["wind_speed"],
    )
    return build_payload(state)


# ----------------------------------------------------------------------
# Rutas de Autenticación
# ----------------------------------------------------------------------
def _home_for(user_id):
    """Devuelve la ruta inicial según el perfil: /admin para el dueño, / para pilotos."""
    if user_id and database.is_admin(user_id):
        return "/admin"
    return "/"


@app.route("/login", methods=["GET", "POST"])
def login():
    """Pantalla y lógica de inicio de sesión con control de prueba/suscripción."""
    if session.get("user_id"):
        return redirect(_home_for(session.get("user_id")))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user, err = database.verify_user_credentials(email, password)
        if user:
            session.pop("sid", None)  # fuerza un estado fresco con el lote persistido
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]
            session["user_role"] = user["role"]
            session["subscription_status"] = user.get("subscription_status")
            session["days_left"] = user.get("days_left")
            return redirect(_home_for(user["id"]))
        else:
            return render_template(
                "login.html",
                error=err or "Credenciales incorrectas. Verifique su email y contraseña.",
                email=email,
            )

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Pantalla y lógica de registro de nuevos usuarios con 15 días de prueba."""
    if session.get("user_id"):
        return redirect(_home_for(session.get("user_id")))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip()

        user_id, error = database.create_user(email, password, full_name, phone, role)
        if error:
            return render_template(
                "login.html",
                register_mode=True,
                error=error,
                full_name=full_name,
                email=email,
                phone=phone,
                role=role,
            )

        # Iniciar sesión automáticamente tras el registro
        user = database.get_user_by_id(user_id)
        _, days_left, _ = database.check_user_access(user)

        session.pop("sid", None)  # fuerza un estado fresco con el lote persistido
        session["user_id"] = user_id
        session["user_name"] = full_name
        session["user_email"] = email
        session["user_role"] = role
        session["subscription_status"] = "trial"
        session["days_left"] = days_left
        return redirect("/")

    return render_template("login.html", register_mode=True)


@app.route("/logout")
def logout():
    """Cierra la sesión del usuario actual."""
    session.pop("sid", None)
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("user_email", None)
    session.pop("user_role", None)
    session.pop("subscription_status", None)
    session.pop("days_left", None)
    return redirect("/login")


# ----------------------------------------------------------------------
# Rutas Principales
# ----------------------------------------------------------------------
@app.route("/landing")
def landing():
    """Página de aterrizaje pública."""
    return render_template("landing.html")


@app.route("/")
def index():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/landing")

    user = database.get_user_by_id(user_id)
    if not user:
        session.clear()
        return redirect("/login")

    is_allowed, days_left, msg = database.check_user_access(user)
    if not is_allowed:
        return render_template("plans.html") # Redirigir a planes en vez de bloquear

    return render_template(
        "index.html",
        user_name=user["full_name"],
        user_email=user["email"],
        user_role=user["role"],
        subscription_status=user["subscription_status"],
        days_left=days_left,
        cesium_ion_token=os.environ.get("CESIUM_ION_TOKEN", ""),
    )


@app.route("/plans")
def plans():
    """Pantalla informativa de planes."""
    return render_template("plans.html")


# ----------------------------------------------------------------------
# Catálogo de Lotes
# ----------------------------------------------------------------------
def _require_user():
    """Helper: valida sesión y acceso. Retorna (user_dict, error_response)."""
    user_id = session.get("user_id")
    if not user_id:
        return None, (jsonify({"status": "error", "message": "No autenticado."}), 401)
    user = database.get_user_by_id(user_id)
    if not user:
        return None, (jsonify({"status": "error", "message": "Usuario no encontrado."}), 401)
    is_allowed, _, msg = database.check_user_access(user)
    if not is_allowed:
        return None, (jsonify({"status": "error", "message": msg}), 403)
    return dict(user), None


@app.route("/dashboard")
def dashboard_view():
    """Vista general de métricas acumuladas de campaña."""
    user, err = _require_user()
    if err:
        return redirect("/login")
    
    stats = database.get_user_aggregated_stats(user["id"])
    return render_template(
        "dashboard.html",
        user_name=user["full_name"],
        user_email=user["email"],
        user_role=user["role"],
        subscription_status=user["subscription_status"],
        days_left=session.get("days_left"),
        stats=stats,
    )


@app.route("/api/stats")
def api_stats():
    """Endpoint JSON con las estadísticas del usuario."""
    user, err = _require_user()
    if err:
        return err
    stats = database.get_user_aggregated_stats(user["id"])
    return jsonify({"status": "ok", "stats": stats})


@app.route("/parcels")
def parcels_view():
    """Catálogo de lotes del usuario."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    user = database.get_user_by_id(user_id)
    if not user:
        session.clear()
        return redirect("/login")
    is_allowed, days_left, msg = database.check_user_access(user)
    if not is_allowed:
        session.clear()
        return render_template("login.html", error=msg)
    parcels = database.get_user_parcels(user_id)
    return render_template(
        "parcels.html",
        user_name=user["full_name"],
        user_email=user["email"],
        user_role=user["role"],
        subscription_status=user["subscription_status"],
        days_left=days_left,
        parcels=parcels,
    )


@app.route("/api/parcels", methods=["GET"])
def api_list_parcels():
    """Lista todos los lotes del usuario autenticado."""
    user, err = _require_user()
    if err:
        return err
    parcels = database.get_user_parcels(user["id"])
    return jsonify({"status": "ok", "parcels": parcels})


@app.route("/api/parcels/save", methods=["POST"])
def api_save_parcel():
    """Guarda el lote actualmente cargado en la sesión para el usuario."""
    user, err = _require_user()
    if err:
        return err

    state = get_state()
    field = state.get("field", {})
    if not field:
        return jsonify({"status": "error", "message": "No hay lote cargado en la sesión."}), 400

    # Nombre puede venir del body JSON o del documento KML
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or field.get("doc_name") or "Lote sin nombre").strip()
    description = (body.get("description") or field.get("description") or "").strip()

    # El contenido KML se obtiene del source_file si es el lote de ejemplo,
    # o del campo raw_kml que el frontend puede enviar
    kml_content = body.get("kml_content") or state.get("kml_raw") or ""
    hectares = float(field.get("hectares") or 0.0)

    if not kml_content:
        return jsonify({"status": "error", "message": "No se pudo obtener el contenido KML del lote."}), 400

    parcel_id = database.save_parcel(user["id"], name, description, kml_content, hectares)
    return jsonify({
        "status": "ok",
        "message": f"Lote «{name}» guardado correctamente ({hectares:.2f} ha).",
        "parcel_id": parcel_id,
    })


@app.route("/api/parcels/<int:parcel_id>", methods=["GET"])
def api_get_parcel(parcel_id):
    """Carga un lote guardado y lo activa en la sesión del usuario."""
    user, err = _require_user()
    if err:
        return err
    parcel = database.get_parcel(parcel_id, user["id"])
    if not parcel:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404
    # Cargar el KML en la sesión
    try:
        state = get_state()
        payload = load_kml(state, parcel["kml_content"], parcel["name"])
        payload["message"] = f"Lote «{parcel['name']}» cargado desde tu catálogo."
        payload["parcel_id"] = parcel_id
        # Guardar KML raw y vínculo en el estado para historial y re-guardado
        state["kml_raw"] = parcel["kml_content"]
        state["parcel_id"] = parcel_id
        observability.emit(
            "parcel.loaded",
            user_id=user["id"],
            parcel_id=parcel_id,
            source="catalog",
        )
        return jsonify(payload)
    except Exception as exc:
        return jsonify({"status": "error", "message": f"Error al cargar el lote: {exc}"}), 400


@app.route("/api/parcels/<int:parcel_id>", methods=["PATCH"])
def api_update_parcel(parcel_id):
    """Actualiza nombre y descripción de un lote."""
    user, err = _require_user()
    if err:
        return err
    body = request.get_json(silent=True) or {}
    name = body.get("name", "").strip()
    description = body.get("description", "").strip()
    if not name:
        return jsonify({"status": "error", "message": "El nombre no puede estar vacío."}), 400
    updated = database.update_parcel(parcel_id, user["id"], name, description)
    if not updated:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404
    return jsonify({"status": "ok", "message": f"Lote «{name}» actualizado."})


@app.route("/api/parcels/<int:parcel_id>", methods=["DELETE"])
def api_delete_parcel(parcel_id):
    """Elimina un lote del usuario."""
    user, err = _require_user()
    if err:
        return err
    deleted = database.delete_parcel(parcel_id, user["id"])
    if not deleted:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404
    return jsonify({"status": "ok", "message": "Lote eliminado."})


@app.route("/api/parcels/<int:parcel_id>/history", methods=["GET"])
def api_parcel_history(parcel_id):
    """Historial de reportes de un lote."""
    user, err = _require_user()
    if err:
        return err
    history = database.get_parcel_report_history(parcel_id, user["id"])
    return jsonify({"status": "ok", "history": history})


# ----------------------------------------------------------------------
# Conectores para visores externos (KMLEarthPro / Maple)
# ----------------------------------------------------------------------
@app.route("/api/catalog", methods=["GET"])
def api_catalog():
    """Catálogo liviano de lotes con enlaces para visores externos."""
    user, err = _require_user()
    if err:
        return err
    parcels = database.get_user_parcels(user["id"])
    items = []
    for parcel in parcels:
        pid = parcel["id"]
        items.append({
            "id": pid,
            "name": parcel["name"],
            "description": parcel.get("description") or "",
            "hectares": parcel.get("hectares"),
            "created_at": parcel.get("created_at"),
            "links": {
                "self": f"/api/parcels/{pid}",
                "data": f"/api/parcels/{pid}/data",
                "kml": f"/api/parcels/{pid}/kml",
                "geojson": f"/api/parcels/{pid}/geojson",
                "history": f"/api/parcels/{pid}/history",
            },
        })
    return jsonify({
        "status": "ok",
        "title": "Catálogo de lotes PreVuelo",
        "count": len(items),
        "parcels": items,
    })


@app.route("/api/parcels/<int:parcel_id>/data", methods=["GET"])
def api_get_parcel_data(parcel_id):
    """Datos normalizados del lote sin mutar la sesión del usuario."""
    user, err = _require_user()
    if err:
        return err
    parcel = database.get_parcel(parcel_id, user["id"])
    if not parcel:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404

    try:
        parsed = parse_kml(parcel["kml_content"], default_name=parcel["name"])
        history = database.get_parcel_report_history(parcel_id, user["id"], limit=1)
        parameters = dict(DEFAULT_PARAMETERS)
        if history:
            try:
                saved_params = json.loads(history[0]["parameters_json"])
                if isinstance(saved_params, dict):
                    parameters.update(saved_params)
            except (TypeError, ValueError):
                pass
        report = calcular_informe_predictivo(
            parsed, parameters, parameters.get("wind_speed", DEFAULT_PARAMETERS["wind_speed"])
        )
        observability.emit(
            "parcel.data_exported", user_id=user["id"], parcel_id=parcel_id, format="normalized"
        )
        return jsonify({
            "status": "ok",
            "parcel": {
                "id": parcel_id,
                "name": parcel["name"],
                "description": parcel.get("description") or "",
                "hectares": parcel.get("hectares"),
                "created_at": parcel.get("created_at"),
            },
            "field": parsed,
            "parameters": parameters,
            "report": report,
            "links": {
                "kml": f"/api/parcels/{parcel_id}/kml",
                "geojson": f"/api/parcels/{parcel_id}/geojson",
            },
        })
    except Exception as exc:
        return jsonify({"status": "error", "message": f"No se pudo preparar el lote: {exc}"}), 400


@app.route("/api/parcels/<int:parcel_id>/kml", methods=["GET"])
def api_download_parcel_kml(parcel_id):
    """Descarga el KML original para abrirlo en KMLEarthPro u otro visor."""
    user, err = _require_user()
    if err:
        return err
    parcel = database.get_parcel(parcel_id, user["id"])
    if not parcel:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404

    observability.emit(
        "parcel.data_exported", user_id=user["id"], parcel_id=parcel_id, format="kml"
    )
    return send_file(
        io.BytesIO(parcel["kml_content"].encode("utf-8")),
        mimetype="application/vnd.google-earth.kml+xml",
        as_attachment=True,
        download_name=f"{_safe_download_name(parcel['name'])}.kml",
    )


@app.route("/api/parcels/<int:parcel_id>/geojson", methods=["GET"])
def api_get_parcel_geojson(parcel_id):
    """GeoJSON de zonas y obstáculos para motores tipo MapLibre / Cesium."""
    user, err = _require_user()
    if err:
        return err
    parcel = database.get_parcel(parcel_id, user["id"])
    if not parcel:
        return jsonify({"status": "error", "message": "Lote no encontrado."}), 404

    try:
        parsed = parse_kml(parcel["kml_content"], default_name=parcel["name"])
        geojson = _parsed_to_geojson(parsed, parcel)
        observability.emit(
            "parcel.data_exported", user_id=user["id"], parcel_id=parcel_id, format="geojson"
        )
        return jsonify(geojson)
    except Exception as exc:
        return jsonify({"status": "error", "message": f"No se pudo generar el GeoJSON: {exc}"}), 400


@app.route("/api/report", methods=["GET"])
def get_report():
    """Informe del usuario: lote, parametros y metricas de rentabilidad."""
    _, err = _require_user()
    if err:
        return err
    return jsonify(build_payload(get_state()))


@app.route("/api/status", methods=["GET"])
def get_status():
    """Alias de compatibilidad de /api/report."""
    _, err = _require_user()
    if err:
        return err
    return jsonify(build_payload(get_state()))


@app.route("/api/health", methods=["GET"])
def health():
    """Endpoint público para monitoreo (Maple / OTLP)."""
    return jsonify({
        "status": "ok",
        "service": "prevuelo",
        "time": datetime.utcnow().isoformat() + "Z",
    })


@app.route("/api/import_kml", methods=["POST"])
def import_kml():
    """Importa un KML (multipart, campo kml_file) y devuelve el informe."""
    user, err = _require_user()
    if err:
        return err
    file = request.files.get("kml_file")
    if not file or not file.filename:
        return jsonify({"status": "error", "message": "No se recibio ningun archivo KML."}), 400

    saved = False
    try:
        raw_bytes = file.read()
        kml_text = raw_bytes.decode("utf-8", errors="replace")
        state = get_state()
        # Guardamos el contenido raw para poder persistir luego en parcels
        state["kml_raw"] = kml_text
        state["parcel_id"] = None
        payload = load_kml(state, kml_text, file.filename)

        # Persistencia en base de datos vinculada al usuario autenticado
        try:
            parcel_id = database.save_parcel(
                user_id=user["id"],
                name=payload["doc_name"],
                description=payload["description"],
                kml_content=kml_text,
                hectares=payload["report"]["hectares"],
            )
            state["parcel_id"] = parcel_id
            payload["parcel_id"] = parcel_id
            _record_report_history(state)
            saved = True
            observability.emit(
                "parcel.imported",
                user_id=user["id"],
                parcel_id=parcel_id,
                hectares=payload["report"]["hectares"],
                source=file.filename,
            )
        except Exception as db_err:
            print(f"Aviso: no se pudo persistir el lote en BD: {db_err}")

        payload["message"] = (
            f"KML '{payload['doc_name']}' analizado{' y guardado' if saved else ''}: "
            f"{payload['report']['hectares']} ha, "
            f"{payload['report']['zone_count']} ambientes."
        )
        return jsonify(payload)
    except Exception as exc:
        return jsonify({
            "status": "error",
            "message": f"No se pudo interpretar el KML: {exc}",
        }), 400


@app.route("/api/load_default_kml", methods=["POST"])
def load_default_kml():
    """Recarga el lote de ejemplo test_mapa.kml."""
    user, err = _require_user()
    if err:
        return err
    path = os.path.join(BASE_DIR, "test_mapa.kml")
    if not os.path.isfile(path):
        return jsonify({"status": "error", "message": "No se encontro test_mapa.kml."}), 400

    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            kml_text = f.read()
        state = get_state()
        state["kml_raw"] = kml_text
        state["parcel_id"] = None
        payload = load_kml(state, path, "test_mapa.kml")
        payload["message"] = "Lote de ejemplo test_mapa.kml cargado."
        observability.emit("parcel.example_loaded", user_id=user["id"])
        return jsonify(payload)
    except Exception as exc:
        return jsonify({"status": "error", "message": f"Error al cargar el lote: {exc}"}), 400


@app.route("/api/report/config", methods=["POST"])
def configure_report():
    """Actualiza precio, ahorro, velocidad y viento; recalcula el informe."""
    user, err = _require_user()
    if err:
        return err
    state = get_state()
    if not state["field"]:
        return jsonify({"status": "error", "message": "Cargue un KML antes de configurar."}), 400

    data = request.get_json(silent=True) or {}

    if "price_per_hectare" in data:
        price = _as_float(data.get("price_per_hectare"), None)
        if price is None or price <= 0 or price > 100000:
            return jsonify({"status": "error", "message": "Precio por hectarea invalido."}), 400
        state["parameters"]["price_per_hectare"] = round(price, 2)

    if "savings_percent" in data:
        savings = _as_float(data.get("savings_percent"), None)
        if savings is None or savings < 0 or savings > 100:
            return jsonify({"status": "error", "message": "Porcentaje de ahorro invalido."}), 400
        state["parameters"]["savings_percent"] = round(savings, 1)

    if "application_speed" in data:
        speed = _as_float(data.get("application_speed"), None)
        if speed is None or speed < 0.5 or speed > 20:
            return jsonify({"status": "error", "message": "Velocidad de labor invalida."}), 400
        state["parameters"]["application_speed"] = round(speed, 2)

    if "swath_width" in data:
        swath = _as_float(data.get("swath_width"), None)
        if swath is None or swath < 4 or swath > 14:
            return jsonify({"status": "error", "message": "Separacion entre pasadas invalida."}), 400
        state["parameters"]["swath_width"] = round(swath, 2)

    if "wind_speed" in data:
        wind = _as_float(data.get("wind_speed"), None)
        if wind is None or wind < 0 or wind > 15:
            return jsonify({"status": "error", "message": "Velocidad de viento invalida."}), 400
        state["parameters"]["wind_speed"] = round(wind, 1)

    if "droplet_diameter" in data:
        droplet = _as_float(data.get("droplet_diameter"), None)
        if droplet is None or droplet < 50 or droplet > 800:
            return jsonify({"status": "error", "message": "Diámetro de gota invalido (50-800 micrones)."}), 400
        state["parameters"]["droplet_diameter"] = round(droplet, 1)

    payload = recompute_report(state)
    _record_report_history(state)
    payload["message"] = "Parametros actualizados y reporte recalculado."
    observability.emit(
        "report.recomputed",
        user_id=user["id"],
        parcel_id=state.get("parcel_id"),
        roi_percent=state["predictive_report"].get("roi_percent"),
    )
    return jsonify(payload)


def _pdf_page(canvas, doc):
    """Fondo papel, marcas de registro y pie de página del tema 'Plano de campo'."""
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(PDF_PAPER)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)

    margin = 12 * mm
    tick = 5 * mm
    canvas.setStrokeColor(PDF_RULE)
    canvas.setLineWidth(0.5)
    for x, x_dir in ((margin, 1), (width - margin, -1)):
        for y, y_dir in ((margin, 1), (height - margin, -1)):
            canvas.line(x, y, x + tick * x_dir, y)
            canvas.line(x, y, x, y + tick * y_dir)

    canvas.line(margin, 15 * mm, width - margin, 15 * mm)
    canvas.setFillColor(PDF_INK_3)
    canvas.setFont(PDF_UI_FONT, 7)
    canvas.drawString(margin, 9 * mm, "PreVuelo · Plano de campo")
    canvas.drawRightString(width - margin, 9 * mm, f"Pág. {doc.page}")
    canvas.restoreState()


class VerdictBand(Flowable):
    """Banda de veredicto a todo el ancho, con sello levemente rotado."""

    def __init__(self, label, detail, color):
        Flowable.__init__(self)
        self.label = label
        self.detail = detail
        self.color = color
        self.height = 18 * mm
        self.width = 178 * mm

    def wrap(self, availWidth, availHeight):
        self.width = availWidth
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setFillColor(self.color)
        canvas.rect(0, 0, self.width, self.height, stroke=0, fill=1)

        canvas.setFillColor(colors.white)
        canvas.setFont(PDF_UI_BOLD, 10.5)
        canvas.drawString(6 * mm, self.height / 2 + 1.5 * mm, f"VEREDICTO · {self.label}")
        canvas.setFont(PDF_UI_FONT, 7)
        canvas.setFillColor(PDF_PAPER)
        canvas.drawString(6 * mm, self.height / 2 - 4 * mm, self.detail[:110])

        stamp_w, stamp_h = 44 * mm, 11 * mm
        x = self.width - stamp_w - 5 * mm
        y = (self.height - stamp_h) / 2
        canvas.setFillColor(PDF_PAPER_RAISED)
        canvas.rect(x, y, stamp_w, stamp_h, stroke=0, fill=1)
        canvas.setFillColor(self.color)
        canvas.saveState()
        canvas.translate(x + stamp_w / 2, y + stamp_h / 2)
        canvas.rotate(-1.2)
        canvas.setFont(PDF_UI_BOLD, 10)
        canvas.drawCentredString(0, -3.2, self.label)
        canvas.restoreState()
        canvas.restoreState()


def _pdf_style(name, font=PDF_UI_FONT, size=8.2, leading=None, color=PDF_INK,
               alignment=0, space_after=0):
    return ParagraphStyle(
        name,
        fontName=font,
        fontSize=size,
        leading=leading or size * 1.35,
        textColor=color,
        alignment=alignment,
        spaceAfter=space_after,
    )


def _section_rule(label):
    style = _pdf_style(f"section-{label}", PDF_UI_BOLD, 8, color=PDF_GREEN)
    table = Table(
        [[Paragraph(escape(label.upper()), style)]],
        colWidths=[178 * mm],
    )
    table.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, PDF_GREEN),
        ("LEFTPADDING", (0, 0), (-1, 0), 0),
        ("RIGHTPADDING", (0, 0), (-1, 0), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 0),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
    ]))
    return table


def _ledger_style(header_bg=PDF_INK, value_col=1):
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), PDF_UI_BOLD),
        ("FONTSIZE", (0, 0), (-1, 0), 7.5),
        ("FONTNAME", (0, 1), (0, -1), PDF_UI_FONT),
        ("FONTNAME", (value_col, 1), (-1, -1), PDF_MONO_FONT),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("TEXTCOLOR", (0, 1), (-1, -1), PDF_INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, PDF_INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, PDF_GRID),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PDF_PAPER, PDF_PAPER_RAISED]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ])


@app.route("/api/report_pdf", methods=["GET"])
def report_pdf():
    """Genera y descarga el informe PDF del lote actual."""
    _, err = _require_user()
    if err:
        return err
    state = get_state()
    report = state.get("predictive_report")
    field = state.get("field") or {}
    if not report or not field:
        return jsonify({"status": "error", "message": "No hay informe disponible. Cargue un KML."}), 400

    params = state["parameters"]
    recommended = report.get("recommended") or {}
    verdict_map = {
        "optimo": ("APLICAR", PDF_GREEN),
        "aceptable": ("APLICAR", PDF_GREEN),
        "precaucion": ("PRECAUCIÓN", PDF_OCHRE),
        "no_aplicar": ("NO APLICAR", PDF_RED),
    }
    verdict_label, verdict_color = verdict_map.get(
        recommended.get("wind_status"), ("REVISAR", PDF_INK)
    )
    wind_detail = (
        f"{recommended.get('wind_label', 'Viento no informado')} · "
        f"{params['wind_speed']} m/s · gota {params.get('droplet_diameter', 300)} micrones"
    )

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=16 * mm,
        bottomMargin=20 * mm,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        title="Reporte Predictivo de Rentabilidad · PreVuelo",
        author="PreVuelo",
    )

    elements = []
    elements.append(VerdictBand(verdict_label, wind_detail, verdict_color))
    elements.append(Spacer(1, 9))

    doc_name = field.get("doc_name", "Lote sin nombre")
    generated = datetime.now().strftime("%d/%m/%Y %H:%M")
    title_style = _pdf_style("pdf-title", PDF_UI_BOLD, 16, leading=19, color=PDF_INK)
    meta_style = _pdf_style("pdf-meta", PDF_MONO_FONT, 7.5, color=PDF_INK_3)
    title_block = Paragraph("Reporte Predictivo<br/>de Rentabilidad", title_style)
    meta_block = Paragraph(
        escape(f"LOTE · {doc_name} · {report['hectares']} HA · {generated}"),
        meta_style,
    )

    logo_path = os.path.join(BASE_DIR, "static", "logo-futurista.png")
    if os.path.isfile(logo_path):
        logo = Image(logo_path, width=18 * mm, height=18 * mm)
        header = Table(
            [[title_block, logo], [meta_block, Paragraph("", meta_style)]],
            colWidths=[156 * mm, 22 * mm],
        )
        header.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
        ]))
    else:
        header = Table([[title_block], [meta_block]], colWidths=[178 * mm])
        header.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
        ]))
    elements.append(header)

    description = (field.get("description") or "").strip()
    if description:
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(
            escape(description[:400]),
            _pdf_style("pdf-desc", PDF_UI_FONT, 8, color=PDF_INK_3),
        ))
    elements.append(Spacer(1, 10))

    elements.append(_section_rule("Resumen de operación"))
    summary = [
        ["Indicador", "Valor"],
        ["Superficie del lote", f"{report['hectares']} ha"],
        ["Dosis promedio", f"{report['target_dose']} L/ha"],
        ["Caldo total requerido", f"{report['total_liters']} L"],
        ["Tiempo de labor estimado", f"{report['application_time_hours']} h"],
        ["Ancho de faja", f"{report['swath_width']} m"],
        ["Costo operativo total", f"USD {report['cost_total_usd']}"],
        [f"Ahorro de caldo ({report['savings_percent']}%)", f"{report['savings_liters']} L"],
        ["Ahorro económico estimado", f"USD {report['cost_savings_usd']}"],
        ["ROI / Retorno de inversión", f"{report['roi_percent']} %"],
        ["Riesgo de deriva por viento", f"{report['drift_estimate_percent']} %"],
        ["Diámetro de gota configurado", f"{report.get('droplet_diameter', 300)} micrones"],
        ["Ambientes / obstáculos", f"{report['zone_count']} / {report['obstacle_count']}"],
    ]
    summary_table = Table(summary, colWidths=[118 * mm, 60 * mm])
    summary_table.setStyle(_ledger_style(PDF_INK))
    elements.append(summary_table)
    elements.append(Spacer(1, 11))

    if recommended:
        elements.append(_section_rule("Configuración ideal de aplicación"))
        rec_rows = [
            ["Variable", "Valor recomendado"],
            ["Altitud de aplicación", f"{recommended.get('altitude_m', 0)} m"],
            ["Velocidad de avance", f"{recommended.get('speed_m_s', 0)} m/s"],
            ["Separación entre pasadas", f"{recommended.get('swath_width_m', 0)} m"],
            ["Caudal requerido", f"{recommended.get('flow_rate_l_min', 0)} L/min"],
            ["Cantidad de pasadas", f"{recommended.get('passes', 0)}"],
            ["Distancia estimada", f"{recommended.get('distance_km', 0)} km"],
            ["Recargas de tanque (40 L)", f"{recommended.get('tank_refills', 0)}"],
            ["Baterías estimadas (12 min)", f"{recommended.get('battery_cycles', 0)}"],
            ["Estado del viento", recommended.get("wind_label", "-")],
            ["Diámetro de gota sugerido", f"{recommended.get('droplet_diameter_microns', 300)} micrones"],
        ]
        rec_table = Table(rec_rows, colWidths=[118 * mm, 60 * mm])
        rec_table.setStyle(_ledger_style(PDF_GREEN))
        elements.append(rec_table)
        elements.append(Spacer(1, 6))
        note_style = _pdf_style("pdf-note", PDF_UI_FONT, 7.8, color=PDF_INK_3)
        for note in recommended.get("notes", []):
            elements.append(Paragraph(f"— {escape(note)}", note_style))
        elements.append(Spacer(1, 11))

    if report.get("zones"):
        elements.append(_section_rule("Detalle por ambiente"))
        zone_rows = [["Ambiente", "Superficie", "Dosis", "Caldo", "Costo"]]
        for zone in report["zones"]:
            zone_rows.append([
                zone["name"],
                f"{zone['hectares']} ha",
                f"{zone['target_dose']} L/ha",
                f"{zone['liters']} L",
                f"USD {zone['cost_usd']}",
            ])
        zone_table = Table(
            zone_rows,
            colWidths=[58 * mm, 24 * mm, 26 * mm, 28 * mm, 42 * mm],
        )
        zone_table.setStyle(_ledger_style(PDF_GREEN))
        elements.append(zone_table)
        elements.append(Spacer(1, 11))

    elements.append(_section_rule("Parámetros de cálculo"))
    param_text = (
        f"USD {params['price_per_hectare']}/ha · ahorro {params['savings_percent']}% · "
        f"velocidad {params['application_speed']} m/s · pasadas {params.get('swath_width', 8)} m · "
        f"viento {params['wind_speed']} m/s · gota {params.get('droplet_diameter', 300)} micrones"
    )
    elements.append(Paragraph(escape(param_text), meta_style))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "Los valores son estimaciones pre-aplicación y no reemplazan una prescripción agronómica.",
        _pdf_style("pdf-legal", PDF_UI_FONT, 7.5, color=PDF_INK_3),
    ))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "Desarrollado por <b>guruweb.com.ar</b> · WhatsApp: +54 9 2657 284903",
        _pdf_style("pdf-agency", PDF_UI_FONT, 7.5, color=PDF_INK_3),
    ))

    doc.build(elements, onFirstPage=_pdf_page, onLaterPages=_pdf_page)
    buf.seek(0)
    filename = f"Reporte_Rentabilidad_{_slug(field.get('doc_name'))}.pdf"
    return send_file(buf, as_attachment=True, download_name=filename, mimetype="application/pdf")




# ----------------------------------------------------------------------
# Panel de administracion
# ----------------------------------------------------------------------
def _require_admin():
    """Helper: valida sesion y rol admin. Retorna (user_dict, error_response)."""
    user, err = _require_user()
    if err:
        return None, err
    if not database.is_admin(user["id"]):
        return None, (jsonify({"status": "error", "message": "Acceso de administrador requerido."}), 403)
    return user, None


@app.route("/admin")
def admin_view():
    """Backoffice exclusivo del dueno del SaaS."""
    user, err = _require_admin()
    if err:
        return redirect("/login")

    stats = database.get_admin_stats()
    users = database.list_all_users()
    # Convertir filas a dicts comodos para la plantilla
    user_list = []
    for row in users:
        d = dict(row) if hasattr(row, "keys") else row
        phone = (d.get("phone") if isinstance(d, dict) else None) or ""
        user_list.append({
            "id": d["id"],
            "email": d["email"],
            "full_name": d["full_name"],
            "phone": phone,
            "phone_digits": "".join(ch for ch in phone if ch.isdigit()),
            "role": d["role"],
            "subscription_status": d["subscription_status"],
            "trial_ends_at": d["trial_ends_at"],
            "created_at": d["created_at"],
        })

    return render_template(
        "admin.html",
        user_name=user["full_name"],
        user_email=user["email"],
        current_admin_id=user["id"],
        stats=stats,
        users=user_list,
    )


@app.route("/api/admin/stats", methods=["GET"])
def admin_stats():
    """Devuelve estadisticas de uso para el panel de administracion."""
    user, err = _require_admin()
    if err:
        return err
    try:
        stats = database.get_admin_stats()
        return jsonify({
            "status": "success",
            "data": {
                "users": stats["users"],
                "trial": stats["trial"],
                "pro": stats["pro"],
                "enterprise": stats["enterprise"],
                "parcels": stats["parcels"],
                "hectares": stats["hectares"],
                "today": stats["today"],
                "week": stats["week"],
                "month": stats["month"],
            },
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error al obtener estadisticas: {e}"}), 500


@app.route("/api/admin/users/<int:user_id>/subscription", methods=["POST"])
def admin_set_subscription(user_id):
    """Cambia la suscripcion de un usuario (activar / pasar a Pro / trial)."""
    user, err = _require_admin()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    new_status = (data.get("subscription_status") or "").strip().lower()
    if not new_status:
        return jsonify({"status": "error", "message": "Falta subscription_status."}), 400
    try:
        ok = database.set_user_subscription(user_id, new_status)
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error al actualizar: {e}"}), 500
    if not ok:
        return jsonify({"status": "error", "message": "Usuario no encontrado."}), 404
    return jsonify({"status": "success", "message": f"Usuario #{user_id} -> {new_status}"})


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
def admin_delete_user(user_id):
    """Elimina un usuario no administrador y sus lotes/reportes."""
    user, err = _require_admin()
    if err:
        return err
    if user_id == user["id"] or database.is_admin(user_id):
        return jsonify({"status": "error", "message": "No podés eliminar una cuenta de administrador."}), 400
    try:
        ok = database.delete_user(user_id)
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error al eliminar: {e}"}), 500
    if not ok:
        return jsonify({"status": "error", "message": "Usuario no encontrado."}), 404
    return jsonify({"status": "success", "message": f"Usuario #{user_id} eliminado."})


# ----------------------------------------------------------------------
# Carga inicial del lote de ejemplo (plantilla para nuevas sesiones)
# ----------------------------------------------------------------------
_init_default_state()


if __name__ == "__main__":
    print(f"Reporte Predictivo de Rentabilidad en http://0.0.0.0:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
