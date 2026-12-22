# 📋 Bitácora de Desarrollo: Prevuelo SaaS

Este documento registra en tiempo real el progreso de desarrollo, las decisiones técnicas y el estado exacto del proyecto. Si el trabajo se interrumpe (corte de luz, reinicio, cambio de sesión), este archivo indica con total claridad **dónde quedamos y qué es lo siguiente por hacer**.

---

## 📌 Estado Actual del Proyecto
* **Fase:** Despliegue en producción completado (`https://prevuelodrone.com` en VPS Hostinger + Easypanel). Etapas 1, 1.5, 2, 3 y primer bloque de Etapa 4 (Dashboard de Campaña) implementados y verificados. Siguiente: **Paso 16** (sistema de roles y equipos).
* **Fecha de inicio:** 2026-11-29
* **Última actualización:** 2026-12-12 15:32
* **Entorno actual:** Producción en `https://prevuelodrone.com` (VPS Hostinger KVM 1 + Easypanel + SSL) y local en `http://localhost:8080`.
* **Motor de BD actual:** SQLite persistente (`/app/data/prevuelo.db` en volumen Docker `prevuelo-data` en producción; `prevuelo.db` en local), con soporte parcial preparado para MySQL / MariaDB.
* **Sistema de diseño:** `design.md` (estado **aplicado**) + `static/tokens.css` + `static/fonts.css` + `static/fonts/` + `static/app.css` + `templates/base.html`.
* **Regla de trabajo:** todo se prueba primero en local; nada se da por hecho sin verificación visual y de accesibilidad.

---

## 🧭 Hoja de Ruta Inmediata (Paso a Paso)

- [x] **Paso 0:** Creación de la Bitácora de Desarrollo (`BITACORA_DESARROLLO.md`).
- [x] **Paso 1:** Configuración de la base de datos local y tabla `users` (email, password hash, nombre, rol, fecha). Implementado en `database.py` e inicializado en `prevuelo.db`.
- [x] **Paso 2:** Creación de la pantalla de Login y Registro (`templates/login.html`) con diseño profesional y adaptado al estilo Prevuelo (Dark UI con verde agrícola y acentos).
- [x] **Paso 3:** Implementación de endpoints de autenticación en `main.py`:
  - `GET /login` y `POST /login` (con validación de credenciales).
  - `GET /register` y `POST /register` (con auto-login).
  - `GET /logout` (limpieza de sesión).
- [x] **Paso 4:** Protección de la ruta principal (`/`) con redirección a `/login` para usuarios no autenticados, e indicador de usuario logueado en la barra superior.
- [x] **Paso 5:** Pruebas automatizadas en localhost (registro, login válido, login inválido, redirecciones y sesión autenticada).
- [x] **Paso 6:** Verificación en navegador del tema aplicado (capturas 1440/390 en el paso previo y medición programática de layout en 320/390/640/768/1024/1440). *Queda pendiente la revisión visual final del usuario en `localhost:8080`.*

### 🎨 Etapa 1.5 — Sistema de diseño "Plano de campo" (en curso)

- [x] **D.1** Auditoría completa de UI (`index.html`, `login.html`): accesibilidad, responsive, estados y anti-patrones de IA. Resultado: **4 críticos · 12 mayores · 7 menores**.
- [x] **D.2** Definición del tema estético *"Plano de campo"* en `design.md`: paleta OKLCH con contraste medido, tipografía, movimientos de firma y contratos de componente.
- [x] **D.3** Creación de `static/tokens.css` (fuente única de verdad) y `static/theme-preview.html` (espécimen navegable verificado).
- [x] **D.4** Aprobación visual del espécimen por el usuario (*"me encanta el nuevo enfoque, empecemos"*).
- [x] **D.5** Aplicar el tema a `templates/login.html` (paleta duplicada eliminada, radios 12/8 eliminados, tabs con semántica ARIA).
- [x] **D.6** Aplicar el tema a `templates/index.html`: banda de veredicto a todo el ancho, viento dentro de la banda, ROI degradado a "Costo y ahorro", workbench con plano + tabla y configuración + cálculo.
- [x] **D.7** Auto-hospedar Archivo + IBM Plex Mono en `static/fonts/` (woff2; 34.928 B + ~45 KB).
- [x] **D.8** Re-verificación: HTML/JS/CSS balanceados, IDs únicos, tokens resueltos, 0 overflow a 320–1440, validación inline y mapeo de viento probados en DOM real. *Queda axe automatizado como refinement (no bloqueante).*
- [x] **D.9** `design.md` final con los tokens y decisiones efectivamente aplicados.
- [x] **D.10** Alinear el PDF (`main.py`, `/api/report_pdf`) al tema "Plano de campo": papel cálido, tinta, verde/ocre/rojo, fuentes del tema y banda de veredicto.

- [x] **Paso 7:** Persistencia de lotes KML por usuario en la tabla `parcels` (para que cada usuario guarde sus propios campos). Catálogo completo implementado (CRUD + pantalla + API).
- [x] **Paso 8:** Preparación para despliegue en Hostinger (configuración de variables de entorno para MySQL de Hostinger). **Implementado y verificado.**

### 🌐 Etapa 2 — Refinamiento y Gestión de Lotes (Cerrada)
- [x] **Paso 9:** Implementación de soporte multi-base de datos (SQLite/MySQL) en `database.py`.
- [x] **Paso 10:** Sistema de carga de configuración `.env` en `main.py`.
- [x] **Paso 11:** Verificación de flujo completo (registro, login, persistencia) con pruebas automatizadas.

---

