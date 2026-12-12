"""Pruebas de los modelos (§3A.4) y valores de los laboratorios del enunciado.

Laboratorios (valores que muestra el enunciado)
  - Lab 1 (§3.1): tormenta de 50 mm el día 1, S0 = 0, ETp = 2 mm/d, k = 0.2, Sc = 50 mm,
    30 días → Q acumulado 41.36 mm, ET 8.62 mm, S final 0.02 mm.
  - Lab 2 (§3.2): P = 80 mm, SM/FC = 0.5, β = 2 → R = 20.00 mm.
  - Lab 4 (§3A.2): S = 40, P = 30, ETp = 4, k = 0.2, Sc = 100 → E = 2.8, q = 13.44, S = 53.76.
  - Lab 6 (§4.1): n = 3, k = 1 d → tiempo al pico 2.00 d, tiempo medio 3.00 d.

Pruebas mínimas de §3A.4
  1. Sin lluvia, sin ET y sin almacenamiento: no aparece agua.
  2. Sin lluvia ni ET: el caudal sale de la disminución del almacenamiento.
  3. ETp mayor que el agua disponible: ningún estado ni flujo negativo.
  4. El mismo pulso sobre suelo seco y húmedo: el húmedo responde más (HBV).
  5. PERC = 0: el reservorio inferior no recibe recarga.
  6. Unidades idénticas reproducen M2 (M4a) y λ·AWC = FC reproduce M4a (M4b).
Además: el balance independiente cierra con los forzamientos reales y el camino por lotes
(calibración) da el mismo caudal que la corrida individual (validación).
"""
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import gamma as gamma_fn

from balance import resumen
from lectura import forzamientos_sinteticos, leer_forzamientos
from modelos import paso_hbv, paso_m1, paso_nieve
from nash import almacen_transito, pesos_nash, tiempo_al_pico, tiempo_medio, transitar
from simular import MODELOS, Simulador, parametros_de, simular

PAR = {"Sc": 200.0, "k": 0.05, "FC": 250.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.3, "k2": 0.05,
       "TT": 0.0, "CFMAX": 4.0, "lambda": 1.0, "n_nash": 2.5, "k_nash": 1.5}


def par_de(modelo, **cambios):
    p = {n: PAR[n] for n in parametros_de(modelo)}
    p.update(cambios)
    return p


@pytest.fixture(scope="module")
def F_real():
    return leer_forzamientos()


# ------------------------------------------------------------------ laboratorios
def test_lab4_un_paso_de_m1():
    S, f = paso_m1(40.0, 30.0, 4.0, {"k": 0.2, "Sc": 100.0})
    assert f["E"] == pytest.approx(2.8)
    assert f["q"] == pytest.approx(13.44)
    assert S == pytest.approx(53.76)


def test_lab1_memoria_de_m1():
    P = np.zeros(30)
    P[0] = 50.0
    df = simular("M1", forzamientos_sinteticos(P, np.full(30, 2.0)), {"k": 0.2, "Sc": 50.0})
    assert round(df["q"].sum(), 2) == 41.36
    assert round(df["E"].sum(), 2) == 8.62
    assert round(df["S"].iloc[-1], 2) == 0.02
    assert df["q"].sum() + df["E"].sum() + df["S"].iloc[-1] == pytest.approx(50.0, abs=1e-12)


def test_lab2_recarga_hbv():
    _, _, _, f = paso_hbv(SM=50.0, U=0.0, L=0.0, P=80.0, ETp=0.0,
                          par={"FC": 100.0, "beta": 2.0, "LP": 0.7, "PERC": 0.0, "k1": 0.0, "k2": 0.0})
    assert f["R"] == pytest.approx(20.0)


def test_lab6_nash_tiempos():
    assert tiempo_al_pico(3, 1) == pytest.approx(2.0)
    assert tiempo_medio(3, 1) == pytest.approx(3.0)


# ------------------------------------------------------------------ Nash
@pytest.mark.parametrize("n,k", [(1.0, 0.5), (3.0, 1.0), (2.5, 1.5), (8.0, 4.0)])
def test_nash_pesos_integrados_y_normalizados(n, k):
    w, info = pesos_nash(n, k)
    assert w.sum() == pytest.approx(1.0, abs=1e-14)
    assert (w >= 0).all()
    assert info["masa_truncada"] <= info["tol"]
    # cada peso es la INTEGRAL de h en [j, j+1] (no una muestra puntual de h)
    h = lambda t: (t / k) ** (n - 1) * np.exp(-t / k) / (k * gamma_fn(n))  # noqa: E731
    for j in range(5):
        integral = quad(h, j, j + 1)[0]
        assert w[j] * (1 - info["masa_truncada"]) == pytest.approx(integral, rel=1e-7, abs=1e-12)


