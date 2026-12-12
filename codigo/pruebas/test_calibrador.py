"""Pruebas de codigo/calibrar.py.

1. Experimento gemelo (twin experiment): se genera un caudal SINTÉTICO con M1 y parámetros
   conocidos (Sc = 150 mm, k = 0.05/d), forzado con la P y la ETo reales de la cuenca. El
   calibrador debe recuperar esos parámetros. No usa caudal observado: no es un resultado de V1,
   es una verificación del calibrador (§3A.4, «esqueleto de calibrar probado con M1»).
2. El criterio recalculado con evaluar() coincide con el de la evolución diferencial: mismo
   simulador en calibración y validación (riesgo de auditoría §3B.3).
3. Cambiar el caudal observado por NaN o permutarlo no cambia la simulación: el simulador no ve
   el observado (riesgo §3B.3).
4. La restricción k2 < k1 se respeta aunque el óptimo sin restricción la viole.
5. Cada corrida queda en el registro con su semilla, sin borrar las anteriores.
6. Una métrica no definida se penaliza Y SE CUENTA.

M1 se copia aquí tal como está en el enunciado (§3A.2), solo para estas pruebas. El M1 oficial
está en codigo/modelos.py; test_m1_del_andamio_coincide_con_el_oficial comprueba que son iguales.
7. El camino vectorizado (población entera por llamada, vectorized=True) recupera un M2 gemelo y
   pasa la verificación «mismo simulador».
"""
import json

import numpy as np
import pandas as pd
import pytest

from calibrar import (Presupuesto, calibrar, cumple_restricciones, evaluar, guardar_solucion,
                      leer_configuracion, leer_rangos)
from protocolo import leer_cuenca


def paso_m1(S, P, ETp, k, Sc):                      # §3A.2, tal cual
    W = S + P                                       # agua disponible
    E = min(W, ETp * min(1, W / Sc))                # extracción atmosférica
    q = k * (W - E)                                 # descarga diaria
    S_nuevo = W - E - q                             # estado al final del día
    return S_nuevo, E, q


def simular_m1(P, ETp, par, S0=0.0):
    S, Q = S0, np.empty(len(P))
    for t in range(len(P)):
        S, _, Q[t] = paso_m1(S, P[t], ETp[t], par["k"], par["Sc"])
    return Q


@pytest.fixture(scope="module")
def forzamiento():
    c = leer_cuenca()
    c = c.loc["1980-01-01":"1983-03-31"]
    return c["P_mm"].to_numpy(), c["ETp_mm"].to_numpy(), c.index


def test_m1_reproduce_laboratorio_4():
    S, E, q = paso_m1(40.0, 30.0, 4.0, 0.2, 100.0)
    assert (S, E, q) == (pytest.approx(53.76), pytest.approx(2.8), pytest.approx(13.44))


def test_gemelo_m1_recupera_parametros(forzamiento):
    P, ETp, fechas = forzamiento
    verdad = {"Sc": 150.0, "k": 0.05}
    q_sint = simular_m1(P, ETp, verdad)
    cal = np.asarray(fechas >= pd.Timestamp("1981-04-01"))          # 1980 = calentamiento
    rangos, restr = leer_rangos(["M1"])
    res = calibrar(lambda par: simular_m1(P, ETp, par), q_sint, cal, rangos, criterio="NSE", semilla=2026,
                   presupuesto=Presupuesto(popsize=12, maxiter=80, tol=1e-10), restricciones=restr,
                   mascaras_eval={"validacion": ~cal})
    par = res["parametros"]
    assert par["k"] == pytest.approx(0.05, rel=0.02)
    assert par["Sc"] == pytest.approx(150.0, rel=0.05)
    assert res["metricas"]["calibracion"]["NSE"] > 0.9999
    assert res["verificacion_mismo_simulador"]["coinciden"]
    assert res["de"]["nfev"] <= res["max_evaluaciones_teorico"]


def test_simulacion_no_depende_del_observado(forzamiento):
    P, ETp, fechas = forzamiento
    par = {"Sc": 300.0, "k": 0.1}
    obs = simular_m1(P, ETp, {"Sc": 150.0, "k": 0.05})
    rng = np.random.default_rng(2026)
    sim = lambda p: simular_m1(P, ETp, p)                          # noqa: E731
    _, s1 = evaluar(sim, par, obs, {"todo": np.ones(len(P), bool)}, devolver_simulacion=True)
    _, s2 = evaluar(sim, par, rng.permutation(obs), {"todo": np.ones(len(P), bool)}, devolver_simulacion=True)
    _, s3 = evaluar(sim, par, np.full(len(P), np.nan), {"todo": np.ones(len(P), bool)}, devolver_simulacion=True)
    assert np.array_equal(s1, s2) and np.array_equal(s1, s3)


