# Guion 3 — "Me Quedé Corto de Caldo" (Cálculo de insumos por ambiente)

Formato igual al Guion 1: 60 s, 9:16, 9 escenas, diálogo en voseo, sellos de veredicto, cierre con CTA.
Cifras = **valores de ejemplo** (lote de 30 ha, 2 ambientes: 15 ha a 16 L/ha y 15 ha a 24 L/ha, según el ejemplo del README).

Personajes: **Gonzalo** (el improvisado, camisa arremangada, apurado) y **Santi** (el planificado, tablet en mano). Reutilizar el estilo de personajes y la paleta de `guion1_viento`.

---

## Escenas

### S01 · Hook (0–5 s)
- **Pantalla:** título "¿Cuánto caldo preparás?" + dos tanques: uno lleno "a ojo", otro con marca exacta. Sello: **¿SOBRA O FALTA?**
- **Texto/voz:** «¿Cargás a ojo o sabés cuánto caldo necesita el lote? Dos aplicadores, 30 hectáreas.»

### S02 · Gonzalo improvisa (5–13 s)
- **Pantalla:** Gonzalo mezclando producto en el tanque, sin mirar nada.
- **Gonzalo:** «Con 500 litros alcanza, lo hago siempre así. A ojo no falla.»
- **Sub:** «Total, si sobra lo tiro…»

### S03 · Santi propone (13–20 s)
- **Pantalla:** Santi con la tablet, KML cargado en PreVuelo.
- **Santi:** «Pará, Gonzalo. Cargá el KML y vemos cuánto caldo necesita cada ambiente.»
- **Sub:** Volumen total por ambiente, antes de abrir un bidón.

### S04 · El lote se parte en ambientes (20–28 s)
- **Pantalla:** mapa del lote con 2 ambientes de colores. Tabla:
  - Ambiente 1 · 15 ha · 16 L/ha → **240 L**
  - Ambiente 2 · 15 ha · 24 L/ha → **360 L**
- **Título:** «Cada ambiente, su dosis»

### S05 · El golpe: la cuenta real (28–37 s)
- **Pantalla:** barra de caldo. Gonzalo: 500 L → sello rojo **FALTAN 100 L**. PreVuelo: **Caldo total 600 L**.
- **Gonzalo (en el campo, mirando el tanque vacío):** «¿Y ahora? Me quedé corto a media pasada… y con el dron parado.»
- **Texto:** «Sin cálculo: te falta producto o tirás plata.»

### S06 · Mismo cálculo, sin sorpresas (37–44.5 s)
- **Pantalla:** Santi carga 600 L. Sello verde **CALDO EXACTO**. Se ve también: recargas estimadas y dosis promedio 20 L/ha.
- **Santi:** «600 litros, ni uno más ni uno menos. Y ya sé cuántas recargas necesito.»
- **Nota:** Fórmula real PreVuelo: caldo total = Σ (ha de cada ambiente × su dosis).

### S07 · Demo en la app (44.5–50 s)
- **Pantalla:** captura de la Mesa de trabajo: tabla de ambientes, KPIs (caldo total, ahorro de caldo, costo).
- **Título:** «Del KML al volumen exacto en segundos»

### S08 · Remate (50–54.5 s)
- **Pantalla:** texto grande.
- **Headline:** «Tu mejor herramienta no es el tanque más grande.<br>Es saber cuánto cargar.»

### S09 · CTA (54.5–60 s)
- **Sello:** **15 DÍAS GRATIS** · Sin tarjeta
- **Texto:** «Calculá el caldo exacto en prevuelodrone.com»

---

## Sonido (reusar `make_audio.py` del guion 1)
- Mismos pads/beat 120 BPM, **sin viento**: reemplazar la cama de viento por ambiente de campo suave.
- Sellos: golpe fuerte en **FALTAN 100 L** (≈ S05, 29 s) y en **CALDO EXACTO** (≈ S06, 38 s); sello final en 55 s.
- SFX nuevos: chorro de líquido llenando el tanque (S02), "tick" de contador al sumar los ambientes (S04).

## Notas de producción
- Carpeta de trabajo: copiar `videos/guion1_viento` a `videos/guion3_caldo`; no pisar el mp4 del 1.
- Pendiente de assets: personajes Gonzalo y Santi, dos tanques, captura de la tabla de ambientes.
