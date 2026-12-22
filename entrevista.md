# Guía de Entrevista y Demo — Ing. Sol Bravo

**Fecha y hora:** Miércoles · 14:00 hs  
**Contacto:** Ing. Sol Bravo (`@ing.solbravo`)  
**Perfil:**
* Ingeniera Agrónoma
* Experiencia operativa en drones agrícolas (`@js.pulverizaciones`)
* Líder de I+D en `@tekron_dji_drones`
* Conectada al ecosistema AgTech / drones (`droning.es`, `hectia.app`)

---

## 1. Por qué este contacto es clave

* **Doble mirada (campo + I+D):** entiende tanto el trabajo diario del piloto/agrónomo en el lote como el lado técnico de equipos DJI (Mavic 3M, DJI Terra, Agras).
* **Efecto multiplicador:** si la herramienta le aporta valor real, no es solo una usuaria: puede convertirse en evaluadora técnica de lujo o puerta de entrada a flotas y compradores de drones.
* **Regla de oro:** no vender humo. Como es Líder de I+D, si algún cálculo hoy es una estimación rápida, decirlo abiertamente (*"hoy está calibrado así como base; ¿cómo lo manejan ustedes en campo?"*). Eso la vuelve aliada y co-diseñadora.

---

## 2. Guion de la reunión (20–30 min)

### Bloque 1 — Escuchar antes de mostrar (10 min)
Preguntas para entender su flujo real y detectar dolores:
1. *"Hoy, cuando les llega un KML de prescripción o un lote nuevo para pulverizar con DJI Agras, ¿cómo calculan el caldo total, las baterías, las recargas y el presupuesto antes de salir?"*
2. *"¿Qué herramientas usan en esa previa (DJI Terra, QGIS, Excel, planillas propias)?"*
3. *"¿Qué es lo que más tiempo les hace perder o más errores genera antes de llegar al campo?"*
4. *"¿Qué dato o documento les pide el productor antes de aprobar un trabajo?"*

### Bloque 2 — Demo en vivo en `https://prevuelodrone.com` (5–7 min)
1. **Veredicto rápido en 5 segundos:** mostrar la banda superior (*Aplicar / Precaución / No aplicar*) moviendo **viento** y **diámetro de gota**.
2. **Dosis variable por ambiente:** mostrar cómo suma cada ambiente con su propia dosis y calcula costo + ahorro + ROI.
3. **Visor 3D con relieve real:** cargar un lote con pendiente (ej. `Lote_Prueba_3D_Cordoba.kml`), cambiar a **Vista 3D (Globo)** y mostrar los volúmenes por ambiente y obstáculos sobre el terreno.
4. **Entregable comercial (PDF):** descargar el informe PDF en un clic (*"esto es lo que le mandás por WhatsApp al cliente antes de mover la camioneta"*).
5. **Prueba con archivo real:** *"¿Tenés un KML tuyo de DJI Terra o QGIS a mano? Si querés lo subimos ahora y vemos qué tira en vivo."*

### Bloque 3 — Cierre estratégico (5 min)
* **Objetivo principal:** feedback de I+D y prueba real en campo, no forzar la venta de una suscripción individual en la primera llamada.
* Preguntas de cierre:
  * *"¿Qué cálculo técnico, modelo de equipo o formato de archivo le falta hoy para que un piloto o cliente de Tekron lo use todos los días antes de volar?"*
  * *"Si te dejo una cuenta activa para vos y tu equipo esta semana, ¿la podés probar con un lote real y en unos días me pasás tu devolución?"*

---

## 3. Preguntas probables y respuestas exactas

### A. KML y formatos
* **¿Qué archivos acepta? ¿Lee KML de DJI Terra / QGIS / Mavic 3M / Shapefile?**
  * **Respuesta:** Hoy importa `.kml` y `.xml` (hasta 15 MB) con polígonos en WGS84, puntos de obstáculos y *Home Point*. Si el KML tiene varios ambientes, lee la dosis de cada uno (`target_dose_l_ha`, `dosis`, `rate`, `dose`) y si no trae dosis declarada usa **15 L/ha** por defecto.
  * **Honestidad / Roadmap:** Todavía **no** importa Shapefile (`.shp`/`.zip`) ni `.kmz` directo. *(Si lo pide, anotar prioridad).*
