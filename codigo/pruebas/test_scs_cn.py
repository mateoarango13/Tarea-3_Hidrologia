"""Pruebas del módulo C (codigo/scs_cn.py) con los laboratorios 7 y 8 del enunciado."""
import numpy as np
import pytest

from scs_cn import (bloques_alternos, cn_condicion, hu_triangular, idf_laboratorio, idf_tarea2, pe_acumulada,
                    pulso_unico, tormenta)


def test_laboratorio_7_pulso_unico():
    r = pulso_unico(100.0, 75.0, 100.0, 4.0)
    assert round(r["Pe_mm"], 2) == 41.14
    assert round(r["Qp_m3s"], 2) == 213.99
    assert round(r["volumen_m3"]) == pytest.approx(4113715, abs=1)


def test_laboratorio_8_tormenta_desde_la_idf():
    bloques = bloques_alternos(idf_laboratorio, T=25, duracion_h=6, dt_h=0.5, posicion=0.5)
    r = tormenta(bloques, CN=75, A_km2=100, Tp_h=3, dt_h=0.5)
    assert round(r["P_total_mm"], 1) == 120.9
    assert round(r["Pe_total_mm"], 1) == 57.3
    assert round(r["Pe_sobre_P"], 2) == 0.47
    assert round(r["Ia_mm"], 1) == 16.9
    assert round(r["Qp_m3s"], 1) == 341.1
    assert r["t_pico_h"] == pytest.approx(6.5)
    assert round(r["razon_volumen"], 3) == 1.000


def test_bloques_conservan_la_lamina_de_la_idf():
    b = bloques_alternos(idf_laboratorio, T=25, duracion_h=6, dt_h=0.5, posicion=0.5)
    assert b.sum() == pytest.approx(idf_laboratorio(360, 25) * 6.0)
    assert np.argmax(b) == 6 and (b > 0).all()


def test_sin_escorrentia_bajo_la_abstraccion_inicial():
    assert pe_acumulada(10.0, 75) == 0.0          # Ia = 16.9 mm
    assert pe_acumulada(16.0, 75) == 0.0


def test_condicion_antecedente():
    assert cn_condicion(75, "I") < 75 < cn_condicion(75, "III")
    assert cn_condicion(75, "III") == pytest.approx(23 * 75 / (10 + 0.13 * 75))
    assert pe_acumulada(100, cn_condicion(75, "III")) > pe_acumulada(100, 75) > pe_acumulada(100, cn_condicion(75, "I"))


def test_hidrograma_unitario_tiene_volumen_de_un_mm():
    u, info = hu_triangular(A_km2=2.06, Tp_h=0.5, dt_h=1 / 6)
    assert u.sum() * (1 / 6) * 3600 == pytest.approx(2.06 * 1e3, rel=1e-12)
    assert abs(info["factor_volumen_HU"] - 1.0) < 0.02
    assert info["Tb_h"] == pytest.approx(2.67 * 0.5)


def test_idf_tarea2_rango_de_validez():
    assert idf_tarea2(60, 10) > idf_tarea2(60, 2) > 0
    with pytest.raises(ValueError):
        idf_tarea2(5, 10)