## 🧭 Hoja de Ruta Inmediata (Siguiente: Etapa 4)

- [x] **Paso 12 (Etapa 3):** Integración del motor 3D Cesium.js (CDN 1.119) con globo, imágenes OSM y capa opcional de relieve real (Cesium ion).
- [x] **Paso 13:** Render 3D de polígonos KML extrudidos, georreferenciados y cámara `flyTo` automática al lote.
- [x] **Paso 14:** Representación 3D de obstáculos (cilindros con radio/altura del KML) y home point; toggle 2D/3D verificado y responsive.

- [x] **Paso 15 (Etapa 4):** Dashboard de campaña con métricas acumuladas (ha, ahorro, tiempo). **Implementado y verificado.**
- [ ] **Paso 16:** Sistema de roles (Administrador, Agrónomo, Piloto) y compartición dentro de un equipo/empresa.

---

## 📝 Registro de Avances y Decisiones

### [2026-12-12 15:25] - Despliegue en Producción (`prevuelodrone.com`) y Mejoras de Backoffice
* **Infraestructura y dominio:** Se registró `prevuelodrone.com` en Hostinger, se apuntó el registro DNS `A @` a la IP del VPS KVM 1 (`212.85.12.233`) y se desplegó en **Easypanel** (puerto `8080`, certificado HTTPS automático).
* **Contenedor (`Dockerfile` + `.dockerignore`):** Imagen `python:3.11-slim` ejecutando `gunicorn -w 1 --threads 4 --timeout 120 -b 0.0.0.0:8080 main:app` (1 worker con hilos para compartir `_SESSIONS` en memoria).
* **Persistencia SQLite (`database.py`):** Se agregó soporte de variable `SQLITE_PATH` (`/app/data/prevuelo.db` en Docker) con creación automática de la carpeta padre, montada sobre el volumen persistente `prevuelo-data` en Easypanel. *(Nota: si en el futuro se migra a MySQL/MariaDB, quedan pendientes convertir placeholders `?` a `%s` en las consultas de `parcels` y unificar el bloque `reports_history` en `init_db()`).*
* **Corrección de ruta `/parcels` (`main.py`):** Se restauró el decorador `@app.route("/parcels")` y `def parcels_view():` que faltaba debajo de `/api/stats` y provocaba `404` al entrar a *Mis lotes*.
* **Bootstrap de administrador (`database.py`, `main.py`):** Se agregó `ensure_admin_user()` para crear o promover automáticamente al dueño mediante las variables de entorno `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME` y `ADMIN_PHONE`.
* **Eliminación de clientes en `/admin`:** Se agregó `database.delete_user()`, el endpoint `DELETE /api/admin/users/<id>` (protegido contra borrado de cuentas admin) y el botón **Eliminar** con confirmación en `templates/admin.html`.
* **Legibilidad móvil (`static/app.css`, `templates/index.html`):** En `≤ 640 px` se aumentaron tamaños y contraste (`--ink-2`) en *Configuración de aplicación* (`.spec`), *Detalle del cálculo* (`.metric-row`), notas, ayudas, tabla apilada, selectores del mapa y campos de formulario (`16 px` para evitar auto-zoom en iOS). Verificado en Chrome headless a `390 px` y `320 px` (`0` overflow).
* **Precios en USD:** Se actualizaron los planes a `$10 USD/mes` y `$99 USD/año` (18 % descuento) en `landing.html`, `plans.html` y `MONETIZACION.md`.
* **Verificación:** `py_compile` + test client de Flask en `/api/health`, `/parcels`, `/dashboard`, bootstrap admin y `DELETE /api/admin/users/<id>` → OK; `https://prevuelodrone.com` online con HTTPS.

### [2026-12-10 18:02] - Ambientes 3D como volumen (extrusión con paredes)
* **Motivación:** los ambientes se dibujaban como una mancha plana pegada al terreno (`entity.polygon` + `CLAMP_TO_GROUND`). En un lote con pendiente no se leían como superficie de aplicación y el borde se perdía contra el relieve.
* **Diseño:** cada ambiente es ahora un prisma con dos piezas:
  - **tapa** a `terreno + espesor`, que sigue la pendiente del lote;
  - **paredes** (`WallGraphics`) desde `terreno + espesor` hasta `terreno − espesor − 2 m`, para que la base quede siempre enterrada y ninguna diferencia de muestreo deje la pared flotando.
  Se conserva `properties` (`zoneName`, hectáreas, dosis) en las dos piezas para que el tooltip 3D siga funcionando.
