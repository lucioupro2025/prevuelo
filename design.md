# Sistema de diseño — PreVuelo

> **Estado:** **aplicado** a `login.html` e `index.html` el 2026-11-29, tras aprobación visual del espécimen.
> **Fecha:** 2026-11-29
>
> Cambios posteriores a la propuesta inicial: el logo raster de 1,24 MB se reemplazó por un monograma `PV` en la UI (el PNG queda solo para el PDF); el satélite se trata como foto pegada sobre el plano con un velo de papel al 22 %; la paleta de ambientes del canvas ignora el color del KML y usa seis tintas fijas, legibles sobre papel.

---

## 1. Contexto

| | |
|---|---|
| **Audiencia** | Piloto / operador de dron agrícola, de pie en el lote, con guantes, muchas veces al sol |
| **Decisión que resuelve** | *¿Aplico hoy o no?* en menos de 5 segundos |
| **Segunda decisión** | *¿Cómo configuro la máquina?* |
| **Tercera** | *¿Cuánto cuesta y cuánto ahorro?* |
| **Tono** | Técnico-utilitario. Instrumento de campo, no producto SaaS |
| **Género** | modern-minimal (no atmospheric) |
| **Macroestructura** | Workbench — banda de veredicto + mapa + configuración |

El entregable real del producto es un **PDF**. La pantalla debe parecer el mismo objeto que el papel que el piloto le deja al productor: un plano de aplicación.

---

## 2. Paleta

Todos los valores están en OKLCH; el hex es el equivalente medido y se usa solo en el canvas.

| Token | OKLCH | Hex | Contraste sobre papel | Uso |
|---|---|---|---|---|
| `--paper` | `95.8% 0.012 91.5` | `#F4F1E8` | — | Fondo base |
| `--paper-raised` | `98.2% 0.008 91.5` | `#FBF9F3` | 1.07:1 | Campos, sello, superficies elevadas |
| `--paper-sunken` | `91.9% 0.019 90.5` | `#E9E4D6` | 1.12:1 | Marco del mapa, cabecera de tabla |
| `--ink` | `21.1% 0.016 129.4` | `#161A12` | **15.62:1** | Texto principal, bordes fuertes |
| `--ink-2` | `47.0% 0.026 130.3` | `#565E4F` | **5.98:1** | Texto secundario |
| `--ink-3` | `52.3% 0.026 129.0` | `#656D5D` | **4.77:1** | Meta de 12 px, labels |
| `--rule` | `85.5% 0.023 89.8` | `#D5CFBF` | 1.38:1 | Hairline decorativa, filas |
| `--rule-strong` | `59.8% 0.029 87.9` | `#877F6C` | **3.52:1** | Borde de controles (WCAG 1.4.11) |
| `--green` | `42.6% 0.085 155.5` | `#1F5C3A` | **7.02:1** | Acento único: aplicar / ok |
| `--green-deep` | `35.1% 0.068 155.5` | `#17452B` | 9.67:1 | Texto sobre wash verde |
| `--green-wash` | `93.7% 0.015 145.5` | `#E4EDE4` | 1.06:1 | Fondo de sello "aplicar" |
| `--ochre` | `50.9% 0.103 70.8` | `#8A5A12` | **5.24:1** | Precaución |
| `--ochre-wash` | `93.2% 0.031 81.8` | `#F3E7D2` | 1.08:1 | Fondo de sello "precaución" |
| `--red` | `48.5% 0.151 32.4` | `#A3331F` | **6.10:1** | No aplicar, obstáculos |
| `--red-wash` | `92.3% 0.021 36.0` | `#F3E1DC` | 1.12:1 | Fondo de sello "no aplicar" |

**Regla:** un solo acento cromático por pantalla. El verde es el acento; ocre y rojo son **estados**, no decoración. Nunca los tres a la vez en el mismo bloque.

**Prohibido en la paleta:** violeta, índigo, cian, cualquier gradiente de color, `#000`, `#fff`.

---

## 3. Tipografía

| Rol | Familia | Pesos | Uso |
|---|---|---|---|
| UI / display | **Archivo** | 400 · 500 · 600 · 700 | Todo el texto, títulos, sellos |
| Cifras | **IBM Plex Mono** | 400 · 500 · 600 | Números, unidades, códigos, telemetría |

Dos familias, sin excepción. Auto-hospedadas en `static/fonts/` (woff2, subset latin) — no Google Fonts en producción.

### Escala