* **¿Calcula dosis única o dosis variable?**
  * **Respuesta:** Dosis variable real por ambiente (`Σ ha de cada ambiente × su dosis`), más promedio ponderado y tabla detallada.

### B. Modelos de dron DJI Agras, tanque, baterías y caudal
* **¿Para qué modelo de dron está pensado (T25, T40, T50, T100)?**
  * **Respuesta:** Hoy el motor usa referencias base de **tanque de 40 L**, **12 minutos efectivos por batería** y alerta si el caudal requerido supera **24 L/min**. Ancho de faja (4 a 14 m), velocidad (0,5 a 20 m/s) y diámetro de gota (100 a 600 µm) son ajustables en pantalla.
  * **Cómo abrir diálogo:** *"Quiero validar con ustedes si conviene agregar un selector de modelo de dron para que cambien solos tanque, caudal máximo y autonomía."*
* **¿Las baterías y tiempos incluyen ida/vuelta al Home Point o giros en cabecera?**
  * **Respuesta honesta:** No simula ruta de vuelo ni trayectos muertos. Estima la distancia de pasadas (`ceil(lado corto / faja) × lado largo`) sobre la velocidad configurada, y divide por 12 min/batería y 40 L/recarga. Es una **estimación rápida pre-aplicación** para logística y cotización.

### C. Viento, gota y deriva
* **¿Cómo calcula la deriva y el semáforo de viento?**
  * **Respuesta:** Cruza la velocidad del viento (`m/s`) con el **diámetro de gota (`µm`)**. Semáforo: `≤ 4 m/s` Óptimo, `≤ 6` Aceptable, `≤ 8` Precaución, `> 8 m/s` No aplicar. Ajusta la deriva estimada (acotada entre 5 % y 35 %), la altura recomendada (`2,0` a `3,5 m`) y la velocidad sugerida.
  * **Honestidad / Roadmap:** Todavía **no** cruza temperatura, humedad relativa (Delta T) ni dirección del viento.
* **¿En qué se diferencia de DJI Terra o del control de DJI Agras?**
  * **Respuesta:** No compite con la planificación de vuelo del control ni con el mapeo de DJI Terra: los complementa. PreVuelo resuelve en 10 segundos la **preventa, costos, ahorro de caldo, logística de campo y PDF comercial** para el productor desde cualquier celular o PC.

### D. Visor 3D y relieve
* **¿El 3D usa elevación real? ¿Corrige hectáreas o baterías por pendiente?**
  * **Respuesta:** Usa relieve real de terreno (AWS Terrain Tiles SRTM/GMTED/NED, o Cesium ion opcional), dibuja los ambientes como prismas sobre la pendiente y apoya los obstáculos en el terreno. **Aclaración honesta:** el 3D sirve para inspeccionar relieve y obstáculos antes de ir al lote, pero los cálculos de área y tiempo siguen siendo sobre proyección plana 2D (no corrigen superficie inclinada ni consumo extra en sierra/montaña).

### E. Privacidad, exportación y trabajo en equipo
* **¿Los KML quedan privados?**
  * **Respuesta:** Sí, cada cuenta tiene su catálogo aislado; ningún otro usuario puede ver ni descargar tus lotes.
* **¿Cómo se comparte con el productor o piloto?**
  * **Respuesta:** Con el **PDF** descargable en un clic (veredicto, KPIs, configuración recomendada y detalle por ambiente), o exportando **KML** / **GeoJSON**.
* **¿Se puede trabajar en equipo (agrónomo + piloto + empresa)?**
  * **Respuesta honesta:** Hoy cada cuenta es individual. El sistema de roles y compartición dentro de un equipo/empresa es el próximo bloque en nuestra hoja de ruta.

---

## 4. Panorama competitivo en Argentina (clave: no decir "somos los únicos")