* **Espesor:** exageración visual, no altura agronómica real: **8 % del lado mayor del lote**, acotado a `[8, 250] m` (`ZONE_VOLUME_RATIO/MIN/MAX`). Se calibró midiendo la altura proyectada en pantalla: con 3 % el prisma medía 5 px en el encuadre general (seguía leyéndose como mancha); con 8 % mide ~18 px en un lote de 600 m.
* **Tapa con primitiva, no con entidad:** en Cesium 1.119, un `entity.polygon` con `perPositionHeight` pasa por `CoplanarPolygonGeometry`, que proyecta los vértices sobre un plano de mejor ajuste y **aplana** la tapa. `PolygonGeometry` con `perPositionHeight` conserva la altura de cada vértice. La tapa se dibuja como `Primitive` (`PerInstanceColorAppearance`, translúcida) en una `PrimitiveCollection` propia (`zoneCaps`), que se vacía en cada `render3D()`. El borde superior se refuerza con una `polyline` de la entidad.
* **Muestreo de alturas (`sampleGroundHeights`):** con terreno de ion se usa `sampleTerrainMostDetailed` sobre el proveedor activo; con el DEM propio se usa `terrainHeightAt` (la misma grilla que alimenta al proveedor, así las paredes coinciden con la malla). Guardas: un token por render (`render3DToken`) descarta respuestas viejas cuando el usuario cambia de lote o de vista.
* **Encuadre (`flyToField3D`):** el destino anterior no dejaba el lote centrado (el borde sur quedaba fuera del canvas). Ahora la cámara se ubica sobre la esfera envolvente (media diagonal + espesor), al sur del centro, con `pitch −38°` y la distancia calculada para que el lote entre completo.
* **Verificación (Chrome headless + CDP, `test_volume_3d.py`, lote sintético en las Sierras de Córdoba):** pared superior = terreno + espesor con **error 0,0 m** en los 8 vértices; base enterrada en todos; tapa conserva el rango de alturas de entrada (no se aplana); tapa visible y pickeable (tooltip); lote completo dentro del encuadre (16/16 puntos) y centrado; 0 errores de consola.
* **Verificación con terreno de ion (`test_ion_3d.py`):** el volumen queda apoyado sobre el terreno de ion (diferencia 0,0 m), 2 ambientes dibujados, cámara 1.657 m, vuelta 3D→2D correcta, 0 errores.
* **Pendiente de decisión:** hoy el terreno de ion tiene prioridad si existe `CESIUM_ION_TOKEN`; invertir la precedencia para usar siempre el DEM propio es una línea en `initCesium()`.

### [2026-12-10 17:16] - Relieve 3D sin Cesium ion (DEM propio)
* **Motivación:** la vista 3D usaba `createWorldTerrainAsync()` de Cesium ion; sin token el globo quedaba como elipsoide plano. Ahora el relieve también funciona sin cuentas ni API keys.
* **Fuente:** tiles "Terrarium" del AWS Open Data (`elevation-tiles-prod`, SRTM/GMTED/NED), gratuitos y con `Access-Control-Allow-Origin: *`. Altura decodificada de RGB: `R*256 + G + B/256 - 32768`.
* **Implementación (`templates/index.html`):** `Cesium.CustomHeightmapTerrainProvider` con grilla de 33×33 por tile y `WebMercatorTilingScheme`. Se cached tiles (128), se reutiliza el tile padre para niveles > 15 (el dataset llega a z15) y hay fallback a altura media + desactivación tras 6 fallos sin ningún éxito.
* **Cámara:** `flyToField3D()` ahora suma la elevación del terreno (nivel 13) a la altura de vuelo, en lugar de volar a altura absoluta sobre el nivel del mar.
* **UI:** se muestra la atribución `Terreno: AWS Terrain Tiles (SRTM/GMTED/NED)` sobre el visor; `drawBasemap()` ya no pisa la atribución en modo 3D.
* **Precedencia:** si existe `CESIUM_ION_TOKEN`, se mantiene el terreno global de ion (mayor detalle); la malla DEM se usa cuando no hay token. Cambiar el orden es una línea en `initCesium()`.
* **Verificación (Chrome headless + CDP, `test_terrain_3d.py`):** provider `dem` activo, `depthTestAgainstTerrain` en true, 60 tiles descargados sin fallos. Altura del globo renderizado 517,8 m vs 518,0 m decodificando el mismo PNG de forma independiente en Python; cámara 1.140 m sobre el suelo; 0 errores de consola.
* **Bug corregido en la implementación:** se cerraba el `ImageBitmap` antes de leer `width`/`height`, lo que devolvía tiles en cero y desactivaba el terreno.

### [2026-11-30 10:45] - Preparación para Despliegue (Paso 8)
* **Soporte MySQL:** Se modificó `database.py` para soportar `pymysql`. El sistema detecta automáticamente si las variables de entorno `MYSQL_*` están presentes y conmuta de SQLite a MySQL.
* **Carga de Entorno:** `main.py` ahora incluye una función `_load_env()` que lee un archivo `.env` local para facilitar la configuración en Hostinger sin tocar el código.
* **Pruebas de Despliegue:** Se creó `test_deploy_full.py` que verifica el flujo completo de la aplicación (Health check -> Registro -> Login -> Dashboard -> Logout). Todas las pruebas pasaron exitosamente en el entorno local.
* **Dependencias:** Se agregó `pymysql` a `requirements.txt`.
* **Seguridad:** Se implementó `SECRET_KEY` desde entorno con fallback seguro.

### [2026-11-29 15:00] - Base de Datos Local Creada (`database.py`)
* Se implementó el archivo `database.py` que administra SQLite localmente (`prevuelo.db`).
* Se crearon las tablas `users`, `parcels` y `reports_history` con claves foráneas e integridad referencial.
* Se incorporaron métodos para `create_user` (con hash seguro de `werkzeug.security`), `get_user_by_email`, `get_user_by_id` y `verify_user_credentials`.
* Tablas verificadas exitosamente.

### [2026-11-29 15:03] - Pantalla de Login, Rutas y Protección de Rutas
* **Interfaz de Login:** Se diseñó `templates/login.html` con pestañas para alternar entre "Ingresar" y "Registrarse", selectores de perfil (Agrónomo, Piloto, Empresa), alertas de error y validaciones.
* **Integración en `main.py`:**
  - Rutas `/login`, `/register`, `/logout`.
  - Protección de la ruta raíz `/` (redirige a `/login` si no hay sesión).
  - En `templates/index.html` se agregó en la barra de herramientas la píldora identificatoria con nombre de usuario y rol, más botón de salir.
