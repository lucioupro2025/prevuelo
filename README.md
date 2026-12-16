# PreVuelo — Reporte Predictivo de Rentabilidad Agrícola

Herramienta SaaS de análisis pre-aplicación para drones agrícolas: toma un **lote real en formato KML** (QGIS, WebODM, DJI Terra, Mavic 3M / Agras) y entrega, antes de mover un solo litro de caldo, la **superficie, el volumen necesario, el tiempo de labor, el costo operativo, el ahorro estimado, el ROI, el riesgo de deriva por viento y la configuración ideal de aplicación**.

Incluye **visor 2D y visor 3D sobre relieve real (Cesium.js)**, catálogo de lotes guardados, dashboard acumulado de campaña, exportación **PDF / KML / GeoJSON** y backoffice de administración.

> **Producción online:** [https://prevuelodrone.com](https://prevuelodrone.com) (VPS Hostinger + Easypanel).

> Cada usuario cuenta con su propia sesión, historial y catálogo privado de lotes.

---

## Índice

1. [Qué hace](#1-qué-hace)
2. [Interfaz y sistema de diseño](#2-interfaz-y-sistema-de-diseño)
3. [Métricas y fórmulas](#3-métricas-y-fórmulas)
4. [Configuración ideal de aplicación](#4-configuración-ideal-de-aplicación)
5. [Visor 2D y 3D con relieve real](#5-visor-2d-y-3d-con-relieve-real)
6. [Carga y exportación de lotes KML](#6-carga-y-exportación-de-lotes-kml)
7. [API REST y rutas principales](#7-api-rest-y-rutas-principales)
8. [Estructura del proyecto](#8-estructura-del-proyecto)
9. [Instalación y despliegue](#9-instalación-y-despliegue)
10. [Problemas comunes](#10-problemas-comunes)
11. [Documentación adicional](#11-documentación-adicional)

---

## 1. Qué hace

El flujo de trabajo está pensado para tomar la decisión en campo en menos de 5 segundos:

1. **Cargar el lote** — al iniciar se carga `test_mapa.kml` (o el último lote guardado del usuario) y podés importar cualquier otro `.kml` / `.xml`.
2. **Ver el plano en 2D o 3D** — la geometría del KML se dibuja sobre mapa satelital/callejero en 2D o en **globo 3D con relieve de terreno**, volúmenes por ambiente, obstáculos y punto base.
3. **Ajustar variables** — viento, separación entre pasadas, velocidad de avance, diámetro de gota, precio por hectárea y porcentaje de ahorro. El informe se recalcula en el acto.
4. **Leer el veredicto y el reporte** — banda superior de veredicto (*Aplicar / Precaución / No aplicar*), costo y ahorro, configuración recomendada y detalle por ambiente.
5. **Guardar y exportar** — tus lotes quedan guardados en **Mis lotes** (`/parcels`), suman en el **Dashboard de Campaña** (`/dashboard`) y podés descargar el **PDF** profesional o exportar el **KML / GeoJSON**.

---

## 2. Interfaz y sistema de diseño

La aplicación implementa el sistema de diseño **"Plano de campo"** ([design.md](design.md)), con fuentes auto-hospedadas (`Archivo` + `IBM Plex Mono`) y contraste medido:

| Vista / Módulo | Ruta | Contenido |
| :--- | :--- | :--- |
| **Landing pública** | `/landing` | Presentación del producto, beneficios y planes en USD |
| **Ingreso y registro** | `/login`, `/register` | Acceso con email o teléfono y alta con **prueba gratuita de 15 días** |
| **Mesa de trabajo** | `/` | Banda de veredicto + viento, visor 2D/3D, tabla de ambientes, KPIs, configuración ideal y variables |
| **Mis lotes** | `/parcels` | Catálogo persistente de KMLs del usuario (cargar, renombrar, eliminar) |
| **Dashboard de campaña** | `/dashboard` | Totales acumulados de hectáreas, litros, ahorro en USD y horas de vuelo |
| **Planes** | `/plans` | Planes Mensual (`$15 USD/mes`) y Anual (`$150 USD/año`) |
| **Backoffice Admin** | `/admin` | Métricas globales, listado de clientes con enlace a WhatsApp y gestión de suscripción/eliminación |

Valores del lote por defecto (`test_mapa.kml`):

```
Superficie:       30,87 ha
Ambientes:        2 (16 y 24 L/ha)
Dosis promedio:   19,99 L/ha
Caldo total:      617,2 L
Tiempo de labor:  1,82 h (a 6,5 m/s y 8 m de separación)
Costo operativo:  USD 6.174 (200 USD/ha)
Ahorro estimado:  92,6 L / USD 926,1
ROI:              15,0 %
Deriva:           20,0 % (viento 4 m/s)
```

---

## 3. Métricas y fórmulas

Todas las métricas se calculan en `calcular_informe_predictivo()` (`main.py`).

| Métrica | Campo JSON | Cálculo |
| :--- | :--- | :--- |
| Superficie | `hectares` | Área de los polígonos KML proyectada a metros |
| Dosis promedio | `target_dose` | `Σ(ha × dosis) / ha totales` |
| Caldo total | `total_liters` | `Σ(ha de cada ambiente × su dosis)` |
| Tiempo de labor | `application_time_hours` | `pasadas × largo / (velocidad × 3600)` |
| Ancho de faja | `swath_width` | Separación entre pasadas elegida (8 m por defecto) |
| Costo operativo | `cost_total_usd` | `hectáreas × precio por hectárea` |
| Ahorro de caldo | `savings_liters` | `caldo total × % de ahorro` |
| Ahorro económico | `cost_savings_usd` | `ahorro de caldo × (precio / dosis promedio)` |
| ROI | `roi_percent` | `ahorro económico / costo operativo × 100` |
| Deriva por viento | `drift_estimate_percent` | Estimación según velocidad del viento y diámetro de gota |
| Ambientes | `zone_count` | Cantidad de polígonos con dosis |
| Obstáculos | `obstacle_count` | Árboles y postes detectados |

---

## 4. Configuración ideal de aplicación

El backend devuelve el bloque `report.recommended` con una recomendación operativa derivada del viento, la dosis promedio, el diámetro de gota y la geometría del lote:

| Campo | Descripción |
| :--- | :--- |
| `altitude_m` | Altitud de aplicación sugerida (2,5 a 3,5 m; baja con viento fuerte) |
| `speed_m_s` | Velocidad de avance recomendada según el viento (0 = no aplicar) |
| `swath_width_m` | Separación entre pasadas recomendada según la dosis |
| `flow_rate_l_min` | Caudal requerido: `dosis × separación × velocidad × 0,006` |
| `passes` | Cantidad de pasadas: `ceil(lado corto / separación)` |
| `distance_km` | Distancia total estimada de labor |
| `tank_refills` | Recargas de tanque de 40 L |
| `battery_cycles` | Baterías estimadas (12 min de autonomía) |
| `wind_status` | `optimo`, `aceptable`, `precaucion` o `no_aplicar` |
| `wind_label` | Texto legible del estado del viento |
| `notes` | Avisos operativos (deriva, recargas, dosis variable, caudal) |

---

## 5. Visor 2D y 3D con relieve real

Desde la barra del mapa podés alternar al instante entre **Vista 2D** y **Vista 3D (Globo)**:

* **Relieve real sin cuenta ni API key:** por defecto usa tiles de elevación *Terrarium* de AWS Open Data (`SRTM/GMTED/NED`) decodificados en un `CustomHeightmapTerrainProvider` propio en Cesium.js 1.119.
* **Soporte opcional de Cesium ion:** si se define `CESIUM_ION_TOKEN` en el entorno, activa `createWorldTerrainAsync()`.
* **Ambientes como volúmenes 3D:** cada ambiente se dibuja como un prisma con tapa inclinada siguiendo la pendiente del terreno y paredes laterales ancladas al relieve, con tooltip interactivo al pasar/clicar.
* **Obstáculos y Home Point:** los árboles/postes declarados en el KML se apoyan sobre el terreno (`RELATIVE_TO_GROUND`) y la cámara encuadra el lote completo automáticamente (`flyToField3D`).

---

## 6. Carga y exportación de lotes KML

- **Formatos aceptados:** `.kml` y `.xml` (hasta 15 MB).
- **Lote por defecto:** `test_mapa.kml` (o el último lote del usuario en la base de datos).
- **Recarga:** botón **Lote de ejemplo** → `POST /api/load_default_kml`.
- **Carga manual:** botón **Cargar KML** → `POST /api/import_kml` (multipart, campo `kml_file`).

### Datos que extrae el parser (`core/kml_parser.py`)

| Campo | Descripción |
| :--- | :--- |
| `doc_name` | Nombre del documento KML |
| `description` | Descripción del lote |
| `hectares` | Superficie calculada con Shapely |
| `width` / `height` | Dimensiones del lote en metros |
| `zones` | Ambientes con dosis, ancho de faja, color y coordenadas locales y GPS |
| `obstacles` | Árboles y postes con radio y altura |
| `home_point` | Punto base declarado en el KML |
| `gps_bounds` | Límites geográficos del lote |
| `overlays` | Imágenes superpuestas del KML (si existen) |

---

## 7. API REST y rutas principales

| Endpoint | Método | Descripción |
| :--- | :--- | :--- |
| `/landing`, `/plans` | `GET` | Páginas públicas de producto y precios |
| `/login`, `/register`, `/logout` | `GET`, `POST` | Autenticación y alta con prueba gratuita de 15 días |
| `/` | `GET` | Interfaz principal del operador (requiere sesión) |
| `/parcels` | `GET` | Catálogo visual *Mis lotes* |
| `/dashboard` | `GET` | Dashboard acumulado de campaña |
| `/admin` | `GET` | Panel de administración (solo `is_admin=1`) |
| `/api/health` | `GET` | Health check público para monitoreo |
| `/api/report`, `/api/status` | `GET` | Informe actual: lote, parámetros y métricas |
| `/api/import_kml` | `POST` | Importa y persiste un KML (multipart `kml_file`) |
| `/api/load_default_kml` | `POST` | Recarga `test_mapa.kml` |
| `/api/report/config` | `POST` | Actualiza variables y recalcula el informe (JSON) |
| `/api/report_pdf` | `GET` | Genera y descarga el informe PDF A4 |
| `/api/stats` | `GET` | Métricas acumuladas del usuario |
| `/api/parcels`, `/api/catalog` | `GET` | Listado y catálogo con enlaces KML/GeoJSON/historial |
| `/api/parcels/<id>/kml`, `/geojson`, `/data` | `GET` | Exportación del lote para visores externos (ej. KMLEarthPro) |
| `/api/admin/stats` | `GET` | Métricas globales del SaaS (admin) |
| `/api/admin/users/<id>/subscription` | `POST` | Cambia el plan del usuario (admin) |
| `/api/admin/users/<id>` | `DELETE` | Elimina un usuario no-admin y sus datos (admin) |

Variables ajustables en `POST /api/report/config`:

| Variable | Rango |
| :--- | :--- |
| `wind_speed` | 0 a 15 m/s |
| `swath_width` | 4 a 14 m |
| `application_speed` | 0,5 a 20 m/s |
| `droplet_diameter` | 100 a 600 micrones |
| `price_per_hectare` | Mayor a 0 |
| `savings_percent` | 0 a 100 |

---

## 8. Estructura del proyecto

```
prevuelo/
├── main.py                    # Servidor Flask, rutas, cálculo del informe y PDF
├── database.py                # Persistencia SQLite (SQLITE_PATH) / MySQL, usuarios y lotes
├── observability.py           # Logs JSON estructurados y envío opcional OTLP
├── Dockerfile                 # Imagen Python 3.11 + Gunicorn (-w 1 --threads 4)
├── .dockerignore              # Exclusiones del build de Docker
├── .env.example               # Plantilla de variables de entorno
├── requirements.txt           # Dependencias de producción
├── design.md                  # Especificación del sistema de diseño "Plano de campo"
├── BITACORA_DESARROLLO.md     # Registro cronológico del desarrollo
├── MONETIZACION.md            # Reglas de prueba gratuita y planes
├── Que es esto.md             # Descripción no técnica para operadores
├── test_mapa.kml              # Lote de ejemplo por defecto (San Luis)
├── core/
│   └── kml_parser.py          # Parseo y proyección de KML (Shapely)
├── static/
│   ├── tokens.css             # Tokens OKLCH, tipografía y canvas
│   ├── app.css                # Componentes y responsive
│   ├── fonts.css              # Fuentes auto-hospedadas
│   └── fonts/                 # Archivo + IBM Plex Mono (woff2 + ttf para PDF)
└── templates/
    ├── base.html              # Layout base
    ├── landing.html           # Landing pública
    ├── login.html             # Login y registro
    ├── index.html             # Mesa de trabajo + visor 2D/3D (Cesium.js)
    ├── parcels.html           # Catálogo Mis lotes
    ├── dashboard.html         # Dashboard de campaña
    ├── plans.html             # Planes
    └── admin.html             # Backoffice administrativo
```

### Tecnologías

- **Backend:** Python 3.11+, Flask, Flask-CORS, Gunicorn (`-w 1 --threads 4`).
- **Base de datos:** SQLite (persistente vía `SQLITE_PATH` en volumen Docker) con base multi-motor preparada en `database.py`.
- **Geometría:** Shapely (proyección WGS84 → metros y cálculo de superficies).
- **Reportes:** ReportLab + Pillow (PDF A4 con fuentes embebidas).
- **Frontend:** HTML5, CSS3 ("Plano de campo"), Canvas 2D y **Cesium.js 1.119** con DEM de AWS Terrain Tiles.

---

## 9. Instalación y despliegue

### Desarrollo local

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Copiar `.env.example` a `.env` (para SQLite local podés dejar vacías las variables `MYSQL_*`).
3. Ejecutar:
   ```bash
   python main.py
   ```
4. Abrir `http://localhost:8080`.

### Producción con Docker / Easypanel (VPS Hostinger)

El repositorio incluye `Dockerfile` listo para desplegar en Easypanel:

* **Puerto:** `8080`
* **Comando de arranque:** `gunicorn -w 1 --threads 4 --timeout 120 -b 0.0.0.0:8080 main:app` *(1 proceso con hilos para compartir `_SESSIONS` en memoria)*
* **Volumen persistente recomendado:** montar un volumen en `/app/data` (coincide con `SQLITE_PATH=/app/data/prevuelo.db`)
* **Variables de entorno recomendadas:**
  * `SECRET_KEY`: clave aleatoria larga para sesiones
  * `SQLITE_PATH`: `/app/data/prevuelo.db`
  * `ADMIN_EMAIL` / `ADMIN_PASSWORD` / `ADMIN_NAME`: crea o promueve automáticamente la cuenta administradora al iniciar
  * `CESIUM_ION_TOKEN` *(opcional)*: terreno de Cesium ion en lugar del DEM abierto
  * `OTEL_EXPORTER_OTLP_ENDPOINT` / `OTEL_EXPORTER_OTLP_HEADERS` *(opcional)*: telemetría OTLP

---

## 10. Problemas comunes

| Síntoma | Causa probable | Solución |
| :--- | :--- | :--- |
| No veo los cambios en la interfaz | Caché del navegador | `Ctrl + Shift + R` (o `Ctrl + F5`). |
| El mapa 2D/3D no muestra imagen satelital | Sin conexión o tiles bloqueados | En 2D cambiar fondo a **Calles** o **Sin fondo**; el 3D requiere conexión para el globo y relieve. |
| `POST /api/import_kml` devuelve 400 | El KML no contiene polígonos válidos | Verificar que el archivo tenga `Polygon` y coordenadas WGS84. |
| El puerto 8080 está ocupado en local | Proceso anterior activo | `netstat -ano | findstr :8080` y cerrar el PID. |
| Se pierden usuarios tras re-desplegar en Docker | Falta volumen persistente | Montar volumen en `/app/data` y mantener `SQLITE_PATH=/app/data/prevuelo.db`. |
| Error `502` en Easypanel | Puerto del dominio mal configurado | Verificar en *Dominios* que apunte al puerto **`8080`**. |

---

## 11. Documentación adicional

- **[Que es esto.md](Que%20es%20esto.md)** — descripción simple del proyecto para operadores.
- **[BITACORA_DESARROLLO.md](BITACORA_DESARROLLO.md)** — registro de avances y decisiones técnicas.

---

*Herramienta de análisis para agricultura de precisión · Desarrollada por [guruweb.com.ar](https://guruweb.com.ar) · WhatsApp: +54 9 2657 284903*
