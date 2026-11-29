"""
Puente de observabilidad de PreVuelo (compatible con Maple / OTLP).
===================================================================

Maple (MapleTechLabs/maple) consume OpenTelemetry por OTLP. Este módulo no
agrega dependencias: emite un registro JSON estructurado a stdout y, si está
configurado `OTEL_EXPORTER_OTLP_ENDPOINT`, envía el mismo evento como log OTLP
usando solo la biblioteca estándar.

Variables de entorno:
  OTEL_EXPORTER_OTLP_ENDPOINT   p. ej. http://localhost:4318
  OTEL_EXPORTER_OTLP_HEADERS    p. ej. Authorization=Bearer TU_CLAVE
  PREVUELO_OTLP_TIMEOUT         segundos (por defecto 0.5)
"""

import json
import os
import time
import urllib.request
import uuid
from datetime import datetime, timezone

_SERVICE_NAME = os.environ.get("OTEL_SERVICE_NAME", "prevuelo")
_ENDPOINT = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip().rstrip("/")
_HEADERS_RAW = os.environ.get("OTEL_EXPORTER_OTLP_HEADERS", "").strip()
_TIMEOUT = float(os.environ.get("PREVUELO_OTLP_TIMEOUT", "0.5") or 0.5)


def _clean(value):
    """Convierte el valor a algo seguro y serializable para OTLP."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _parse_headers():
    headers = {"Content-Type": "application/json"}
    for chunk in _HEADERS_RAW.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "=" in chunk:
            key, value = chunk.split("=", 1)
        elif ":" in chunk:
            key, value = chunk.split(":", 1)
        else:
            continue
        key, value = key.strip(), value.strip()
        if key and value:
            headers[key] = value
    return headers


def emit(event, **attributes):
    """Registra un evento estructurado y lo envía a OTLP si está configurado."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": "info",
        "service": _SERVICE_NAME,
        "event": event,
        "trace_id": uuid.uuid4().hex,
        "unix_nano": int(time.time_ns()),
        "attributes": {key: _clean(value) for key, value in attributes.items()},
    }
    print(json.dumps(record, ensure_ascii=False), flush=True)

    if not _ENDPOINT:
        return

    try:
        body = {
            "resourceLogs": [
                {
                    "resource": {
                        "attributes": [
                            {"key": "service.name", "value": {"stringValue": _SERVICE_NAME}}
                        ]
                    },
                    "scopeLogs": [
                        {
                            "scope": {"name": "prevuelo.observability"},
                            "logRecords": [
                                {
                                    "timeUnixNano": str(record["unix_nano"]),
                                    "severityNumber": 9,
                                    "severityText": "INFO",
                                    "body": {"stringValue": event},
                                    "attributes": [
                                        {
                                            "key": key,
                                            "value": {
                                                "stringValue": str(_clean(value))
                                            },
                                        }
                                        for key, value in record["attributes"].items()
                                    ],
                                }
                            ],
                        }
                    ],
                }
            ]
        }
        req = urllib.request.Request(
            f"{_ENDPOINT}/v1/logs",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers=_parse_headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=_TIMEOUT):
            pass
    except Exception as exc:  # observabilidad nunca debe romper la respuesta HTTP
        print(
            json.dumps(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "level": "warning",
                    "service": _SERVICE_NAME,
                    "event": "otel.export_failed",
                    "error": str(exc),
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
