import csv, json, unittest
from pathlib import Path
from datetime import date
from collections import Counter
from nucleo.modelo import validar, clasificar, Error

corte = date(2026, 12, 18)
base = Path(__file__).resolve().parents[1] / "datos"

class Pruebas(unittest.TestCase):
    def test_lote(self):
        with (base / "tienda.csv").open() as f:
            filas = list(csv.DictReader(f)) + json.loads((base / "mercado.json").read_text())
        estados = {x["id"]: clasificar(validar(x, corte), corte) for x in filas}
        self.assertEqual(Counter(v[0] for v in estados.values()), {"Puntual":4,"Tardío":2,"Vencido":3,"En plazo":3})
        self.assertEqual(estados["P04"], ("En plazo",0))
        self.assertEqual(estados["P07"], ("Vencido",3))
        self.assertEqual(estados["P09"], ("Puntual",0))

    def test_fallos(self):
        self.assertIsInstance(validar({}, corte), Error)
        fila = dict(id="P", ciudad="Salinas", promesa="2026-12-18", entrega="texto")
        self.assertEqual(validar(fila, corte).codigo, "FECHA")
        self.assertEqual(validar(dict(fila, entrega="2026-12-19"), corte).codigo, "FUTURA")