def test_nash_conserva_volumen():
    rng = np.random.default_rng(0)
    q_r = rng.gamma(0.5, 4.0, 1000)
    q_r[-100:] = 0.0                      # al final, el tránsito se vacía
    w, _ = pesos_nash(3.0, 2.0)
    q_out = transitar(q_r, w)
    almacen = almacen_transito(q_r, q_out)
    assert q_out.sum() == pytest.approx(q_r.sum(), rel=1e-9)
    assert (almacen >= -1e-12).all()
    assert almacen[-1] == pytest.approx(0.0, abs=1e-6)


def test_nash_solo_transita_la_descarga_rapida(F_real):
    sin = simular("M2", F_real, par_de("M2"))
    con = simular("M2N", F_real, par_de("M2N"))
    assert np.array_equal(sin["q_b"].to_numpy(), con["q_b"].to_numpy())
    assert np.array_equal(sin["q"].to_numpy(), con["q_sin_transito"].to_numpy())
    assert not np.allclose(sin["q"].to_numpy(), con["q"].to_numpy())


# ------------------------------------------------------------------ §3A.4
@pytest.mark.parametrize("modelo", MODELOS)
def test_sin_lluvia_ni_et_ni_almacenamiento_no_aparece_agua(modelo):
    F = forzamientos_sinteticos(np.zeros(200), np.zeros(200))
    df = simular(modelo, F, par_de(modelo), estados0={"S": 0.0, "SM": 0.0, "U": 0.0, "L": 0.0, "SWE": 0.0})
    assert (df["q"] == 0).all()
    estados = [c for c in df.columns if c.split("_")[0] in ("S", "SM", "U", "L", "SWE")]
    assert (df[estados] == 0).all().all()


@pytest.mark.parametrize("modelo", ["M1", "M2", "M4a", "M4b"])
def test_el_caudal_sale_del_almacenamiento(modelo):
    F = forzamientos_sinteticos(np.zeros(400), np.zeros(400))
    e0 = {"S": 80.0, "SM": 100.0, "U": 30.0, "L": 60.0, "SWE": 0.0}
    df = simular(modelo, F, par_de(modelo), estados0=e0)
    if modelo == "M1":
        inicial, final = 80.0, df["S"].iloc[-1]
    else:
        inicial = 100.0 + 30.0 + 60.0
        final = (df["SM"] + df["U"] + df["L"]).iloc[-1]
        assert df["E"].sum() == 0.0
    assert df["q"].sum() == pytest.approx(inicial - final, abs=1e-10)
    assert df["q"].sum() > 0


@pytest.mark.parametrize("modelo", MODELOS)
def test_etp_mayor_que_el_agua_no_produce_negativos(modelo):
    rng = np.random.default_rng(1)
    P = np.where(rng.random(500) < 0.1, rng.gamma(1.0, 5.0, 500), 0.0)
    F = forzamientos_sinteticos(P, np.full(500, 50.0), T=rng.normal(2.0, 6.0, 500))
    df = simular(modelo, F, par_de(modelo, **({"Sc": 10.0} if modelo == "M1" else {})))
    flujos = df.drop(columns=[c for c in df.columns if c.startswith("FC")])
    assert (flujos.to_numpy() >= 0).all()
    assert (df["E"] <= df["ETp"] + 1e-12).all()


def test_mismo_pulso_suelo_seco_y_humedo():
    par = {"FC": 200.0, "beta": 2.0, "LP": 0.7, "PERC": 1.0, "k1": 0.3, "k2": 0.05}
    secos = paso_hbv(SM=20.0, U=0.0, L=0.0, P=40.0, ETp=0.0, par=par)[3]
    humedos = paso_hbv(SM=180.0, U=0.0, L=0.0, P=40.0, ETp=0.0, par=par)[3]
    assert humedos["R"] > 10 * secos["R"]
    assert humedos["q"] > secos["q"]


@pytest.mark.parametrize("modelo", ["M2", "M4a", "M4b"])
def test_perc_cero_no_recarga_el_reservorio_inferior(modelo, F_real):
    df = simular(modelo, F_real, par_de(modelo, PERC=0.0), estados0={"L": 0.0})
    assert (df["D"] == 0).all()
    assert (df["L"] == 0).all()
    assert (df["q_b"] == 0).all()


