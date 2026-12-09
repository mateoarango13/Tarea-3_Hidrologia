"""Pruebas de codigo/metricas.py con valores calculados a mano (§5).

Caso de referencia (a mano): o = [1, 2, 3, 4], s = [1.5, 2, 2.5, 5]
  s − o = [0.5, 0, −0.5, 1]           Σ(s − o)² = 1.5        Σ(s − o) = 1
  ō = 2.5, Σ(o − ō)² = 5              NSE = 1 − 1.5/5 = 0.7
  PBIAS = 100·1/10 = +10 % (Σs = 11 > Σo = 10: sobreestima, signo positivo)
  MAE = 2/4 = 0.5                     RMSE = √(1.5/4) = √0.375
  s̄ = 2.75 → β = 1.1;  Σ(s − s̄)² = 7.25 → α = √(7.25/5) = √1.45
  Σ(o − ō)(s − s̄) = 5.5 → r = 5.5/√(5·7.25) = 5.5/√36.25
  KGE = 1 − √[(r − 1)² + (α − 1)² + (β − 1)²] = 0.756765…
"""
import math

import numpy as np
import pytest

from metricas import (MetricaNoDefinida, calcular_todas, epsilon_comun, kge, nse, nse_log, objetivo,
                      pbias, preparar)

O = np.array([1.0, 2.0, 3.0, 4.0])
S = np.array([1.5, 2.0, 2.5, 5.0])


def test_caso_a_mano():
    m = calcular_todas(O, S)
    r = 5.5 / math.sqrt(36.25)
    a, b = math.sqrt(1.45), 1.1
    assert m["n"] == 4
    assert m["NSE"] == pytest.approx(0.7, abs=1e-12)
    assert m["PBIAS"] == pytest.approx(10.0, abs=1e-12)
    assert m["MAE"] == pytest.approx(0.5, abs=1e-12)
    assert m["RMSE"] == pytest.approx(math.sqrt(0.375), abs=1e-12)
    assert m["KGE_r"] == pytest.approx(r, abs=1e-12)
    assert m["KGE_alfa"] == pytest.approx(a, abs=1e-12)
    assert m["KGE_beta"] == pytest.approx(b, abs=1e-12)
    assert m["KGE"] == pytest.approx(1 - math.sqrt((r - 1) ** 2 + (a - 1) ** 2 + (b - 1) ** 2), abs=1e-12)
    assert m["KGE"] == pytest.approx(0.756765, abs=1e-6)


def test_simulacion_perfecta():
    m = calcular_todas(O, O.copy(), eps=0.01)
    assert m["NSE"] == 1.0 and m["KGE"] == pytest.approx(1.0) and m["PBIAS"] == 0.0 and m["MAE"] == 0.0
    assert m["NSElog"] == pytest.approx(1.0)


def test_media_como_simulacion_da_nse_cero_y_kge_no_definido():
    m = calcular_todas(O, np.full(4, O.mean()))
    assert m["NSE"] == pytest.approx(0.0, abs=1e-12)
    assert math.isnan(m["KGE"]) and "simulado constante" in m["motivos"]["KGE"]


def test_signo_de_pbias():
    assert pbias(O, 1.15 * O) == pytest.approx(15.0)     # sobreestima → positivo
    assert pbias(O, 0.85 * O) == pytest.approx(-15.0)    # subestima → negativo


def test_kge_con_simulado_doble():
    k, r, a, b = kge(O, 2 * O)       # r = 1, α = 2, β = 2
    assert (r, a, b) == (pytest.approx(1.0), pytest.approx(2.0), pytest.approx(2.0))
    assert k == pytest.approx(1 - math.sqrt(2))


def test_casos_no_definidos():
    with pytest.raises(MetricaNoDefinida):
        nse(np.full(5, 3.0), np.arange(5.0))             # observado constante
    with pytest.raises(MetricaNoDefinida):
        nse(np.array([1.0]), np.array([1.0]))            # un solo día
    with pytest.raises(MetricaNoDefinida):
        pbias(np.zeros(3), np.ones(3))                   # Σo = 0
    m = calcular_todas(np.full(5, 3.0), np.arange(5.0))
    assert math.isnan(m["NSE"]) and math.isnan(m["KGE"]) and "NSE" in m["motivos"]


def test_mascara_y_faltantes_del_observado():
    o = np.array([1.0, np.nan, 3.0, 4.0, 9.0, 2.0])
    s = np.array([1.5, 7.0, 2.5, 5.0, 0.0, 2.0])
    mascara = np.array([True, True, True, True, False, True])
    # Quedan los días 0, 2, 3 y 5: el NaN observado y el día fuera de la máscara no cuentan
    o2, s2 = preparar(o, s, mascara)
    assert o2.tolist() == [1.0, 3.0, 4.0, 2.0] and s2.tolist() == [1.5, 2.5, 5.0, 2.0]
    assert calcular_todas(o, s, mascara)["NSE"] == pytest.approx(nse(o2, s2))


def test_simulado_invalido_detiene():
    with pytest.raises(ValueError, match="NaN"):
        preparar(O, np.array([1.0, np.nan, 3.0, 4.0]))
    with pytest.raises(ValueError, match="negativo"):
        preparar(O, np.array([1.0, -0.5, 3.0, 4.0]))
    preparar(O, np.array([1.0, -1e-12, 3.0, 4.0]))      # cero numérico: se acepta
    # Un NaN simulado FUERA de la máscara no importa
    preparar(O, np.array([1.0, np.nan, 3.0, 4.0]), np.array([True, False, True, True]))


def test_nse_log_y_epsilon():
    eps = epsilon_comun(O)                               # q̄/100 = 0.025
    assert eps == pytest.approx(0.025)
    assert nse_log(O, S, eps) == pytest.approx(nse(np.log(O + eps), np.log(S + eps)))
    with pytest.raises(ValueError):
        nse_log(O, S, 0.0)
    assert math.isnan(calcular_todas(O, S)["NSElog"])    # sin ε no se inventa uno


def test_objetivo():
    assert objetivo(O, S, None, "NSE") == pytest.approx(0.3)
    assert objetivo(O, S, None, "KGE") == pytest.approx(1 - calcular_todas(O, S)["KGE"])
    with pytest.raises(ValueError):
        objetivo(O, S, None, "RMSE")
