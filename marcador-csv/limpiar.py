"""Limpia un CSV y separa las filas incompletas sin modificar el original."""
import argparse
import csv
from pathlib import Path


def limpiar(origen, destino, separador=","):
    origen, destino = Path(origen), Path(destino)
    vistos, completos, pendientes = set(), [], []
    duplicados = vacios = 0
    with origen.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.reader(archivo, delimiter=separador, strict=True)
        campos = [c.strip() for c in next(lector, [])]
        if not campos or not all(campos) or len(campos) != len(set(campos)):
            raise ValueError("Se necesitan encabezados únicos y con nombre.")
        for fila in lector:
            datos = tuple(c.strip() for c in fila)
            if not any(datos):
                vacios += 1
                continue
            if len(datos) != len(campos):
                raise ValueError(f"Línea {lector.line_num}: se esperaban {len(campos)} columnas.")
            if datos in vistos:
                duplicados += 1
                continue
            vistos.add(datos)
            if "" in datos:
                pendientes.append(datos)
            else:
                completos.append(datos)

    # Crear la carpeta solo después de validar el archivo entero.
    destino.mkdir(parents=True, exist_ok=False)
    for nombre, grupo in [("limpios", completos), ("revisar", pendientes)]:
        with (destino / f"{nombre}.csv").open("x", encoding="utf-8-sig", newline="") as f:
            escritor = csv.writer(f, delimiter=separador)
            escritor.writerow(campos)
            escritor.writerows(grupo)

    conteos = {"Completos": len(completos), "Por revisar": len(pendientes),
               "Duplicados": duplicados, "Vacíos": vacios}
    (destino / "resumen.svg").write_text(grafico(conteos), encoding="utf-8")
    return conteos


def grafico(conteos):
    """Tarjeta sin datos de los usuarios. Solo muestra totales."""
    total = sum(conteos.values())
    partes = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 240"
      width="800" height="240" font-family="Arial,sans-serif" role="img">
    <title>Calidad de {total} registros CSV</title>
    <rect width="800" height="240" rx="18" fill="#10273b"/>
    <text x="30" y="48" font-size="24" font-weight="bold" fill="white">Calidad del archivo</text>
    <text x="770" y="47" font-size="17" fill="#cee1ed" text-anchor="end">{total} filas de entrada</text>
    <rect x="30" y="77" width="740" height="14" fill="#334e63"/>"""]
    inicio = 30
    colores = ["#59dfbc", "#ffd078", "#b4abff", "#aec5d9"]
    for i, (nombre, cantidad) in enumerate(conteos.items()):
        ancho = 740 * cantidad / max(total, 1)
        x = 30 + 187 * i
        partes.append(f"""<rect x="{inicio}" y="77" width="{ancho}" height="14" fill="{colores[i]}"/>
    <text x="{x}" y="160" font-size="32" font-weight="bold" fill="{colores[i]}">{cantidad}</text>
    <text x="{x}" y="193" font-size="17" fill="#edf6ff">{nombre}</text>""")
        inicio += ancho
    return "\n".join(partes) + "\n</svg>\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo")
    parser.add_argument("carpeta", help="Carpeta nueva para los resultados")
    parser.add_argument("--separador", choices=[",", ";"], default=",")
    args = parser.parse_args()
    try:
        resumen = limpiar(args.archivo, args.carpeta, args.separador)
    except FileExistsError:
        parser.error("La carpeta ya existe. Elige otro nombre para evitar sobrescrituras.")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    for etiqueta, valor in resumen.items():
        print(f"{etiqueta}: {valor}")