Sol sigue a `hectia.app` en Instagram y conoce el mercado local. Conviene ir con el mapa claro:

* **Hectia (`hectia.app` / `hectia.com.ar`):** app argentina de gestión para contratistas (mezclas/caldos por tanque, logs post-vuelo DJI Agras, cuentas por cobrar, mantenimiento de drones, clima/Delta T, PDF y modo offline).
* **Criollo Drones (INTA Hilario Ascasubi):** app gratuita del INTA enfocada en regulación del dron, compatibilidad de caldos, caudal y meteorología.
* **DJI Terra / DJI SmartFarm / AvanSys / Xarvio:** fotogrametría, índices NDVI/malezas, generación de prescripciones y ejecución del vuelo.

### Dónde se diferencia PreVuelo
* **Lectura directa del KML con dosis variable:** subís el mapa y desglosa en segundos hectáreas, caldo, costo y ahorro **ambiente por ambiente**, sin cargar clientes ni stock de productos.
* **Visor 2D + 3D con relieve real en el navegador:** inspección visual de pendientes, volúmenes por ambiente y obstáculos sobre terreno real desde cualquier celular o PC, sin instalar app móvil.
* **Preventa en 10 segundos:** veredicto rápido (*Aplicar / Precaución / No aplicar*) moviendo viento/gota + PDF comercial listo para mandar por WhatsApp al productor.

### Pregunta recomendada para abrir ese tema
> *"Sé que en Argentina usan herramientas como Criollo del INTA para calibrar o Hectia para llevar la gestión del contratista y los logs. Ustedes en el día a día qué usan, y cuando les mandan un KML para cotizar y ver el lote rápido antes de salir, ¿qué les sigue resultando incómodo o lento?"*

---

## 5. Alianza comercial / Partner (solo si ves entusiasmo)

* **No proponer sociedad (ni 50/50 del negocio) en la primera reunión:** vos asumís 100 % de servidor, dominio, desarrollo, soporte y comisiones de cobro.
* **No abrir la llamada hablando de dinero:** primero escuchar y validar que el producto le sirve.
* **Esquemas sanos si surge interés con `@tekron_dji_drones`:**
  * **Comisión de Partner (25–30 % recurrente):** por cada cliente referido que pague con su código/link, mientras siga activo *(o 50 % del primer pago + 20–25 % en renovaciones)*.
  * **Gancho para compradores de drones:** Tekron regala **30 o 60 días de PreVuelo incluidos** con cada DJI Agras / Mavic 3M vendido; si el cliente renueva, Tekron cobra comisión.
  * **Canje I+D:** cuenta ilimitada sin costo para su equipo a cambio de feedback continuo y caso de éxito.
* **Frase para dejar la puerta abierta sin cerrar números en frío:**
  > *"Si ven que a los clientes de Tekron les suma, podemos armar un acuerdo de partner: ustedes les dan un beneficio con su código y cobran comisión por las suscripciones que traigan. Primero probala tranquila en campo esta semana; si te convence, nos sentamos y vemos los números."*

---

## 6. Checklist previo (Miércoles 13:30 hs)

- [ ] Entrar a `https://prevuelodrone.com` con una **cuenta de operador común** (no usar la cuenta admin ni mostrar `/admin` al compartir pantalla).
- [ ] Tener listos en el escritorio `test_mapa.kml` (lote plano con prescripción) y `Lote_Prueba_3D_Cordoba.kml` (lote en Traslasierra para lucir el 3D).
- [ ] Probar 10 min antes: subir KML → cambiar viento → pasar a 3D → descargar PDF.
- [ ] Tener listo un acceso de prueba (o el flujo de registro de 15 días) para dejárselo activo si quiere probarlo.

---

## 7. Notas post-reunión (para completar después de la llamada)

* **Herramientas que usan hoy en Tekron / JS Pulverizaciones:**
* **Mayor dolor en la previa de una pulverización:**
* **Modelos de dron / formatos de archivo que usan:**
* **Qué le gustó más de PreVuelo:**
* **Qué falta o cambiaría (prioridad I+D):**
* **Próximo paso acordado y fecha:**
