[![Player Lab · Empate · dato pendiente](portada.svg)](https://caillou77.github.io/CAILLOU77/#marcador)

[![Pruebas](https://github.com/CAILLOU77/fanteam-player-lab/actions/workflows/validacion.yml/badge.svg)](https://github.com/CAILLOU77/fanteam-player-lab/actions/workflows/validacion.yml) · [Portafolio](https://caillou77.github.io/CAILLOU77/#marcador) · [English](https://caillou77.github.io/CAILLOU77/en.html)

# FanTeam Player Lab

**JavaScript · Playwright · Python**

Compara proyecciones de fútbol por jugador, club y jornada. FanTeam y FPL Copilot usan sistemas de puntuación distintos, por eso los resultados se muestran en pestañas independientes.

## Comparar sin ratón

Abre [index.html](index.html) e importa [ejemplo.json](ejemplo.json), o ejecuta `node probar-tabla.mjs`. Además de separar los dos modelos, las pestañas ahora conservan `aria-selected`, panel asociado y navegación con `←`/`→`, verificadas en el recorrido de Playwright.

## Probar la tabla sin instalar paquetes

1. Descarga el repositorio y abre [index.html](index.html) en el navegador.
2. En «Importar JSON o CSV», elige [ejemplo.json](ejemplo.json). Los nombres y valores son ficticios. Usa un perfil del navegador sin datos previos para probar la importación.
3. Busca «Luna» y alterna las dos pestañas. Revisa cómo cambian los puntos al cambiar de modelo.

Los datos se guardan en el navegador mediante `localStorage`. El [script opcional de Playwright](scrape-fplcopilot.mjs) se ejecuta por separado.

## Reproducir los casos de importación

Al leer un CSV, JavaScript puede convertir un campo vacío en cero. En esta tabla un precio sin registrar queda fuera del filtro de precio máximo. Un cero explícito sigue siendo válido.

| Entrada o acción | Resultado esperado |
| --- | --- |
| Buscar a Luna en el ejemplo y cambiar de pestaña | 5.2 puntos en FanTeam y 4.8 en Copilot |
| Importar un archivo con otro club | Se limpian los filtros de la tabla anterior |
| Importar un cero en GW1 y dejar GW3 vacío | La primera celda muestra 0.0 y la siguiente un guion |
| Importar solo encabezados, nombres de columna vacíos o repetidos, comillas mal cerradas o filas con columnas de más o de menos | Se rechaza el archivo completo y se conserva la tabla anterior incluso al recargar |
| Importar un nombre entre comillas con una coma o un salto de línea | El nombre ocupa una sola celda |

**Cómo reproducir un fallo de importación.** Carga el ejemplo y guarda este texto como un CSV. La segunda fila de datos tiene dos columnas. La tabla debe indicar que esperaba tres y conservar a Luna.

```csv
name,club,gw1
Luna,Norte,3
Ríos,Sur
```

Para indicar una proyección pendiente, deja explícitamente vacía la última celda con una coma final (`Ríos,Sur,`).

Para ejecutar [las pruebas de navegador](probar-tabla.mjs) con Node.js 22 desde la raíz del proyecto:

```sh
npm install
npx playwright install chromium
node probar-tabla.mjs
```

Las pruebas usan solo archivos locales y datos ficticios. Si guardaste datos con una versión anterior, importa de nuevo el archivo original para recuperar los campos que antes se convirtieron en ceros.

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
