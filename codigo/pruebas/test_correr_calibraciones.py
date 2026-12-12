"""Prueba del cableado de codigo/correr_calibraciones.py con un caudal SINTÉTICO (gemelo de M1).

No usa el caudal observado. Así ninguna calibración real corre antes de que hipótesis y rangos
estén en el historial.
"""
import numpy as np
import pandas as pd

from calibrar import Presupuesto, leer_configuracion
from correr_calibraciones import correr_una, rangos_del_modelo, verificar_orden_git
from protocolo import cargar
from test_calibrador import simular_m1


def test_correr_una_con_gemelo(tmp_path):
    cuenca, m, clasif, prot, eps = cargar()
    P, E = cuenca["P_mm"].to_numpy(), cuenca["ETp_mm"].to_numpy()
    q_sintetico = simular_m1(P, E, {"Sc": 150.0, "k": 0.05})
    cfg = leer_configuracion()
    cfg["presupuesto"] = Presupuesto(popsize=8, maxiter=15)
    cal = {"id": "PRUEBA_V1_M1", "modelo": "M1", "experimento": "V1", "criterio": "NSE"}
    res, filas = correr_una(cal, lambda p: simular_m1(P, E, p), q_sintetico, m, eps, cfg, 2026, tmp_path)
    assert {f["periodo"] for f in filas} == {"calibracion", "validacion"}
    assert res["metricas"]["calibracion"]["n"] == int(m["cal_V1"].sum())
    assert res["metricas"]["validacion"]["n"] == int(m["val_V1"].sum())
    assert res["verificacion_mismo_simulador"]["coinciden"]
    reg = pd.read_csv(tmp_path / "registro_corridas.csv")
    assert reg.loc[0, "id"] == "PRUEBA_V1_M1" and reg.loc[0, "semilla"] == 2026


def test_bloques_de_parametros_por_modelo():
    cfg = leer_configuracion()
    r4b, restr = rangos_del_modelo(cfg, "M4b")
    assert "FC" not in r4b and "lambda" in r4b and ("k2", "k1") in restr
    r1, _ = rangos_del_modelo(cfg, "M1")
    assert set(r1) == {"Sc", "k"}


def test_verificacion_de_git_responde():
    assert isinstance(verificar_orden_git(), list)


def test_hipotesis_en_blanco_no_deja_calibrar(tmp_path, monkeypatch):
    """Un commit limpio no basta: sin hipótesis C1, o con la plantilla en blanco, no se calibra."""
    import correr_calibraciones as cc
    monkeypatch.setattr(cc, "RAIZ", tmp_path)
    carpeta = tmp_path / "hipotesis"
    carpeta.mkdir()
    assert cc.hipotesis_pendientes()                                   # no hay C1
    assert cc.main([]) == 2                                            # y main se detiene antes de calibrar
    plantilla = carpeta / "C1_calibracion_V1-V4_PLANTILLA.md"
    plantilla.write_text("en blanco", encoding="utf-8")
    assert len(cc.hipotesis_pendientes()) == 1                         # plantilla sin llenar
    assert cc.main([]) == 2
    plantilla.rename(carpeta / "C1_calibracion_V1-V4.md")
    assert cc.hipotesis_pendientes() == []                             # llena y renombrada
