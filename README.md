# FanTeam Player Lab

**JavaScript · Playwright · Python**

Compara proyecciones de fútbol por jugador, club y jornada. FanTeam y FPL Copilot usan sistemas de puntuación distintos, por eso los resultados se muestran en pestañas independientes.

## Probar la tabla sin instalar paquetes

1. Descarga el repositorio y abre [index.html](index.html) en el navegador.
2. En «Importar JSON o CSV», elige [ejemplo.json](ejemplo.json). Los nombres y valores son ficticios. Usa un perfil del navegador sin datos previos para probar la importación.
3. Busca «Luna» y alterna las dos pestañas. Revisa cómo cambian los puntos al cambiar de modelo.

Los datos se guardan en el navegador mediante `localStorage`. El [script opcional de Playwright](scrape-fplcopilot.mjs) se ejecuta por separado.

## Calidad de datos · Marcador CSV

[Ver herramienta y ejemplos](marcador-csv/) · [Revisar ocho pruebas](marcador-csv/test_limpiar.py) · [Ver ejecuciones](https://github.com/CAILLOU77/fanteam-player-lab/actions/workflows/validacion.yml)

Este ejercicio independiente clasifica resultados de partidos. Conserva los empates 0–0, identifica duplicados y separa marcadores pendientes. Los archivos de partidos y los de jugadores tienen formatos distintos.

![Clasificación de diez filas de ejemplo](marcador-csv/ejemplos/resultado/resumen.svg)

## English guide

Local-first comparison table for FanTeam Projection and FPL Copilot expected points.

### Scrape the public xPts table

The repository includes an on-demand Playwright scraper for the publicly accessible FPL Copilot page. It opens the rendered page in a browser, reads the visible HTML table, and writes a local JSON snapshot. It does not call private APIs, bypass authentication, or run automatically.

```bash
npm install
npx playwright install chromium
npm run scrape:fplcopilot
```

Output: `data/fplcopilot-expected-points.json`

Then open `index.html` and import that JSON. The page stores imported data only in `localStorage`.

### Scope

The table keeps FanTeam scoring and FPL Copilot xPts separate. FanTeam uses its own scoring and weighted horizon; FPL Copilot uses FPL scoring and direct gameweek values. No misleading delta is calculated between them.