| Token | Tamaño | Interlínea | Tracking | Uso |
|---|---|---|---|---|
| `--text-verdict` | `clamp(2rem, 3.2vw, 2.75rem)` | 1.0 | +0.02em | Palabra del sello |
| `--text-display` | `2.5rem` (40) | 1.05 | −0.01em | Cifra principal de un bloque |
| `--text-h2` | `1.5rem` (24) | 1.2 | −0.01em | Título de bloque |
| `--text-h3` | `1.125rem` (18) | 1.3 | 0 | Subtítulo |
| `--text-body` | `0.9375rem` (15) | 1.55 | 0 | Texto |
| `--text-label` | `0.8125rem` (13) | 1.2 | +0.09em, mayúsculas | Labels de campo y de métrica |
| `--text-meta` | `0.75rem` (12) | 1.45 | 0 | Meta, ayudas |
| `--text-micro` | `0.6875rem` (11) | 1.2 | +0.1em, mayúsculas | Solo unidades y códigos |

**Piso duro:** 12 px para cualquier texto que el usuario deba leer. 11 px existe solo para la unidad al lado de una cifra grande. Se elimina el 9,5–10,5 px.

### Cifras

Siempre `font-family: var(--font-mono)` + `font-variant-numeric: tabular-nums`. La unidad va en `--text-micro`, mayúsculas, `--ink-3`, separada por 4 px y alineada al baseline inferior — nunca dentro del número.

```
30,87  HA
617,2  L
6.174  USD
```

---

## 4. Espacio, radio, elevación

- **Escala 4 pt:** `4 · 8 · 12 · 16 · 20 · 24 · 32 · 48 · 64`.
- **Radio:** `0` en todo. Excepción única: `2px` en el borde del sello. Se eliminan los 10/12 px.
- **Elevación:** no hay sombras. La jerarquía se construye con tono de papel (`paper` → `raised` → `sunken`) y con reglas.
- **Reglas:** 1 px `--rule` entre filas y bloques; 2 px `--ink` solo bajo la banda de veredicto y sobre la cabecera de tabla.

---

## 5. Movimientos de firma

1. **Sello de veredicto.** Bloque con borde de 2 px, mayúsculas Archivo 700, rotado **−1,2°**. Es el único elemento rotado de toda la app. Tres estados: `APLICAR` (verde), `PRECAUCIÓN` (ocre), `NO APLICAR` (rojo).
2. **Grilla de plano.** Retícula de 8 px al 3,5% de tinta sobre el papel, y **marcas de registro** (crop marks) solo en el marco del mapa — no en cada tarjeta, porque ahí sería decoración.
3. **Cifras mono con unidad en versalita.** Ver §3.
4. **Reglas en vez de tarjetas.** Solo dos objetos tienen borde: el sello y el marco del mapa. Todo lo demás se separa con una hairline y espacio. Esto elimina de raíz el look de grilla de tarjetas.
5. **Estados como sello, no píldora.** Rectángulo de 1 px, mayúsculas 11 px, tracking +0,1em, sin `border-radius`. Aplica a viento, trial, plan activo y ambientes.

**Detalle de cabecera:** el nombre del lote se presenta como **código de documento** (`LOTE_ENTRENAMIENTO · 30,87 HA · 2 AMBIENTES`) en Plex Mono 12 px, debajo del wordmark. Es lo que hace que la pantalla se lea como plano y no como dashboard.

---

## 6. Jerarquía de la pantalla

```
┌──────────────────────────────────────────────────────────────┐
│ PREVUELO            LOTE_ENTRENAMIENTO · 30,87 HA · 2 AMB.   │
├──────────────────────────────────────────────────────────────┤
│  ┌─────────────┐   VIENTO  ──────●──────   30,87   617,2   │
│  │  APLICAR    │   4 M/S · ÓPTIMO          HA      L       │
│  │ viento·deriva│                                           │
│  └─────────────┘                             6.174 USD      │
├──────────────────────────────────────────────────────────────┤
│  MAPA + AMBIENTES              CONFIGURACIÓN + DETALLE       │
└──────────────────────────────────────────────────────────────┘
```

Cambio estructural respecto de hoy:

- El **veredicto pasa a ser una banda a todo el ancho**, arriba de todo. No es una tarjeta lateral: es la respuesta.
- El **control de viento vive dentro de esa banda**, porque es la entrada del veredicto. Hoy está enterrado al final de la columna derecha, lejos de su consecuencia.
- El **ROI deja de ser el número más grande**. Baja a "costo y ahorro", después de la configuración.
- En móvil el orden es: sello → viento → cifras → mapa → configuración → costo.

---

## 7. Contratos de componente

| Componente | Especificación |
|---|---|
| **Banda de veredicto** | `border-bottom: 2px solid ink`; grid `auto 1fr auto`; padding 20 px 0 |
| **Sello** | borde 2 px, fondo wash, texto señal, rotado −1,2°, `inline-flex` columna, gap 2 px |
| **Control de viento** | slider 0–12, thumb 24 px, track 2 px ink, ticks cada 2 m/s, lectura mono 28 px + unidad micro |
| **Métrica** | `dt` label 13 px mayúsculas ink-3, `dd` mono 32–40 px, unidad micro al baseline |
| **Bloque** | `border-top: 1px solid rule`, padding-top 20 px, sin fondo, sin borde lateral |
| **Tabla** | cabecera 2 px ink, filas 1 px rule, numéricos mono a la derecha, sin zebra |
| **Campo** | alto 44 px, fondo raised, borde 1 px rule-strong, radio 0, label 13 px arriba |
| **Botón** | alto 44 px, radio 0, borde 1 px ink, fondo transparente; primario = ink sobre paper |
| **Estado** | rectángulo 1 px, 11 px mayúsculas, wash de fondo, sin radio |
| **Marco de mapa** | borde 1 px ink, fondo sunken, crop marks en las 4 esquinas, sin radio |