def test_restriccion_k2_menor_que_k1():
    x = np.linspace(0, 20, 400)
    f1, f2 = 1.5 + np.sin(x), 1.5 + np.cos(0.7 * x)
    obs = 0.1 * f1 + 0.3 * f2                                       # óptimo libre: k2 = 0.3 > k1 = 0.1
    res = calibrar(lambda p: p["k1"] * f1 + p["k2"] * f2, obs, np.ones(x.size, bool),
                   {"k1": (0.01, 0.99), "k2": (0.001, 0.3)}, semilla=1,
                   presupuesto=Presupuesto(popsize=15, maxiter=60), restricciones=[("k2", "k1")])
    assert res["cumple_restricciones"] and res["parametros"]["k2"] < res["parametros"]["k1"]
    assert cumple_restricciones(res["parametros"], [("k2", "k1")])


def test_registro_de_todas_las_corridas(tmp_path, forzamiento):
    P, ETp, fechas = forzamiento
    obs = simular_m1(P, ETp, {"Sc": 150.0, "k": 0.05})
    cal = np.asarray(fechas >= pd.Timestamp("1981-04-01"))
    for semilla in (11, 12):
        res = calibrar(lambda p: simular_m1(P, ETp, p), obs, cal, {"Sc": (10.0, 1000.0), "k": (0.001, 0.99)},
                       semilla=semilla, presupuesto=Presupuesto(popsize=5, maxiter=3),
                       mascaras_eval={"validacion": ~cal})
        ruta = guardar_solucion(res, "PRUEBA_M1", "M1", "gemelo", directorio=tmp_path)
        assert json.loads(ruta.read_text(encoding="utf-8"))["semilla"] == semilla
    reg = pd.read_csv(tmp_path / "registro_corridas.csv")
    assert reg["semilla"].tolist() == [11, 12]
    assert {"NSE_calibracion", "NSE_validacion", "commit", "parametros"} <= set(reg.columns)


def test_metrica_no_definida_se_cuenta():
    obs = np.linspace(1, 2, 50)
    res = calibrar(lambda p: np.full(50, p["c"]), obs, np.ones(50, bool), {"c": (0.5, 3.0)}, criterio="KGE",
                   semilla=3, presupuesto=Presupuesto(popsize=5, maxiter=2))
    assert res["evaluaciones_no_definidas_penalizadas"] == res["evaluaciones_contadas"] > 0


def test_archivos_de_parametros_se_leen():
    rangos, restr = leer_rangos(["M2"])
    assert set(rangos) == {"FC", "beta", "LP", "PERC", "k1", "k2"} and restr == [("k2", "k1")]
    cfg = leer_configuracion()
    assert cfg["presupuesto"].polish is False and cfg["semillas"]["principal"] == 2026
    assert len(cfg["calibraciones"]) == 8


def test_m1_del_andamio_coincide_con_el_oficial(forzamiento):
    from lectura import forzamientos_sinteticos
    from simular import simular
    P, ETp, _ = forzamiento
    par = {"Sc": 150.0, "k": 0.05}
    oficial = simular("M1", forzamientos_sinteticos(P, ETp), par)["q"].to_numpy()
    assert np.allclose(oficial, simular_m1(P, ETp, par), rtol=0, atol=1e-12)


def test_calibracion_vectorizada_con_m2_gemelo():
    """Camino por lotes con el M2 oficial, 3 años de forzamiento real de la cuenca (sin caudal observado)."""
    from lectura import forzamientos_sinteticos
    from simular import Simulador
    c = leer_cuenca().loc["1980-01-01":"1983-03-31"]
    F = forzamientos_sinteticos(c["P_mm"].to_numpy(), c["ETp_mm"].to_numpy(), T=c["Tmed_C"].to_numpy())
    sim = Simulador("M2", F)
    verdad = {"FC": 300.0, "beta": 2.5, "LP": 0.6, "PERC": 1.5, "k1": 0.25, "k2": 0.03, "TT": 0.5, "CFMAX": 3.5}
    obs = sim(verdad)["q"].to_numpy().copy()
    cal = np.asarray(c.index >= pd.Timestamp("1981-04-01"))
    rangos, restr = leer_rangos(["M2", "nieve"])
    res = calibrar(sim, obs, cal, rangos, semilla=2026, presupuesto=Presupuesto(popsize=10, maxiter=40),
                   restricciones=restr, mascaras_eval={"validacion": ~cal})
    assert res["evaluacion_vectorizada"] and res["actualizacion_de"] == "deferred"
    assert res["verificacion_mismo_simulador"]["coinciden"]
    assert res["evaluaciones_contadas"] > res["de"]["nfev"]          # SciPy cuenta lotes, no simulaciones
    assert res["evaluaciones_contadas"] <= res["max_evaluaciones_teorico"]
    assert res["cumple_restricciones"]
    assert res["metricas"]["calibracion"]["NSE"] > 0.95
