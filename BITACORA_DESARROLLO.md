# 📋 Bitácora de Desarrollo: Prevuelo SaaS

Este documento registra en tiempo real el progreso de desarrollo, las decisiones técnicas y el estado exacto del proyecto. Si el trabajo se interrumpe (corte de luz, reinicio, cambio de sesión), este archivo indica con total claridad **dónde quedamos y qué es lo siguiente por hacer**.

---

## 📌 Estado Actual del Proyecto
* **Fase:** Etapa 1 implementada (autenticación, BD local y login). **Etapa 1.5 cerrada:** tema *"Plano de campo"* aprobado y aplicado a las dos plantillas de producción. Siguiente: Etapa 2 (catálogo de lotes / historial de reportes) y D.10 (PDF).
* **Fecha de inicio:** 2026-11-29
* **Última actualización:** 2026-11-29 15:56
* **Entorno actual:** Localhost (`http://localhost:8080`). Verificaciones adicionales en instancia temporal `127.0.0.1:8099`.
* **Motor de BD actual:** SQLite local (`prevuelo.db`) con abstracción para fácil migración a MySQL / MariaDB (Hostinger).
* **Sistema de diseño:** `design.md` (estado **aplicado**) + `static/tokens.css` + `static/fonts.css` + `static/fonts/` + `static/app.css` + `templates/base.html`. `static/theme-preview.html` queda como espécimen de referencia.
* **Críticos de auditoría:** C1, C2, C3 y C4 cerrados. Mayores de UI corregidos en el alcance de las dos plantillas.
* **Regla de trabajo:** todo se prueba primero en local; nada se da por hecho sin verificación visual y de accesibilidad. Ver detalle en la entrada `[2026-11-29 15:56]`.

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
- [ ] **D.10** Alinear el PDF (`main.py`, `/api/report_pdf`, líneas ~629–812) al tema: hoy conserva su paleta verde/beige propia. No bloquea la UI.

- [ ] **Paso 7:** Persistencia de lotes KML por usuario en la tabla `parcels` (para que cada usuario guarde sus propios campos).
- [ ] **Paso 8:** Preparación para despliegue en Hostinger (configuración de variables de entorno para MySQL de Hostinger).

---

## 📝 Registro de Avances y Decisiones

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

---

## ⏭️ Próxima Acción Inmediata al Retomar

1. Revisar visualmente `http://localhost:8080/` y `/login` con la credencial local (`test@prevuelo.com` / `Prevuelo2026`). El tema ya está aplicado; solo falta el visto bueno final del usuario en producción.
2. Si hay que continuar con la reestructuración SaaS, retomar el **Paso 7**: persistencia de lotes KML por usuario en `parcels` y pantalla de catálogo/historial, reutilizando `base.html` + `app.css` para no duplicar estilos.
3. En paralelo, **D.10**: alinear `/api/report_pdf` (`main.py`, ~629–812) a "Plano de campo"; hoy usa su propia paleta verde/beige.
4. Despliegue en Hostinger (Paso 8) recién después de cerrar catálogo de lotes y PDF.

> **Si se corta acá:** el tema está aplicado y verificado en las dos plantillas; `design.md` refleja el estado real. La base para pantallas nuevas ya existe (`base.html` + `app.css`). Lo único que queda de la Etapa 1.5 es el PDF (D.10) y el refinamiento con axe.