* **Pruebas unitarias de flujo:** Verificadas con el test client de Flask y base de datos local: registro, login, rechazo de credenciales incorrectas y sesiones autenticadas funcionando al 100%.

### [2026-11-29 15:08] - Ajuste Visual de Login: Logo Oficial y Marca
* Se eliminó el texto "SaaS" de la pantalla de login (título, encabezado y pie de página), pasando a la marca limpia **PreVuelo**.
* Se integró el logo oficial `Logo agrícola futurista PreVuelo.png` colocado en `static/logo_prevuelo_futurista.png`, verificado y servido con respuesta HTTP 200.

### [2026-11-29 15:16] - Lógica de Negocio SaaS: Prueba Gratuita de 15 Días
* **Modelo de Datos:**
  - Se agregaron las columnas `subscription_status` (`trial` / `active` / `expired`) y `trial_ends_at` (TIMESTAMP) a la tabla `users` con migración automática.
* **Control de Expiración:**
  - Todo nuevo registro recibe automáticamente un período de prueba de **15 días exactos** (`check_user_access`).
  - Si el período de 15 días expira: el login y el acceso al panel se bloquean automáticamente informando al usuario que debe comunicarse con soporte/ventas para activar su suscripción.
  - Si el período está vigente: se calcula en tiempo real cuántos días de prueba le quedan.
* **Interfaz de Usuario:**
  - En `templates/login.html`: el botón ahora indica *"Comenzar prueba gratis (15 días)"* y se añade un aviso informativo destacando que se trata de un acceso completo por 15 días.
  - En `templates/index.html`: la píldora de usuario en el encabezado ahora muestra una insignia dinámica con los días restantes (ej: `⏳ Prueba (15 d)` o `✓ Plan Activo`).
* **Pruebas Automatizadas:** Verificado el cálculo de 15 días, el bloqueo de usuarios expirados y el despliegue del mensaje en pantalla.

### [2026-11-29 15:22] - Auditoría Completa de UI (Accesibilidad + Anti-patrones)

* **Alcance:** `templates/index.html` (1.738 líneas), `templates/login.html` (355) y las rutas de `main.py` que alimentan la vista. Solo lectura: **no se modificó ninguna plantilla**.
* **Método:** contraste WCAG calculado sobre los valores reales de la paleta (no estimado), inventario de tamaños tipográficos, revisión de estados y verificación de tokens.
* **Resultado:** **4 críticos · 12 mayores · 7 menores.**
* **Críticos detectados:**
  - **C1 — Token improvisation:** 16 hex fuera de `:root`, 12 `style=""` inline y dos paletas duplicadas (`index.html` radio 10/6 vs `login.html` 12/8).
  - **C2 — LCP de 1,24 MB:** los dos logos son byte-idénticos (MD5 `1BD8B9B6…`), 1.244.732 B cada uno, renderizados a 64/72 px y sin `width`/`height`.
  - **C3 — Bordes de controles a 1,37:1:** falla WCAG 1.4.11 (mínimo 3:1).
  - **C4 — Validación silenciosa:** precio ≤ 0, ahorro fuera de 0–100 o velocidad fuera de rango detienen el recálculo sin mensaje ni `aria-invalid`.
* **Mayores destacados:** `h2` de 10,5 px (más chico que el body), `--muted-2` a 4,41:1 en texto de 9,5–11 px, estados de carga/vacío/error fundidos en un mismo overlay, parámetros vacíos en el primer render, login sin `role="alert"` ni `autocomplete`, pestañas sin semántica de tab, targets táctiles < 44 px.
* **Veredicto:** la UI **no** lee como generada por IA (sin gradientes, sin grilla de 3 tarjetas, sin blobs); lo que la vuelve genérica es la deriva de tokens y la ausencia de jerarquía tipográfica.

### [2026-11-29 15:28] - Definición del Tema Estético "Plano de campo"

* **Contexto acordado con el usuario:** audiencia = piloto/operador en campo; decisión principal = *¿aplico hoy o no?* en menos de 5 segundos; dirección elegida = **A, "Plano de campo"**.
* **Género:** modern-minimal (se descarta atmospheric para no caer en el look "dark AI app"). **Macroestructura:** Workbench.
* **Paleta OKLCH medida:** papel `#F4F1E8`, tinta `#161A12` (15,62:1), verde `#1F5C3A` (7,02:1), ocre `#8A5A12` (5,24:1), rojo `#A3331F` (6,10:1). Bordes de control con `--rule-strong #877F6C` (3,52:1) → cierra C3.
* **Tipografía:** **Archivo** (UI) + **IBM Plex Mono** (cifras). Piso de 12 px; se elimina el 9,5–10,5 px.
* **Movimientos de firma:** sello de veredicto rotado −1,2° (único elemento rotado), grilla de plano de 8 px + marcas de registro solo en el mapa, cifras mono con unidad en versalita, reglas en vez de tarjetas, estados rectangulares en vez de píldoras.
* **Cambio estructural:** el veredicto pasa a una **banda a todo el ancho** arriba de todo; el control de viento se mueve dentro de esa banda (es la entrada del veredicto); el ROI deja de ser el número más grande y baja a "costo y ahorro".
* **Rechazado explícitamente:** violeta/índigo, gradientes, glassmorphism, sombras difusas, radios 10–16 px, dark mode por defecto, emoji como icono, píldoras de estado, hero centrado, grilla de 3 tarjetas, eyebrow sobre cada sección.

### [2026-11-29 15:28] - Archivos del Sistema de Diseño Creados (sin tocar producción)

