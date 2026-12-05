---
name: Mesa de Ayuda OITSI-MTC — RAG + KEDB
description: Interfaz sobria y amable para operar el ciclo asistencia ↔ KEDB; sidebar navy, acento menta y cabeceras de color por rol.
colors:
  primary: "oklch(49.12% 0.3096 275.75)"
  primary-dark: "oklch(65.69% 0.196 275.75)"
  mint: "#9ee7d2"
  navy: "#111b2e"
  ink: "#172033"
  canvas: "#f5f7fb"
  canvas-dark: "#0d1525"
  surface-dark: "#172338"
  border-dark: "#30415b"
  nav-hover: "#1b2942"
  nav-active: "#213350"
  nav-border: "#304360"
  sidebar-muted: "#9eacc0"
  expert-teal: "#0f766e"
  expert-teal-dark: "#115e59"
  coordinator-graphite: "#1f2a44"
  coordinator-graphite-dark: "#263353"
  status-green: "#72d6ad"
  whatsapp-green: "#00a884"
  whatsapp-green-deep: "#008069"
  whatsapp-canvas: "#f0f2f5"
  whatsapp-bubble-out: "#d9fdd3"
typography:
  body:
    fontFamily: "Inter, 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  title:
    fontFamily: "Inter, 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
  label:
    fontFamily: "Inter, 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 600
  brand:
    fontFamily: "Inter, 'Segoe UI', system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 800
    letterSpacing: "0.12em"
rounded:
  sm: "8px"
  md: "10px"
  lg: "12px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
components:
  sidebar:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.sidebar-muted}"
    width: "250px"
    padding: "24px 16px 20px"
  nav-link:
    textColor: "{colors.sidebar-muted}"
    rounded: "{rounded.md}"
    height: "46px"
    padding: "0 12px"
  nav-link-active:
    backgroundColor: "{colors.nav-active}"
    textColor: "#ffffff"
  brand-mark:
    backgroundColor: "{colors.mint}"
    textColor: "#10213e"
    rounded: "{rounded.lg}"
    size: "36px"
  page-header-operator:
    backgroundColor: "{colors.primary}"
    rounded: "{rounded.lg}"
    height: "70px"
  page-header-expert:
    backgroundColor: "{colors.expert-teal}"
    rounded: "{rounded.lg}"
  page-header-coordinator:
    backgroundColor: "{colors.coordinator-graphite}"
    rounded: "{rounded.lg}"
---

# Design System: Mesa de Ayuda OITSI-MTC — RAG + KEDB

## Overview

**Creative North Star: "El Taller del Experto"**

Un banco de trabajo moderno y amable: cada rol (operador, experto, coordinador) entra por un puesto con su propia cabecera de color y encuentra lo que necesita a mano, sin ornamento. Un sidebar navy fijo da estabilidad; el contenido vive en una lona gris-azulada clara donde las tarjetas daisyui con bordes redondeados y sombras casi imperceptibles agrupan cada tarea. Prioriza lectura rápida de texto pequeño (14 px base, mucho 12 px) con bordes suaves que lo vuelven cercano en vez de burocrático.

