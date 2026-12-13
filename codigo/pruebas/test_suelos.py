"""Pruebas de codigo/suelos.py con los laboratorios 10 y 11 (Carsel y Parrish, 1988)."""
import pandas as pd
import pytest

from suelos import CARSEL, conductividad, psi_de_Se, saturacion_efectiva, theta


@pytest.fixture(scope="module")
def cp():
    return pd.read_csv(CARSEL).set_index("clase_textural_usda")


def vg(cp, clase):
    c = cp.loc[clase]
    return c["theta_r"], c["theta_s"], c["alpha_1_cm"], c["n"], c["Ks_cm_dia"]


@pytest.mark.parametrize("clase,th,se,k", [("Sand", 0.049, 0.011, 0.0000176), ("Loam", 0.242, 0.466, 0.0339),
                                           ("Clay", 0.365, 0.953, 0.0202)])
def test_laboratorio_10(cp, clase, th, se, k):
    tr, ts, a, n, Ks = vg(cp, clase)
    Se = saturacion_efectiva(100.0, a, n)
    assert round(float(theta(100.0, tr, ts, a, n)), 3) == th
    assert round(float(Se), 3) == se
    assert float(conductividad(Se, Ks, n)) == pytest.approx(k, rel=0.02)


def test_laboratorio_11_franco(cp):
    tr, ts, a, n, _ = vg(cp, "Loam")
    fc, wp = float(theta(330.0, tr, ts, a, n)), float(theta(15000.0, tr, ts, a, n))
    assert round(fc, 3) == 0.165 and round(wp, 3) == 0.088
    awc = (fc - wp) * 1000                                # mm por metro de suelo
    assert round(awc) == 77
    assert round(1.5 * awc) == 115                        # FC del laboratorio: 1.5 m de raíces


def test_psi_inverso(cp):
    _, _, a, n, _ = vg(cp, "Loam")
    assert float(psi_de_Se(saturacion_efectiva(250.0, a, n), a, n)) == pytest.approx(250.0)