* **`design.md`** (nuevo): contrato completo — contexto, paleta con contraste medido, tipografía, espacio/radio/elevación, 5 movimientos de firma, jerarquía de pantalla, contratos de componente, 8 estados, movimiento, piso de accesibilidad, tokens de canvas y lista de rechazos.
* **`static/tokens.css`** (nuevo): fuente única de verdad. Paleta en OKLCH + hex de canvas (`--map-*`, porque el canvas no parsea `oklch()` de forma confiable), escala tipográfica, espacio 4 pt, radio 0/2 px, easings y capas.
* **`static/theme-preview.html`** (nuevo): espécimen navegable que importa `tokens.css`. Incluye la banda de veredicto con slider de viento funcional (el sello cambia entre APLICAR / PRECAUCIÓN / NO APLICAR), plano SVG del lote con marcas de registro, tabla de ambientes, componentes en sus estados, paleta y escala tipográfica.
* **Verificación ejecutada:** `node --check` sobre el JS → OK; HTML balanceado (parser de Python) → OK; llaves CSS 102/102 → OK; todos los `var(--token)` resuelven salvo `--signal`/`--wash`, que son locales del sello por diseño.
* **No se modificó** `templates/index.html` ni `templates/login.html`. El tema queda en estado **propuesto** hasta la aprobación visual.

### [2026-11-29 15:34] - Credencial de Prueba Local Restablecida

* El usuario `test@prevuelo.com` existía con trial vigente hasta el **14/12/2026**, pero su contraseña (hash `scrypt`) no era recuperable ni estaba documentada en el repo.
* Se restableció la contraseña a **`Prevuelo2026`** usando `generate_password_hash`, el mismo método que `database.create_user`.
* **Verificación:** `database.verify_user_credentials` → OK; `check_user_access` → permitido, 15 días restantes. Prueba HTTP real contra `localhost:8080`: `POST /login` → redirección a `/` → dashboard renderizado con "Agronomo Test" y badge de prueba.
* **Credencial local:** `test@prevuelo.com` / `Prevuelo2026` — **solo para desarrollo, no usar en producción.**
* El usuario `trial15@campo.com` sigue vencido (27/11/2026) y sin contraseña conocida; se deja como está.

### [2026-11-29 15:44] - Aprobación y Aplicación del Tema a `login.html`

* El usuario aprobó la dirección visual del espécimen (*"me encanta el nuevo enfoque, empecemos"*).
* Se crearon `templates/base.html` (shell Jinja: `<head>`, preload de fuentes, favicon SVG inline, links a `fonts.css` / `tokens.css` / `app.css`) y `static/app.css` (capa de componentes reutilizable: botones, banda, sello, KPIs, workbench, marco de mapa con crop marks, tabla, campos, estados, toast, pie, responsive y print).
* `templates/login.html` se reescribió sobre `base.html`: se eliminaron su `:root` duplicado, radios 12/8 y sombras; tabs con `role="tablist"` / `aria-selected`; `autocomplete` en los campos; avisos con `role="alert"` / `role="status"`.
* Decisión C2: en vez de generar un WebP de 128 px, se reemplaza el logo raster de 1,24 MB por un **monograma `PV`** con caja y borde. Los PNG siguen en `static/` solo para el PDF.

### [2026-11-29 15:49] - Aplicación del Tema a `index.html`

* Reescritura completa sobre `base.html`: cabecera de documento (monograma + `LOTE · HA · AMBIENTES` + cuenta/salir), barra de acciones, **banda de veredicto a todo el ancho** con el control de viento dentro, KPIs y workbench de dos columnas (plano/tabla y configuración/variables/costo/detalle).
* Sin `:root` local ni estilos inline: todo viene de `tokens.css` + `app.css` + un bloque `<style>` mínimo y específico de esta pantalla.
* Canvas: colores leídos con `getComputedStyle` de los tokens `--map-*`, porque `oklch()` no es confiable en canvas. Satélite tratado como foto pegada sobre el plano, con velo de papel al 22 %.
* Paleta de ambientes del canvas: seis tintas fijas y oscuras (`#1F5C3A`, `#8A5A12`, `#2C5B66`, `#6B4A2F`, `#55622C`, `#8C3B2A`). Se ignora el color del KML a propósito: el `#00ff00` del archivo de ejemplo es ilegible sobre papel. El nombre del ambiente es la identidad, no el color.
* C4: `p-price` y `p-savings` ahora muestran mensaje inline con `role="alert"`, `.has-error` y `aria-invalid`; el recálculo se detiene sin pisar el control que el usuario está editando.
* Detalle del calculations: se quitó la fila "Ahorro de caldo" duplicada en "Costo y ahorro" (ya existe en "Detalle del cálculo" y en el KPI).
* Tabla móvil: a ≤ 640 px pasa a fichas apiladas con `data-label`, en vez de scroll horizontal interno.

### [2026-11-29 15:56] - Verificación del Tema Aplicado