def test_unidades_identicas_reproducen_m2():
    rng = np.random.default_rng(2)
    n = 3 * 365
    P = np.where(rng.random(n) < 0.3, rng.gamma(0.8, 8.0, n), 0.0)
    T = 8.0 + 10.0 * np.sin(2 * np.pi * np.arange(n) / 365) + rng.normal(0, 3, n)
    ETp = np.clip(3.0 + 2.0 * np.sin(2 * np.pi * np.arange(n) / 365), 0, None)
    F = forzamientos_sinteticos(P, ETp, T=T, AWC=np.full(5, 250.0))
    m2 = simular("M2", F, par_de("M2"))["q"].to_numpy()
    m4a = simular("M4a", F, par_de("M4a"))["q"].to_numpy()
    m4b = simular("M4b", F, par_de("M4b", **{"lambda": 1.0}))["q"].to_numpy()   # λ·250 = FC = 250
    assert np.allclose(m4a, m2, rtol=0, atol=1e-12)
    assert np.allclose(m4b, m4a, rtol=0, atol=1e-12)


# ------------------------------------------------------------------ nieve
def test_nieve_acumula_bajo_el_umbral_y_funde_sobre_el():
    par = {"TT": 0.0, "CFMAX": 3.0}
    SWE, f = paso_nieve(0.0, 10.0, -5.0, par)
    assert (SWE, f["nevada"], f["lluvia"], f["fusion"]) == (10.0, 10.0, 0.0, 0.0)
    SWE, f = paso_nieve(SWE, 0.0, 2.0, par)            # funde 3·2 = 6 mm
    assert (SWE, f["fusion"]) == (pytest.approx(4.0), pytest.approx(6.0))
    SWE, f = paso_nieve(SWE, 5.0, 20.0, par)           # no puede fundir más de lo que hay
    assert SWE == 0.0 and f["fusion"] == pytest.approx(4.0) and f["entrada_liquida"] == pytest.approx(9.0)


# ------------------------------------------------------------------ balance y mismo simulador
@pytest.mark.parametrize("modelo", MODELOS)
def test_balance_independiente_cierra_con_datos_reales(modelo, F_real):
    r = resumen(simular(modelo, F_real, par_de(modelo)))
    assert r["cierra"], r["compartimentos"]


@pytest.mark.parametrize("modelo", MODELOS)
def test_lote_y_corrida_individual_dan_el_mismo_caudal(modelo, F_real):
    p = par_de(modelo)
    uno = simular(modelo, F_real, p)["q"].to_numpy()
    otros = dict(p)
    otros[parametros_de(modelo)[0]] = p[parametros_de(modelo)[0]] * 1.3
    lote = Simulador(modelo, F_real).lote({n: np.array([p[n], otros[n], p[n]]) for n in p})
    assert lote.shape == (3, F_real.n_dias)
    assert np.allclose(lote[0], uno, rtol=0, atol=1e-12)
    assert np.array_equal(lote[0], lote[2])
    assert not np.allclose(lote[1], uno)


@pytest.mark.parametrize("cambio", [{"FC": 0.0}, {"k1": 1.5}, {"LP": -0.1}])
def test_parametros_fuera_de_los_supuestos_se_rechazan(cambio):
    F = forzamientos_sinteticos(np.ones(10), np.ones(10))
    with pytest.raises(ValueError):
        simular("M2", F, par_de("M2", **cambio))


def test_falta_un_parametro():
    F = forzamientos_sinteticos(np.ones(10), np.ones(10))
    p = par_de("M2")
    p.pop("beta")
    with pytest.raises(KeyError):
        simular("M2", F, p)


# ------------------------------------------------------------------ ciclos de calentamiento (spin-up)
@pytest.mark.parametrize("modelo", ["M1", "M2", "M4b"])
def test_ciclos_de_calentamiento_mismo_simulador_y_balance(modelo, F_real):
    p = par_de(modelo)
    sim = Simulador(modelo, F_real, ciclos_calentamiento=2)
    df = sim(p)
    lote = sim.lote({n: np.array([v, v]) for n, v in p.items()})
    assert np.allclose(lote[0], df["q"].to_numpy(), rtol=0, atol=1e-12)
    assert resumen(df)["cierra"]
    sin = Simulador(modelo, F_real)(p)
    assert not np.array_equal(sin["q"].to_numpy()[:30], df["q"].to_numpy()[:30])   # cambia el inicio
    assert np.allclose(sin["q"].to_numpy()[-365:], df["q"].to_numpy()[-365:], atol=1e-6)  # no el final