El sistema es plano con sombras ambientales: la profundidad es un susurro (`shadow-sm`, `shadow-soft`), nunca estructural. El menta (#9ee7d2) es el único acento propio del chrome (marca, iconos de navegación, foco, indicador activo) y su rareza lo hace señalética.

No es una estética institucional MTC/gob.pe: no hay logos ni colores de gobierno. Tampoco debe volverse un panel analítico frío; la voz es la de una herramienta de trabajo cálida.

**Key Characteristics:**
- Sidebar navy colapsable (250 px → 82 px) con iconos menta.
- Cabecera de página coloreada por rol, con esquinas redondeadas.
- Tema claro/oscuro persistido (`oitsi-theme`), sobre daisyui `light`/`dark`.
- Densidad compacta: `text-sm`/`text-xs`, botones `btn-sm`/`btn-xs`.
- Foco visible menta de 2 px en toda la navegación y botones.

## Colors

Paleta de dos mundos: el chrome navy-menta propio y los componentes daisyui (primary violeta, neutros base-100/200/300) en la lona.

### Primary
- **Violeta Operador** (`oklch(49.12% 0.3096 275.75)` claro / `oklch(65.69% 0.196 275.75)` oscuro): color `primary` de daisyui. Cabecera del puesto Operador, botones principales y enlaces de acción.

### Secondary
- **Menta Señal** (#9ee7d2): marca "O", iconos de navegación, anillo de foco sobre superficies oscuras (en el lienzo claro el foco usa el primario, por contraste) y borde activo del sidebar. Nunca como fondo de grandes áreas.
- **Verde Azulado Experto** (#0f766e claro / #115e59 oscuro): cabecera del puesto Experto KEDB.
- **Grafito Coordinador** (#1f2a44 claro / #263353 oscuro): cabecera del puesto Coordinador.

### Neutral
- **Marino Profundo** (#111b2e): fondo del sidebar y cabecera móvil.
- **Tinta** (#172033): texto principal en tema claro.
- **Lona Fría** (#f5f7fb): fondo de la aplicación en claro.
- **Noche Azulada** (#0d1525): fondo en oscuro; superficies elevadas en #172338, bordes #30415b.
- **Verde Estado** (#72d6ad): punto de estado del sistema en el sidebar.
- **Verde WhatsApp** (#00a884 / #008069) con lona #f0f2f5 y burbuja #d9fdd3: solo dentro de la demo `/whatsapp`, que imita deliberadamente esa app.

### Named Rules
**The Mint Is Signage Rule.** El menta señala (marca, activo, foco); no se usa para rellenar tarjetas ni botones de contenido.
**The Role Header Rule.** El color de cabecera identifica el rol, no el estado; no reutilizar esos tres colores para semántica de éxito/error (para eso están las clases `alert-*`/`badge-*`).

## Typography

**Display Font:** no hay; el sistema no usa display.
**Body Font:** Inter (con Segoe UI, system-ui, sans-serif). No se carga por webfont: depende de la fuente instalada.

**Character:** una sola familia sans humanista en pesos 400–800; la jerarquía sale de tamaño, peso y el tracking amplio de la marca.

### Hierarchy
- **Brand** (800, 1rem, tracking .12em): nombre "OITSI" en el sidebar.
- **Title** (600, 1.125rem / `text-lg`): títulos de página en cabecera y `card-title`.
- **Body** (400, 0.875rem / `text-sm`): contenido de tarjetas, tablas y formularios.
- **Label** (600–700, 0.64–0.75rem, uppercase con tracking .13em en etiquetas de sección del sidebar): metadatos, badges, etiquetas.

### Named Rules
**The Small-Text Discipline Rule.** El contenido vive en 12–14 px; nada por debajo de 0.58rem y nada de texto de cuerpo menor a 12 px fuera del sidebar.

## Layout

Shell de dos columnas: sidebar fijo (250 px, 82 px colapsado, auto-colapso bajo 1100 px) y contenido flexible con contenedores `max-w-5xl`/`max-w-6xl` centrados. Ritmo de espaciado en múltiplos de 4 px (`--space-1…8`), con `gap-2/3/4` y `p-4` como unidades habituales. Bajo 900 px el sidebar pasa a cajón fuera de lienzo con backdrop y cabecera móvil navy; las cabeceras de página apilan título y acciones, y los controles se reparten el ancho.

## Elevation & Depth

Plano con sombras ambientales. Las tarjetas se separan por borde y superficie, no por elevación; la sombra aparece como susurro.

### Shadow Vocabulary
- **Soft** (`box-shadow: 0 10px 30px rgba(25, 40, 68, .07)`, token `shadow-soft`): tarjetas principales sobre la lona.
- **Sutil** (`shadow-sm`): tarjetas y cabeceras secundarias.
- **Cajón móvil** (`16px 0 40px rgba(4, 12, 27, .25)`): solo el sidebar abierto en móvil.

### Named Rules
**The Whisper Shadow Rule.** Ninguna sombra superior a `shadow-soft` en contenido; las sombras fuertes quedan para capas flotantes (cajón, diálogos).

## Shapes

Esquinas amables y consistentes: 10 px en navegación y botones del chrome, 12 px (`rounded-lg`) en cabeceras y tarjetas, círculos completos para badges, indicadores y el botón de colapso. Bordes de 1 px translúcidos o tonales; sin recortes ni formas decorativas.

## Components

### Buttons
- **Shape:** daisyui `btn` (radio por defecto), tamaños `btn-sm` y `btn-xs` dominantes.
- **Primary:** `btn-primary` violeta; acciones afirmativas con `btn-success`, destructivas con `btn-error`, neutras con `btn-neutral`.
- **Secondary / Ghost:** `btn-outline` y `btn-ghost` para acciones de apoyo.
- **Focus:** anillo menta de 2 px con 2 px de separación.

### Chips y Badges
- `badge`, `badge-sm`/`xs`, con variantes `badge-warning`, `badge-success`, `badge-ghost`; en uso para categoría, prioridad y estado del artículo.

### Cards / Containers
- **Corner Style:** 12 px. **Background:** `base-100`; en oscuro #172338 con borde #30415b. **Shadow:** `shadow-sm`/`shadow-soft`. **Padding:** `card-body` (`p-4` típico).

### Inputs / Fields
- daisyui `input-bordered`, `select-bordered`, tamaño `sm`; foco por defecto de daisyui; `toggle` para feature flags.

### Navigation
- Sidebar navy con enlaces de 46 px, icono menta de 20 px, estado activo con fondo #213350, borde #304360 y barra interior menta de 3 px a la izquierda. Colapsado: solo iconos. Móvil: cajón con backdrop. Incluye enlace "Saltar al contenido" y botón de tema claro/oscuro.

### Cabecera de página por rol (signature)
- `navbar page-header`, 70 px, 12 px de radio, fondo según rol (violeta primario, verde azulado, grafito), texto blanco, acciones alineadas a la derecha.

### Alertas y Toasts
- `alert-success|error|info|warning` para retroalimentación; `toast` para confirmaciones de flags.

## Do's and Don'ts

### Do:
- **Do** usar tarjetas daisyui con `rounded-lg`, `shadow-sm` y borde fino para agrupar cada tarea.
- **Do** colorear la cabecera según el rol (violeta, verde azulado, grafito).
- **Do** mantener el menta (#9ee7d2) solo en marca, iconos de navegación, foco y estado activo.
- **Do** probar cada pantalla en claro y oscuro; las superficies oscuras ya tienen overrides en `index.css`.
- **Do** escribir la interfaz en español con los términos de `CONTEXT.md`.

### Don't:
- **Don't** introducir identidad MTC/gob.pe (logos, colores institucionales).
- **Don't** reutilizar los colores de cabecera de rol para semántica de éxito o error.
- **Don't** subir la elevación más allá de `shadow-soft` en contenido.
- **Don't** usar el verde de la demo WhatsApp fuera de `/whatsapp`.
- **Don't** mostrar cifras sin etiqueta de origen (objetivo, proxy, medido) en el tablero.