* **Estructura:** `GET /` y `GET /login` → 200, sin Jinja sin resolver; HTML balanceado, sin IDs duplicados; `lang="es"`; todos los controles con nombre accesible; `node --check` OK en los 3 scripts; llaves CSS balanceadas (tokens 1/1, app 174/174, fonts 4/4, inline 25/25 y 23/23); todos los `var(--*)` resueltos.
* **Layout real en Chrome headless** (iframe con ancho forzado para poder medir 320 px): **0 elementos fuera del viewport** a 320, 390, 640, 768, 1024 y 1440 px; `scrollWidth == clientWidth` en todos los casos. Tabla apilada correcta a 320/390/640; vuelve a columnas a 768+.
* **Estilos calculados:** body `Archivo`, fondo `oklch(0.958 0.012 91.5)`; cifras `IBM Plex Mono`; sello con fondo y borde verde del token. Veredicto inicial `Aplicar`, lote `Lote San Luis - Prescripción VRT Mavic 3M`, 30,87 ha, 2 ambientes.
* **Comportamiento (DOM real, con eventos sintéticos):** precio `0` y ahorro `150` → mensajes *"Ingresá un precio mayor a 0."* y *"Debe estar entre 0 y 100 %."*, `aria-invalid="true"`, ROI congelado en 15,0; al corregir a `120` / `12` → errores limpios y ROI 12,0; viento `9 m/s` → veredicto `No aplicar` y sello de viento `No aplicar`.
* **Nota de sesión:** en esta sesión el modelo no pudo abrir imágenes, así que la comprobación visual se complementó con medición programática; las capturas quedaron en `%TEMP%\opencode\shots2\`. La aprobación visual del tema la dio el usuario sobre el espécimen.
* **Pendiente no bloqueante:** pasar axe automatizado y alinear el PDF al tema (D.10).

### [2026-11-29 16:58] - Cierre de Fase 1, protección de API y conectores "esteroides"

* **Persistencia real:** `_new_state()` ahora reconstruye el último lote desde `parcels` cuando hay usuario autenticado (KML raw incluido); `/api/import_kml` guarda el KML con `database.save_parcel`, vincula `parcel_id` al estado y registra la primera fila de `reports_history`. El mensaje de importación distingue "analizado" de "analizado y guardado" si la BD falla.
* **Historial:** agregado `_record_report_history(state)`; se llama al importar y en cada `/api/report/config`, guardando `parameters_json` + `metrics_json` con el `parcel_id` correcto.
* **Sesión:** login y registro limpian `sid` para forzar un estado nuevo leído desde BD; logout también lo limpia.
* **Seguridad:** `/api/report`, `/api/status`, `/api/import_kml`, `/api/load_default_kml`, `/api/report/config` y `/api/report_pdf` ahora usan `_require_user()` (401 sin sesión, 403 si suscripción vencida). Las rutas de catálogo ya verificaban propiedad por `user_id`.
* **Conectores para KMLEarthPro / visores externos:**
  * `GET /api/catalog` → catálogo liviano con enlaces `self`, `data`, `kml`, `geojson`, `history`.
  * `GET /api/parcels/<id>/data` → KML parseado + parámetros del último historial + informe, sin mutar la sesión.
  * `GET /api/parcels/<id>/kml` → descarga del KML original con MIME `application/vnd.google-earth.kml+xml` (abrir directo en KML Earth Pro).
  * `GET /api/parcels/<id>/geojson` → `FeatureCollection` con zonas ( polígonos), obstáculos y home point (puntos), con `bbox` y metadatos.
* **Conector para Maple (observabilidad):** nuevo `observability.py`. Emite logs JSON estructurados a stdout y, si se configura `OTEL_EXPORTER_OTLP_ENDPOINT` + `OTEL_EXPORTER_OTLP_HEADERS`, envía logs OTLP `/v1/logs` sin dependencias nuevas. Se instrumentaron importación, carga desde catálogo, recálculo y exportaciones. `GET /api/health` queda público para monitoreo.
* **Investigación de repos:** `MapleTechLabs/maple` resultó ser observabilidad OpenTelemetry/ClickHouse (no es SIG); por eso se integró como telemetría, no como visor. `mapconcierge/KMLEarthPro` sí es el visor KML 2.3 3D (Navara/Cesium/MapLibre); por eso se integró vía KML/GeoJSON.
* **Logo del PDF:** `main.py` usa `static/logo-futurista.png` (copia del logo oficial), sin tocar el monograma `PV` de la UI.
* **Verificación:** ejecutada; ver entrada `[2026-11-29 16:59]`.

### [2026-11-29 16:59] - Verificación local real de persistencia y conectores

* **Comandos:** `python -m py_compile main.py database.py observability.py` → OK. Test client de Flask contra `prevuelo.db` real, con la credencial `test@prevuelo.com` / `Prevuelo2026`.
* **Flujo verificado:**
  1. Sin sesión: `/api/report` → **401**, `/api/catalog` → **401**; `/api/health` → **200**.
  2. `POST /login` → 302; `/api/report` autenticado → 200.
  3. `POST /api/import_kml` con `test_mapa.kml` → 200, `parcel_id=3`, mensaje *"analizado y guardado"*; fila nueva en `parcels` (conteo 1 → 2 para el usuario).
  4. `/api/parcels/3/kml` → 200 con MIME KML y contenido `<kml`; `/api/parcels/3/geojson` → 200, `FeatureCollection` con 5 features; `/api/parcels/3/data` → 200 con 30,87 ha; `/api/catalog` → 200 con enlaces.
  5. `POST /api/report/config` con precio 210 → 200; `reports_history` quedó con 2 filas y la última tiene `price_per_hectare=210`.
  6. Cliente nuevo + login → `/api/report` devolvió `parcel_id=3` y `source_file` igual al nombre del lote guardado: **la persistencia sobrevive a una sesión nueva**.
  7. `/api/report_pdf` → 200 y cuerpo `%PDF`.
  8. Usuario registrado aparte → `/api/parcels/3/kml` y `/geojson` → **404**: la propiedad se respeta.
* **Bug detectado y corregido durante la prueba:** `get_parcel_report_history`, `get_user_parcels` y `get_latest_parcel_by_user` ordenaban solo por `created_at`; dos filas creadas en el mismo segundo podían devolver la más vieja. Se agregó `id DESC` como desempate en los tres métodos.
* **Telemetría:** los logs estructurados se imprimieron correctamente (`parcel.imported`, `parcel.data_exported`, `report.recomputed`). No se envió nada a OTLP porque no está configurado `OTEL_EXPORTER_OTLP_ENDPOINT`, que es el comportamiento esperado en local.

### [2026-11-29 17:01] - Verificación visual de `/parcels` en navegador real

* Servidor local temporal en `127.0.0.1:8099`, login real con la credencial de prueba y snapshot autenticado de `/parcels` servido con los CSS/tokens reales.
* Chrome headless (`--headless=new`) con medición programática del DOM a **320, 390, 640, 768 y 1424 px**: `scrollWidth == clientWidth`, **0 elementos fuera del viewport** en todos los anchos, 2 tarjetas de lote renderizadas, título `Mis Lotes · PreVuelo`.
* Capturas guardadas en `%TEMP%\opencode\shots3\`: `parcels-1440.png` y `parcels-320.png`. Los archivos temporales inyectados en `static/` y el servidor se eliminaron al terminar.
* Conclusión: la pantalla de catálogo respeta el tema "Plano de campo" y no introduce overflow; no se modificó su maquetación en este bloque.

### [2026-11-29 17:11] - D.10 cerrado: PDF alineado a "Plano de campo"

* **Fuentes:** se generaron TTF desde los woff2 auto-hospedados en `static/fonts/` (`archivo-400.ttf`, `archivo-600.ttf`, `ibm-plex-mono-400/500/600.ttf`) con `fontTools` + `brotli`. ReportLab registra `Archivo` para UI y `PVMono` para cifras; si falta un TTF cae a Helvetica/Courier sin romper el PDF.
* **Rediseño de `/api/report_pdf`:**
  * Fondo papel `#F4F1E8` en todas las páginas, marcas de registro en las cuatro esquinas, regla y paginación en el pie (`_pdf_page`).
  * Banda de veredicto a todo el ancho con sello rotado −1,2°: `APLICAR` (verde), `PRECAUCIÓN` (ocre) o `NO APLICAR` (rojo), según `recommended.wind_status`.
  * Encabezado tipo "bloque de título" de plano: logo reducido, título en Archivo y metadata en Plex Mono.
  * Tablas con reglas finas, fondos alternos papel/`#FBF9F3`, cifras en mono y alineadas a derecha; sin grillas gruesas.
  * Secciones: *Resumen de operación*, *Configuración ideal de aplicación*, *Detalle por ambiente* y *Parámetros de cálculo*, con aviso legal y crédito de guruweb.com.ar.
  * Se reemplazó `μm` por `micrones` en el PDF porque el glifo no era confiable en el subset embebido.
