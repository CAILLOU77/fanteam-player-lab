# Marcador CSV

**Limpieza de datos y pruebas de calidad con Python** · [English](#english)

¿Cómo distinguir un empate 0–0 de un marcador pendiente? Este proyecto usa diez registros ficticios de fútbol para mostrar cómo limpiar una tabla sin inventar valores ni borrar resultados distintos.

![Resumen de 10 filas, 5 completas, 2 por revisar, 2 duplicadas y 1 vacía](ejemplos/resultado/resumen.svg)

## Probar en macOS o Linux

Desde la carpeta del proyecto con Python 3.9 o posterior. Solo usa la biblioteca estándar.

```sh
python3 limpiar.py ejemplos/partidos.csv salida
open salida/resumen.svg  # macOS
```

Para repetir el proceso usa otra carpeta de salida. Para un CSV separado por punto y coma, agrega `--separador ";"`.

## Cómo se clasifican los datos

1. Lee CSV en UTF-8 con o sin BOM. Recorta espacios exteriores y mantiene los valores como texto para conservar identificadores como 001.
2. Ignora filas totalmente vacías. Si los encabezados están repetidos o vacíos, o una fila con datos tiene un número inesperado de columnas, detiene el proceso antes de crear la carpeta.
3. Compara filas completas, conserva la primera aparición y cuenta las repeticiones. Si dos resultados comparten ID pero difieren en algún dato, conserva ambos para evitar decidir cuál es correcto sin evidencia.
4. Separa registros con campos vacíos y genera un gráfico SVG con los totales. El archivo original permanece intacto.

| Ejemplo | Destino | Motivo |
|---|---|---|
| 002, empate 0–0 | [limpios.csv](ejemplos/resultado/limpios.csv) | Ambos valores son válidos |
| 003 y 005 | [revisar.csv](ejemplos/resultado/revisar.csv) | Falta al menos un gol |
| Segunda copia del 001 | Conteo de duplicados | Coincide tras recortar espacios |

## Pruebas

```sh
python3 -m unittest -v
```

Ocho pruebas automatizadas cubren el ejemplo, marcadores pendientes, conflictos de ID, caracteres especiales, separadores, archivos inválidos, protección de resultados previos y tablas sin registros.

**Límites.** Pensado para archivos que caben en memoria. No valida reglas deportivas ni resuelve conflictos por ID. Trata todas las columnas como obligatorias. Al abrir datos externos en una hoja de cálculo, importa las columnas como texto para evitar interpretar fórmulas. Usa solo datos ficticios en repositorios públicos.

## English

A small Python CSV cleaner with a football dataset and eight automated tests. It trims surrounding whitespace, removes exact duplicate rows, separates incomplete records and generates an SVG summary. Zero scores and leading zeros are preserved. Conflicting scores are retained, not silently corrected.

Use Python 3.9+ and run `python3 limpiar.py ejemplos/partidos.csv output` from this directory. The output directory must be new. Run `python3 -m unittest -v` to verify the behavior. No external packages required.
