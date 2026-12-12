"""Pruebas de codigo/protocolo.py (§5.1) y del riesgo de auditoría «se usan datos de validación al
calibrar» (§3B.3): las máscaras de calentamiento, calibración y validación no se superponen.

Varias comprobaciones se rehacen por un camino independiente del código probado. Por ejemplo, el
año hidrológico se calcula restando 3 meses a la fecha, en lugar de comparar el mes con abril.
"""
import copy

import numpy as np
import pandas as pd
import pytest

from protocolo import cargar, clasificar_anios, construir_mascaras, verificar


@pytest.fixture(scope="module")
def base():
    return cargar()


def test_todas_las_verificaciones_pasan(base):
    cuenca, m, clasif, prot, eps = base
    malas = [t for t, ok in verificar(m, clasif, prot) if not ok]
    assert not malas, malas


def test_anio_hidrologico_independiente(base):
    cuenca, m, *_ = base
    otro = (cuenca.index - pd.DateOffset(months=3)).year       # abril → enero del mismo año
    assert np.array_equal(m["anio_hidrologico"].to_numpy(), np.asarray(otro))


def test_mascaras_disjuntas_y_sin_calentamiento(base):
    cuenca, m, clasif, prot, eps = base
    cal_ = m["calentamiento"].to_numpy()
    for exp in prot["experimentos"]:
        c, v = m[f"cal_{exp}"].to_numpy(), m[f"val_{exp}"].to_numpy()
        assert not (c & v).any(), exp
        assert not ((c | v) & cal_).any(), exp
        assert not ((c | v) & (cuenca["q_valido"].to_numpy() == 0)).any(), exp   # nunca días sin caudal


def test_terciles_independientes(base):
    cuenca, m, clasif, prot, eps = base
    ah = (cuenca.index - pd.DateOffset(months=3)).year
    tot = cuenca["P_mm"].groupby(ah).sum().loc[1981:2019].sort_values()
    assert set(tot.index[:13]) == set(clasif.index[clasif.clase == "seco"])
    assert set(tot.index[-13:]) == set(clasif.index[clasif.clase == "humedo"])
    dias_v3 = m["cal_V3"].to_numpy()
    assert set(np.unique(np.asarray(ah)[dias_v3])) <= set(tot.index[-13:])


def test_epsilon_comun(base):
    cuenca, m, clasif, prot, eps = base
    ab = (m["A"] | m["B"]) & m["valido"]
    assert eps == pytest.approx(0.01 * cuenca.loc[ab.to_numpy(), "q_mm"].mean())


def test_la_verificacion_detecta_superposicion(base):
    cuenca, m, clasif, prot, eps = base
    malo = copy.deepcopy(prot)
    malo["bloques"]["B"]["inicio"] = "1999-04-01"             # B se monta un año sobre A
    m2, c2 = construir_mascaras(cuenca, malo)
    resultados = dict(verificar(m2, c2, malo))
    assert any(not ok for t, ok in resultados.items() if "A y B no se superponen" in t)


def test_la_verificacion_detecta_calentamiento_corto(base):
    cuenca, m, clasif, prot, eps = base
    malo = copy.deepcopy(prot)
    malo["calentamiento"]["fin"] = "1980-06-30"               # 182 días
    m2, c2 = construir_mascaras(cuenca, malo)
    assert not dict(verificar(m2, c2, malo))[f"calentamiento de {int(m2['calentamiento'].sum())} días (mínimo 365)"]


def test_clasificar_anios_sintetico():
    fechas = pd.date_range("2000-04-01", "2006-03-31", freq="D")
    ah = np.where(fechas.month >= 4, fechas.year, fechas.year - 1)
    totales = {2000: 300, 2001: 900, 2002: 600, 2003: 100, 2004: 1200, 2005: 450}
    P = pd.Series([totales[a] / (ah == a).sum() for a in ah], index=fechas)
    c = clasificar_anios(P, ah, range(2000, 2006))
    assert c.loc[[2003, 2000], "clase"].eq("seco").all()
    assert c.loc[[2005, 2002], "clase"].eq("medio").all()
    assert c.loc[[2001, 2004], "clase"].eq("humedo").all()