* **Verificación:** `python -m py_compile main.py database.py observability.py` → OK. Test client autenticado + PyMuPDF: PDF de 2 páginas, texto con todas las secciones, fuentes embebidas `ArchivoSemiBold` e `IBMPlexMono`, fondo medido `(244, 240, 232)`. Render: `%TEMP%\opencode\pdf\pagina1.png`.
* **Nota:** el callback de página se pasa en `doc.build(..., onFirstPage=..., onLaterPages=...)`; pasarlo en el constructor de `SimpleDocTemplate` no surte efecto en esta versión de ReportLab.

### [2026-11-30 11:10] - Etapa 3 cerrada: Visor 3D con Cesium.js

* **Librería:** Cesium.js 1.119 por CDN (`Widgets/widgets.css` + `Cesium.js`) cargada solo en `templates/index.html`.
* **Cómo se evita depender de Cesium ion:** sin token se crea el `Viewer` con `baseLayer: false` y se agrega una capa `OpenStreetMapImageryProvider`; el globo usa terreno elipsoide. Con `CESIUM_ION_TOKEN` (variable de entorno opcional, inyectada a `window.CESIUM_ION_TOKEN`) se usa el token de ion y `createWorldTerrainAsync()` para el **relieve real del terreno**.
* **Render 3D (`render3D`):**
  * Zonas: polígonos georreferenciados con `gps_coordinates`, material con tinte del ambiente, contorno y `extrudedHeight` de 2,2 m para dar volumen.
  * Obstáculos: cilindros con `radius` y `height` reales del KML (árboles/postes), con tinte rojo de obstáculo.
  * Home point: cono verde en las coordenadas `gps` del punto base.
  * Cámara: `camera.flyTo` al centro de `gps_bounds`, altura proporcional al lote y `pitch` de −38° para perspectiva 3D.
* **Alternancia 2D/3D:** nuevo `select#view-select` en `.map-tools`. `setViewMode()` oculta/muestra el `#cesium-container`, oculta el canvas 2D cuando corresponde y llama `cesiumViewer.resize()` + `render3D()`. Si Cesium no cargó (sin conexión), muestra un aviso y vuelve a 2D.
* **Estética:** el globo arranca con `globe.baseColor` = papel del tema; se oculta el contenedor de créditos de Cesium para no romper la composición.
* **Verificación en Chrome headless (CDP remoto, 1400×1000):**
  * Login real → dashboard renderizado → toggle a 3D: `Cesium.js` cargado, canvas 3D creado (694×414), **5 entidades** (2 zonas + 2 obstáculos + home) y `imageryLayers = 1`.
  * **94 tiles de OpenStreetMap solicitados, 94 OK, 0 fallos.**
  * Vuelta a 2D: `#cesium-container` oculto y canvas 2D visible.
  * **0 errores de consola / excepciones.**
  * Responsive con los controles nuevos: `scrollWidth == clientWidth` y **0 elementos fuera del viewport** a 320/390/640/768/1024/1440 px.