---

## 8. Estados

Todo interactivo define los ocho:

`default · hover · focus-visible · active · disabled · loading · error · success`

- **Hover:** cambia solo `background-color` o `border-color` a `paper-sunken`. Sin `translate`, sin `scale`, sin sombra.
- **Focus-visible:** `outline: 2px solid var(--ink); outline-offset: 2px`. Aparece instantáneo, nunca animado.
- **Disabled:** `opacity: .45`, `cursor: not-allowed`, sin cambios de color.
- **Error:** borde `--red` + mensaje de 12 px debajo + `aria-invalid="true"`.
- **Success:** nunca un toast si el resultado ya es visible. Solo cambio de estado en el propio control.

---

## 9. Movimiento

- Solo `background-color`, `border-color`, `color`, `opacity`.
- `--dur-fast: 120ms`, `--dur-base: 180ms`, `--ease-out: cubic-bezier(0.22, 1, 0.36, 1)`.
- El sello aparece sin transición: es un veredicto, no una animación.
- `@media (prefers-reduced-motion: reduce)` deja todo en ≤ 120 ms de opacidad.
- Prohibido: `transition: all`, `ease` del navegador, overshoot, parallax, scroll-reveal.

---

## 10. Piso de accesibilidad

- Texto normal ≥ 4,5:1; el mínimo de la paleta es **4,77:1** (`--ink-3`).
- Bordes de controles ≥ 3:1 (`--rule-strong` = 3,52:1). Esto cierra el hallazgo C3 de la auditoría.
- Objetivos táctiles ≥ 44×44 px.
- Foco visible en todo elemento interactivo, incluidos canvas y pestañas.
- Estados nunca comunicados solo por color: siempre palabra + color.
- Un `h1` por página; `h2` de 24 px, nunca más chico que el body.

---

## 11. Tokens de canvas

El canvas no parsea `oklch()` de forma confiable, así que el mapa usa hex declarados como tokens y leídos por JS con `getComputedStyle`.

| Token | Hex |
|---|---|
| `--map-bg` | `#E9E4D6` |
| `--map-grid` | `#C9C2B0` |
| `--map-ink` | `#161A12` |
| `--map-label-bg` | `#FBF9F3` |
| `--map-label-border` | `#877F6C` |
| `--map-obstacle` | `#A3331F` |
| `--map-home` | `#1F5C3A` |

---

## 12. Rechazado explícitamente

Esto es lo que hace que la app no se vea "hecha con IA":

- Violeta / índigo como acento.
- Cualquier gradiente de color de fondo.
- Glassmorphism.
- Sombras difusas o glow.
- Radios de 10–16 px ("rounded-2xl").
- Modo oscuro por defecto.
- Emoji como icono (`⏳`, `✓`, `✨`).
- Píldoras de estado (`border-radius: 999px`).
- Hero centrado con CTA.
- Grilla de 3 tarjetas iguales.
- Eyebrow mayúscula sobre cada sección.
- Iconos decorativos sin función.

---

## 13. Cómo se aplica

1. `static/tokens.css` — fuente única de verdad (hecho).
2. `static/fonts.css` + `static/fonts/` — Archivo e IBM Plex Mono auto-hospedados (hecho).
3. `static/app.css` — capa de componentes reutilizable para todas las pantallas (hecho).
4. `templates/base.html` — shell Jinja compartido con fuentes, favicon y CSS (hecho).
5. `templates/login.html` — hereda de `base.html`; paleta duplicada eliminada; tabs con `role="tablist"`; `autocomplete` y `role="alert"`/`role="status"` (hecho).
6. `templates/index.html` — hereda de `base.html`; `:root` local y estilos inline eliminados; jerarquía de §6 aplicada; canvas lee `--map-*` con `getComputedStyle`; validación con `aria-invalid` y mensajes inline (hecho).
7. Verificación ejecutada: HTML balanceado y sin IDs duplicados; `node --check` en los 3 scripts; llaves CSS balanceadas; todos los `var(--token)` definidos; render HTTP 200 sin Jinja sin resolver; 0 elementos fuera del viewport a 320 / 390 / 640 / 768 / 1024 / 1440; validación y mapeo de viento probados en DOM real.
8. Pendiente: auditoría con axe automatizado y alineación visual del PDF (`/api/report_pdf`), que conserva su paleta verde/beige propia.
