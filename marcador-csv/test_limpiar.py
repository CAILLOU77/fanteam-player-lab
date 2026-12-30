import csv
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

from limpiar import limpiar


class PruebasCSV(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.entrada = Path(temp.name) / "entrada.csv"
        self.salida = Path(temp.name) / "resultado"

    def ejecutar(self, contenido, sep=","):
        self.entrada.write_text(contenido, encoding="utf-8")
        return limpiar(self.entrada, self.salida, sep)

    def filas(self, nombre="limpios"):
        ruta = self.salida / (nombre + ".csv")
        with ruta.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]

    def test_ejemplo(self):
        datos = (Path(__file__).parent / "ejemplos/partidos.csv").read_bytes()
        res = self.ejecutar(datos.decode())
        self.assertEqual(res, {"Completos": 5, "Por revisar": 2, "Duplicados": 2, "Vacíos": 1})
        self.assertEqual(self.entrada.read_bytes(), datos)
        self.assertEqual([r[0] for r in self.filas()], ["001", "002", "004", "006", "007"])

    def test_cero_no_es_pendiente(self):
        self.ejecutar("a,b\n0,0\n0,\n0, \n")
        self.assertEqual(self.filas(), [["0", "0"]])
        self.assertEqual(self.filas("revisar"), [["0", ""]])

    def test_mismo_id_distinto_resultado(self):
        self.ejecutar("id,goles\n1,2\n1,3\n")
        self.assertEqual(len(self.filas()), 2)

    def test_comillas_y_acentos(self):
        self.ejecutar('\ufeffid,equipo\n02,"León, Sur"\n')
        self.assertEqual(self.filas(), [["02", "León, Sur"]])
        self.salida = self.salida.with_name("multilinea")
        resumen = self.ejecutar('id,equipo\n003,"Peña ""Azul""\nNorte"\n003,"Peña ""Azul""\nNorte"\n')
        self.assertEqual(self.filas(), [["003", 'Peña "Azul"\nNorte']])
        self.assertEqual(resumen["Duplicados"], 1)

    def test_punto_y_coma(self):
        self.ejecutar("id;equipo\n3; Norte \n", ";")
        salida = (self.salida / "limpios.csv").read_text(encoding="utf-8-sig")
        self.assertEqual(salida, "id;equipo\n3;Norte\n")

    def test_entrada_invalida(self):
        # Un error al final del archivo tampoco debe dejar resultados parciales.
        with self.assertRaisesRegex(ValueError, "Línea 4"):
            self.ejecutar("id,gol\n01,0\n02,1\n03,2,3\n")
        self.assertFalse(self.salida.exists())
        for contenido in ["", "id, id", "id,", "id,gol\n4", 'id,gol\n4,"2']:
            with self.subTest(csv=contenido):
                with self.assertRaises((ValueError, csv.Error)):
                    self.ejecutar(contenido)
                self.assertFalse(self.salida.exists())

    def test_no_sobrescribe(self):
        self.ejecutar("id\n5")
        with self.assertRaises(FileExistsError):
            self.ejecutar("id\n6")
        self.assertEqual(self.filas(), [["5"]])

    def test_sin_filas(self):
        self.assertEqual(sum(self.ejecutar("id,goles").values()), 0)
        ET.parse(self.salida / "resumen.svg")