* **Capturas:** `shots_3d/index_2d.png` e `index_3d.png` (temporales, vistas durante la verificación).
* **Limitación conocida:** sin `CESIUM_ION_TOKEN` el terreno es elipsoide (plano); el relieve real requiere el token. La arquitectura ya queda lista para activarlo sin cambios de código.

### [2026-11-30 11:35] - Dashboard de Campaña (Inicio Etapa 4)

* **Persistencia:** Se añadió `hectares`, `total_liters`, `cost_savings_usd`, `application_time_hours` a la tabla `reports_history` (SQLite y MySQL) para permitir consultas agregadas rápidas.
* **API:** Se creó `/api/stats` y `database.get_user_aggregated_stats` que utiliza `SUM()` SQL para calcular totales acumulados.
* **UI:** Se creó `templates/dashboard.html` con tarjetas resumen de métricas globales y se añadieron enlaces de navegación en `index.html` y `parcels.html`.
* **Verificación:** Se confirmó que el guardado de historial (`_record_report_history`) ahora completa correctamente las nuevas columnas métricas.

### [2026-11-30 12:45] - Mejoras Visual 3D: Relieve Real y Obstáculos

* **Relieve del terreno:** Se incorporó soporte para `CESIUM_ION_TOKEN` (variable de entorno opcional). Sin token, el globo usa elipsoide plano; con token, se activa `createWorldTerrainAsync()` para relieve real (sierras, montañas). El token se inyecta en `main.py` vía `window.CESIUM_ION_TOKEN` en el template.
* **Colores del terreno:** `globe.baseColor` y `backgroundColor` alineados al papel cálido del tema (`#F4F1E8` / `#F8F4EB`).
* **Ocultación de créditos:** `.cesium-widget-credits` y `.cesium-credit-logoContainer` con `display:none !important` para no romper la composición visual.
* **Capa OSM:** `OpenStreetMapImageryProvider` con `credit` vacío para evitar watermark visible.
* **Obstáculos 3D:** Cilindros con `heightReference: RELATIVE_TO_GROUND` y posición base en z=0, para que se apoyen correctamente sobre el relieve. Se quitó el offset `height/2` que los hacía flotar. Se agregó `slices: 12` para cilindros más definidos.
* **Canvas 2D oculto en 3D:** `canvas-map.style.display = 'none'` al entrar en 3D y `''` al volver a 2D, para evitar que los obstáculos del canvas 2D se dibujen sobre el globo 3D.
* **Nota sobre georreferenciación:** Las coordenadas GPS de los obstáculos provienen del KML (sin elevación). En zonas con relieve pronunciado, los cilindros pueden no coincidir exactamente con la posición real del árbol/poste en el terreno 3D. Es una limitación de los datos, no del código.

---

## ⏭️ Próxima Acción Inmediata al Retomar

1. En Easypanel, completar la implementación final con `ADMIN_EMAIL` / `ADMIN_PASSWORD` en **Entorno** y verificar `/parcels` y el botón **Eliminar** en `/admin`.
2. *(Opcional)* Redirigir `www.prevuelodrone.com` -> `prevuelodrone.com` en Easypanel.
3. Iniciar **Paso 16 (Etapa 4)**: Sistema de roles (`Administrador`, `Agrónomo`, `Piloto`) y compartición de misiones entre usuarios dentro de una organización/empresa.

> **Si se corta acá:** La app está desplegada en producción en `https://prevuelodrone.com` sobre Hostinger VPS + Easypanel con volumen persistente `/app/data`, visor 3D con DEM propio + volúmenes por ambiente, catálogo `/parcels`, dashboard `/dashboard`, exportación KML/GeoJSON/PDF y backoffice `/admin` con bootstrap por env y eliminación de usuarios.

### [2026-12-21] - Video 3: "El que calcula a ojo vs. El que usa datos" (pixel art, sin sonido)

* **Proyecto:** `/home/lucio/datos/Drone/videos/guion3_calculador_insumos/`
* **Guion:** `guion3` — Gonzalo (improvisado, caldo "a ojo") vs. Santi (planificado, volumen exacto con PreVuelo). CTA: "Calculá tu caldo exacto en prevuelodrone.com".
* **Estética:** Pixel art retro 16 bits conforme a `PROMPT-MAESTRO` (paleta de 8 colores: #17366F #203F7D #80CFC3 #B6E5D5 #5BA66B #83C64E #F28B00 #F5E9C9). Paneles azul marino, texto blanco ExtraBold mayúsculas, línea naranja, tipografía pixel secundaria. Assets generados con PIL (sin imágenes externas), escalado nearest-neighbor.
* **Técnico:** HyperFrames (index.html + styles.css + GSAP), 1080×1920, 30fps, 60s, vertical 9:16.
* **Render:** `prevuelo_guion3_calculo_insumos.mp4` — h264, 1080×1920, 30fps, 60.0s, **único stream de video (sin audio)**. Sin audio de ningún tipo, sin subtítulos, sin locución en off (sección AUDIO de PROMPT-MAESTRO). Narrativa 100% por texto en pantalla (paneles de juego).
* **Snapshots:** 6 frames en `snapshots/frame-{0,15,30,45,55,60}s.png`.
* **Verificación:** ffprobe confirma 1 stream video, 0 streams audio.

> **Si se corta acá:** El video 3 está renderizado y verificado en `/home/lucio/datos/Drone/videos/guion3_calculador_insumos/prevuelo_guion3_calculo_insumos.mp4`. Siguiente: revisar snapshots y, si corresponde, publicar en Reels/TikTok.
