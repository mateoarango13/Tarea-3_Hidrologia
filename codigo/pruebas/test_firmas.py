"""Pruebas de codigo/firmas.py con series sintéticas de resultado conocido."""
import numpy as np
import pandas as pd
import pytest

from firmas import (_pasada, ajuste_recesion, coeficiente_escorrentia, curva_duracion, fecha_mitad_caudal,
                    flujo_base_ladson, indice_flujo_base, q_excedencia, recesiones, tramos_continuos)


def test_curva_de_duracion_y_convencion_de_excedencia():
    q = np.arange(1.0, 101.0)
    c = curva_duracion(q)
    assert np.all(np.diff(c["q_mm_d"]) <= 0) and c["p_excedencia"].between(0, 1, inclusive="neither").all()
    assert q_excedencia(q, None, 5) > q_excedencia(q, None, 50) > q_excedencia(q, None, 95)
    assert q_excedencia(q, None, 5) == pytest.approx(np.quantile(q, 0.95))     # Q5 = caudal alto


def test_flujo_base_de_serie_constante_es_la_serie():
    q = np.full(200, 2.0)
    assert np.allclose(flujo_base_ladson(q), q)


def test_pasada_adelante_en_recesion_pura_es_todo_flujo_base():
    # Una pasada hacia adelante sobre una recesión no separa flujo rápido. La pasada hacia atrás
    # sí lo hace, porque al revés la recesión es un ascenso: el filtro completo NO da BFI = 1.
    q = 5.0 * 0.95 ** np.arange(150)
    assert np.allclose(_pasada(q, 0.925, adelante=True), q)
    assert np.all(flujo_base_ladson(q) <= q + 1e-12)


def _ladson_forma_base(q, alfa=0.925, pasadas=3, r=30):
    """Implementación independiente en la forma de flujo base (como EcoHydRology::BaseflowSeparation):
    b_i = α·b_{i−1} + (1 − α)/2·(x_i + x_{i−1}), con b_i ≤ x_i, y la misma reflexión y arranque."""
    x = np.concatenate([q[1:r + 1][::-1], q, q[-r - 1:-1][::-1]])
    for k in range(pasadas):
        orden = range(len(x)) if k % 2 == 0 else range(len(x) - 1, -1, -1)
        orden = list(orden)
        b = np.empty_like(x)
        b[orden[0]] = x[orden[0]]
        for j in range(1, len(orden)):
            i, previo = orden[j], orden[j - 1]
            b[i] = min(alfa * b[previo] + 0.5 * (1 - alfa) * (x[i] + x[previo]), x[i])
        x = b
    return x[r:r + len(q)]


def test_ladson_coincide_con_implementacion_independiente():
    rng = np.random.default_rng(7)
    q = 0.5 + np.cumsum(rng.normal(0, 0.05, 900)).clip(0) + rng.gamma(0.4, 2.0, 900)
    assert np.allclose(flujo_base_ladson(q), _ladson_forma_base(q), rtol=0, atol=1e-12)


def test_flujo_base_acotado_y_menor_con_pulsos():
    rng = np.random.default_rng(2026)
    q = 1.0 + rng.gamma(0.3, 3.0, 730)
    b = flujo_base_ladson(q)
    assert np.all(b >= 0) and np.all(b <= q + 1e-12)
    bfi, _, _, _ = indice_flujo_base(q)
    assert 0 < bfi < 1


def test_bfi_por_tramos_no_rellena_faltantes():
    q = np.full(300, 2.0)
    q[100:110] = np.nan                                    # vacío de 10 días
    q[280:300] = np.nan                                    # deja un tramo final de 170 días
    bfi, base, usados, descartados = indice_flujo_base(q, tramo_minimo=60)
    assert np.isnan(base[100:110]).all() and usados == 100 + 170 and descartados == 0
    assert bfi == pytest.approx(1.0)
    assert tramos_continuos(np.isfinite(q)) == [(0, 100), (110, 280)]


def test_recesion_de_reservorio_lineal():
    k = 0.95
    fechas = pd.date_range("2001-05-01", periods=60, freq="D")
    q = 4.0 * k ** np.arange(60)
    rec = recesiones(q, np.zeros(60), fechas, min_dias=7, descartar=2)
    aj = ajuste_recesion(rec)
    assert aj["k_r"] == pytest.approx(k) and aj["tau_d"] == pytest.approx(-1 / np.log(k))
    assert aj["b"] == pytest.approx(1.0, abs=1e-9)                       # lineal: b = 1
    assert aj["a"] == pytest.approx(2 * (1 - k) / (1 + k), rel=1e-9)     # con q medio del paso


def test_lluvia_corta_la_recesion():
    fechas = pd.date_range("2001-05-01", periods=40, freq="D")
    q = 4.0 * 0.95 ** np.arange(40)
    P = np.zeros(40)
    P[::5] = 10.0                                          # llueve cada 5 días: ningún tramo de 7
    assert recesiones(q, P, fechas, min_dias=7).empty


def test_fecha_mitad_y_coeficiente():
    fechas = pd.date_range("2001-04-01", "2002-03-31", freq="D")
    q = np.ones(len(fechas))
    assert fecha_mitad_caudal(q, fechas)["dia_mitad"].iloc[0] == 183            # mitad de 365 días
    P = np.full(len(fechas), 2.0)
    q2 = q.copy()
    q2[:10] = np.nan                                       # días sin caudal: no entran ni q ni P
    assert coeficiente_escorrentia(q2, P) == pytest.approx(0.5)
