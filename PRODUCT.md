# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Operador de Mesa de Ayuda (OITSI-MTC):** registra tickets de texto libre y necesita categoría, prioridad y Top-5 soluciones similares en menos de 30 s.
- **Experto KEDB:** revisa, valida o rechaza borradores de artículos generados desde tickets resueltos, con trazabilidad N:1 a sus tickets fuente.
- **Coordinador OITSI:** consulta el tablero (recurrencia, prioridades, estado de la KEDB).
- **Evaluadores y asesor UPC (demo de tesis):** audiencia principal hoy; deben entender el ciclo asistencia ↔ KEDB en una demo o sustentación.

## Product Purpose

Plataforma multi-agente con RAG que clasifica y prioriza tickets, recupera soluciones ya aplicadas y, desde tickets resueltos, genera artículos KEDB validados por un experto humano. Éxito del MVP: el ciclo completo de punta a punta (ticket → asistencia → resolución → borrador KEDB → validación → reaparece como solución sugerida), no una demo parcial de un agente.

## Positioning

El ciclo cerrado asistencia ↔ KEDB con trazabilidad N:1: la KEDB se autogenera desde el histórico real (96,000 tickets GLPI) en vez de redactarse a mano, y siempre pasa por validación humana.

## Operating Context

Mesa de Ayuda de la OITSI (OGTI, MTC, Perú). Prioridad actual: demo y sustentación; uso operativo real viene después. Pantallas existentes en `web/src/pages/`: Operador, Experto, Dashboard, Docs, WhatsApp (demo) y Feature Flags.

## Capabilities and Constraints

- Frontend: React + Vite + TypeScript, Tailwind + daisyui (temas light/dark), en `web/`.
- Terminología de dominio en español según `CONTEXT.md` (Ticket, Sesión de ticket, Artículo KEDB, `borrador`/`validado`); no traducirla.
- Funciones opcionales viven tras feature flags (ADR-0011), reflejadas en `web/src/featureFlags.tsx`.
- Datos personales anonimizados (Ley 29733); la UI nunca debe exponerlos.

## Brand Commitments

Interfaz solo en español. Sin identidad institucional MTC/gob.pe (sin logos ni colores institucionales).

## Evidence on Hand

Histórico GLPI de 96,000 tickets (recurrencia 82.6 %, 95.9 % de prioridad "Media", sin KEDB previa); fixture de demo Kyocera y golden set en `packages/core`. No hay testimonios ni clientes reales que mostrar.

## Product Principles

1. El ciclo cerrado se debe poder ver y entender de un vistazo.
2. La trazabilidad N:1 es evidencia: siempre visible junto a cada artículo.
3. El humano valida: la IA propone, el experto decide.
4. Rapidez y claridad para el operador por encima de la ornamentación.
5. Las cifras mostradas deben ser reales o estar marcadas como objetivo/proxy.

## Accessibility & Inclusion

Objetivo WCAG AA. Interfaz en español.
