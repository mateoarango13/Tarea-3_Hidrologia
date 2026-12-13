"""Pruebas de codigo/experimentos/comun.py: los scripts que se corren por partes no se pisan.

Error que motivó la prueba (13-dic): el análisis profundo de M4b (hipótesis B2) reescribía
balance_por_episodio.csv y tiempos_de_vaciado.csv y borraba las filas de M2 (hipótesis A4); lo mismo
pasaba con las filas M1_M2 de comparaciones.csv al correr la parte M2_M4.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experimentos"))
from comun import escribir_procedencia, guardar_fusionando  # noqa: E402


def test_guardar_fusionando_conserva_otras_partes(tmp_path):
    ruta = tmp_path / "t.csv"
    guardar_fusionando(pd.DataFrame({"modelo": ["M4b", "M4b"], "x": [3, 4]}), ruta, "modelo", ["M2", "M4b"])
    guardar_fusionando(pd.DataFrame({"modelo": ["M2"], "x": [1]}), ruta, "modelo", ["M2", "M4b"])
    t = pd.read_csv(ruta)
    assert t["modelo"].tolist() == ["M2", "M4b", "M4b"]       # conserva M4b y respeta el orden
    guardar_fusionando(pd.DataFrame({"modelo": ["M2"], "x": [9]}), ruta, "modelo", ["M2", "M4b"])
    t = pd.read_csv(ruta)
    assert t.loc[t["modelo"] == "M2", "x"].tolist() == [9]      # reemplaza, no duplica
    assert len(t) == 3


def test_procedencia_fusiona_hipotesis(tmp_path):
    escribir_procedencia(tmp_path, ["hipotesis/A4.md"], ["V1_M2.json"], False, {"episodios": {"a": 1}}, fusionar=True)
    escribir_procedencia(tmp_path, ["hipotesis/B2.md"], ["V1_M4b.json"], False, {"episodios": {"a": 1}}, fusionar=True)
    info = json.loads((tmp_path / "procedencia.json").read_text(encoding="utf-8"))
    assert info["hipotesis"] == ["hipotesis/A4.md", "hipotesis/B2.md"]
    assert info["soluciones"] == ["V1_M2.json", "V1_M4b.json"]
