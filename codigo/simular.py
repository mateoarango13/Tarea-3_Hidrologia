"""Simulación de la serie completa (§3A.1): recorre los días llamando al paso diario.

Modelos
  M1   Reservorio lineal agregado (§3.1). Sin nieve (decisión D2: la nieve va solo en HBV).
       Forzamiento: P y ETo de la cuenca.
  M2   HBV agregado (§3.2) con nieve grado-día por banda de elevación (decisión D2).
       - La nieve corre en las 5 unidades, con la P y la T de cada una.
       - La entrada líquida (lluvia + fusión) se pondera por área (A_i/A) y alimenta un solo
         suelo (SM, U, L) con la ETo de la cuenca.
  M4a  HBV semidistribuido homogéneo (§3.4). En cada unidad corren nieve + HBV con su P, T y ETo
       y los mismos 8 parámetros. q = Σ (A_i/A)·q_i: se suman volúmenes, no láminas (§6.0).
  M4b  Como M4a, pero con FC_i = λ·AWC_i (AWC 0–1 m de HiHydroSoil); λ reemplaza a FC.
  Nash Opción para M2 (§4.1), «M2N»: transita solo q_r con los pesos integrados de codigo/nash.py.

Parámetros (nombres de parametros/rangos.yaml)
  M1: Sc, k.   M2 y M4a: FC, beta, LP, PERC, k1, k2, TT, CFMAX.   M4b: lambda en lugar de FC.
  Opcionales: fETp (multiplicador de la ETo; 1 si no se da), n_nash y k_nash (con Nash).

Estados iniciales por defecto (ESTADOS0)
  S = 0 (M1); SWE = 0 (1-ene-1980, verano); SM = 0.5·FC; U = 0; L = 0. El calentamiento
  (codigo/protocolo.py) borra su efecto; codigo/calentamiento.py verifica que alcance (§5.1).
  Ningún estado se inicializa con caudal observado (§5.1 y §3B.3).

Un solo simulador para calibrar y validar (§3A.1 y §3B.3)
  - simular(...) corre UN conjunto de parámetros y devuelve un DataFrame con TODOS los estados y
    flujos diarios (§3A.1 y §6.0). Los estados iniciales quedan en df.attrs.
  - Simulador.lote(...) corre una población de S conjuntos a la vez (evolución diferencial
    vectorizada). Usa la MISMA función _nucleo y las mismas funciones de paso que simular();
    solo guarda q para ahorrar memoria. calibrar.py comprueba que ambos caminos den la misma
    métrica.
"""
from __future__ import annotations

import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Mapping

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lectura import Forzamientos, leer_forzamientos  # noqa: E402
from modelos import paso_hbv, paso_m1, paso_nieve  # noqa: E402
from nash import almacen_transito, pesos_nash, transitar  # noqa: E402

HBV = ("FC", "beta", "LP", "PERC", "k1", "k2")
NIEVE = ("TT", "CFMAX")
NASH = ("n_nash", "k_nash")
PARAMETROS = {
    "M1": ("Sc", "k"),
    "M2": HBV + NIEVE,
    "M4a": HBV + NIEVE,
    "M4b": ("lambda",) + HBV[1:] + NIEVE,
}
OPCIONALES = {"fETp": 1.0}
ESTADOS0 = {"S": 0.0, "SWE": 0.0, "SM_rel": 0.5, "U": 0.0, "L": 0.0}
MODELOS = ("M1", "M2", "M2N", "M4a", "M4b")
DIAS_CICLO = 366           # 1980 es bisiesto: el ciclo cubre 1980-01-01 a 1980-12-31


def _base(modelo: str) -> tuple[str, bool]:
    if modelo not in MODELOS:
        raise ValueError(f"modelo desconocido: {modelo} (válidos: {MODELOS})")
    return ("M2", True) if modelo == "M2N" else (modelo, False)


def parametros_de(modelo: str) -> tuple:
    base, con_nash = _base(modelo)
    return PARAMETROS[base] + (NASH if con_nash else ())


def _como_arreglos(par: Mapping, modelo: str) -> tuple[dict, int]:
    """Parámetros como arreglos (S,). Exige todos los del modelo; los opcionales toman su valor por defecto."""
    faltan = [n for n in parametros_de(modelo) if n not in par]
    if faltan:
        raise KeyError(f"faltan parámetros de {modelo}: {faltan}")
    arr = {n: np.atleast_1d(np.asarray(v, dtype=float)) for n, v in par.items()}
    for n, v in OPCIONALES.items():
        arr.setdefault(n, np.atleast_1d(float(v)))
    S = max(a.size for a in arr.values())
    for n, a in arr.items():
        if a.size == 1:
            arr[n] = np.full(S, a.item())
        elif a.size != S:
            raise ValueError(f"el parámetro {n} tiene {a.size} valores y otros tienen {S}")
        if not np.isfinite(arr[n]).all():
            raise ValueError(f"el parámetro {n} no es finito")
    positivos = [n for n in ("Sc", "FC", "LP", "lambda", "n_nash", "k_nash") if n in arr]
    for n in positivos:
        if (arr[n] <= 0).any():
            raise ValueError(f"{n} debe ser positivo (§3A.2)")
    for n in ("k", "k1", "k2"):
        if n in arr and ((arr[n] < 0) | (arr[n] > 1)).any():
            raise ValueError(f"{n} debe estar entre 0 y 1 (§3A.2)")
    return arr, S


def _ponderar(x: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Σ_i w_i·x[..., i] con un orden fijo de sumas: da lo mismo para 1 o para S conjuntos."""
    acc = x[..., 0] * w[0]
    for i in range(1, len(w)):
        acc = acc + x[..., i] * w[i]
    return acc


def _inicial(valor, forma) -> np.ndarray:
    return np.broadcast_to(np.asarray(valor, dtype=float), forma).astype(float).copy()


def _nucleo(modelo: str, F: Forzamientos, par: dict, estados0: Mapping | None, todo: bool) -> dict:
    """Recorre la serie con el paso diario. par: arreglos (S,). Devuelve series (T, S) o (T, S, U)."""
    base, con_nash = _base(modelo)
    T_, U_ = F.n_dias, F.n_unidades
    S_ = len(next(iter(par.values())))
    e0 = {**ESTADOS0, **dict(estados0 or {})}
    fETp = par["fETp"]
    out: dict[str, np.ndarray] = {"q": np.empty((T_, S_))}

    if base == "M1":
        S = _inicial(e0["S"], (S_,))
        out["_ini"] = {"S": S.copy()}
        p = {"k": par["k"], "Sc": par["Sc"]}
        if todo:
            for n in ("P", "ETp", "W", "E", "S"):
                out[n] = np.empty((T_, S_))
        for t in range(T_):
            ETp_t = fETp * F.ETp[t]
            S, f = paso_m1(S, F.P[t], ETp_t, p)
            out["q"][t] = f["q"]
            if todo:
                out["P"][t] = F.P[t]
                out["ETp"][t] = ETp_t
                out["W"][t] = f["W"]
                out["E"][t] = f["E"]
                out["S"][t] = S
        out["_fin"] = {"S": S.copy()}
        return out

    agregado = base == "M2"
    forma = (S_,) if agregado else (S_, U_)
    pn = {"TT": par["TT"][:, None], "CFMAX": par["CFMAX"][:, None]}
    if agregado:
        ph = {n: par[n] for n in HBV}
        fE = fETp
    else:
        ph = {n: par[n][:, None] for n in HBV[1:]}
        ph["FC"] = (par["FC"][:, None] * np.ones((1, U_)) if base == "M4a"
                    else par["lambda"][:, None] * F.AWC_u[None, :])
        fE = fETp[:, None]
    SWE = _inicial(e0["SWE"], (S_, U_))
    SM = _inicial(e0["SM"], forma) if "SM" in e0 else e0["SM_rel"] * ph["FC"] * np.ones(forma)
    U = _inicial(e0["U"], forma)
    L = _inicial(e0["L"], forma)
    out["_ini"] = {"SWE": SWE.copy(), "SM": SM.copy(), "U": U.copy(), "L": L.copy(),
                   "FC": np.broadcast_to(ph["FC"], forma).copy()}

    nieve_vars = ("nevada", "lluvia", "fusion", "entrada_liquida", "SWE")
    hbv_vars = ("R", "X", "E", "D", "q_r", "q_b", "SM", "U", "L")
    if todo:
        for n in nieve_vars:
            out[n] = np.empty((T_, S_, U_))
        for n in hbv_vars + ("P_suelo", "ETp", "q_unidad"):
            out[n] = np.empty((T_,) + forma)
    elif con_nash:
        out["q_r"] = np.empty((T_, S_))
        out["q_b"] = np.empty((T_, S_))

    w = F.w_u
    for t in range(T_):
        SWE, fn = paso_nieve(SWE, F.P_u[t], F.T_u[t], pn)
        if agregado:
            P_suelo = _ponderar(fn["entrada_liquida"], w)
            ETp_t = fE * F.ETp[t]
        else:
            P_suelo = fn["entrada_liquida"]
            ETp_t = fE * F.ETp_u[t]
        SM, U, L, fh = paso_hbv(SM, U, L, P_suelo, ETp_t, ph)
        out["q"][t] = fh["q"] if agregado else _ponderar(fh["q"], w)
        if todo:
            for n in nieve_vars[:-1]:
                out[n][t] = fn[n]
            out["SWE"][t] = SWE
            for n in ("R", "X", "E", "D", "q_r", "q_b"):
                out[n][t] = fh[n]
            out["SM"][t], out["U"][t], out["L"][t] = SM, U, L
            out["P_suelo"][t] = P_suelo
            out["ETp"][t] = ETp_t
            out["q_unidad"][t] = fh["q"]
        elif con_nash:
            out["q_r"][t] = fh["q_r"] if agregado else _ponderar(fh["q_r"], w)
            out["q_b"][t] = fh["q_b"] if agregado else _ponderar(fh["q_b"], w)

    out["_fin"] = {"SWE": SWE.copy(), "SM": SM.copy(), "U": U.copy(), "L": L.copy()}
    if con_nash:
        q_r = out["q_r"] if (agregado or not todo) else _ponderar(out["q_r"], w)
        q_b = out["q_b"] if (agregado or not todo) else _ponderar(out["q_b"], w)
        q_r_out = np.empty_like(q_r)
        out["_nash"] = []
        for s in range(S_):
            pesos, info = pesos_nash(float(par["n_nash"][s]), float(par["k_nash"][s]))
            q_r_out[:, s] = transitar(q_r[:, s], pesos)
            out["_nash"].append(info)
        out["q_r_transitado"] = q_r_out
        out["almacen_transito"] = almacen_transito(q_r, q_r_out)
        out["q_sin_transito"] = out["q"].copy()
        out["q"] = q_r_out + q_b
    return out


def _a_dataframe(modelo: str, F: Forzamientos, par: dict, res: dict) -> pd.DataFrame:
    """Serie de UN conjunto de parámetros (S = 1) con todos los estados y flujos."""
    base, con_nash = _base(modelo)
    c = {}
    if base == "M1":
        for n in ("P", "ETp", "W", "E", "q", "S"):
            c[n] = res[n][:, 0]
    else:
        w = F.w_u
        agregado = base == "M2"
        c["P"] = _ponderar(F.P_u, w)                    # P que recibe el modelo (Σ w_i P_i)
        for n in ("nevada", "lluvia", "fusion", "entrada_liquida", "SWE"):
            c[n] = _ponderar(res[n][:, 0, :], w)
        if agregado:
            c["ETp"] = res["ETp"][:, 0]
            for n in ("R", "X", "E", "D", "q_r", "q_b", "SM", "U", "L"):
                c[n] = res[n][:, 0]
            FC = float(res["_ini"]["FC"][0])
            c["FC"] = np.full(F.n_dias, FC)
        else:
            c["ETp"] = _ponderar(res["ETp"][:, 0, :], w)
            for n in ("R", "X", "E", "D", "q_r", "q_b", "SM", "U", "L"):
                c[n] = _ponderar(res[n][:, 0, :], w)
            c["FC"] = np.full(F.n_dias, float(_ponderar(res["_ini"]["FC"][0], w)))
        c["SM_rel"] = c["SM"] / c["FC"]
        c["q"] = res["q"][:, 0]
        for i, nom in enumerate(F.nombres_u, start=1):
            for n in ("nevada", "lluvia", "fusion", "entrada_liquida", "SWE"):
                c[f"{n}_U{i}"] = res[n][:, 0, i - 1]
            if not agregado:
                for n in ("R", "X", "E", "D", "q_r", "q_b", "SM", "U", "L", "ETp"):
                    c[f"{n}_U{i}"] = res[n][:, 0, i - 1]
                c[f"q_U{i}"] = res["q_unidad"][:, 0, i - 1]
                c[f"FC_U{i}"] = np.full(F.n_dias, float(res["_ini"]["FC"][0, i - 1]))
        if con_nash:
            c["q_r_transitado"] = res["q_r_transitado"][:, 0]
            c["almacen_transito"] = res["almacen_transito"][:, 0]
            c["q_sin_transito"] = res["q_sin_transito"][:, 0]
    df = pd.DataFrame(c, index=pd.Index(F.fechas, name="fecha"))
    ini = {n: (v[0].tolist() if np.ndim(v[0]) else float(v[0])) for n, v in res["_ini"].items()}
    df.attrs = {"modelo": modelo, "parametros": {n: float(v[0]) for n, v in par.items()},
                "estados_iniciales": ini, "pesos_unidades": F.w_u.tolist(),
                "unidades": list(F.nombres_u)}
    if con_nash:
        df.attrs["nash"] = res["_nash"][0]
    return df


def simular(modelo: str, forzamientos: Forzamientos, par: Mapping, estados0: Mapping | None = None) -> pd.DataFrame:
    """Corre UN conjunto de parámetros y devuelve todas las series diarias (columna 'q' en mm/d)."""
    arr, S = _como_arreglos(par, modelo)
    if S != 1:
        raise ValueError("simular() corre un solo conjunto de parámetros; use Simulador.lote()")
    res = _nucleo(modelo, forzamientos, arr, estados0, todo=True)
    return _a_dataframe(modelo, forzamientos, arr, res)


def recortar(F: Forzamientos, n_dias: int) -> Forzamientos:
    """Los primeros n_dias de los forzamientos (para los ciclos de calentamiento)."""
    corte = {c: getattr(F, c)[:n_dias] for c in ("P", "T", "ETp", "P_u", "T_u", "ETp_u")}
    return replace(F, fechas=F.fechas[:n_dias], **corte)


def estados_tras_ciclos(modelo: str, F: Forzamientos, arr: dict, estados0: Mapping | None, ciclos: int) -> dict:
    """Spin-up: repite `ciclos` veces el primer año (1980-01-01 a 1980-12-31, un ciclo anual completo)
    llevando los estados de un ciclo al siguiente. Devuelve estados absolutos por conjunto.
    Con ciclos = 0 devuelve estados0 sin cambios."""
    if ciclos <= 0:
        return dict(estados0 or {})
    anio = recortar(F, DIAS_CICLO)
    e = dict(estados0 or {})
    for _ in range(ciclos):
        e = _nucleo(modelo, anio, arr, e, todo=False)["_fin"]
    return e


class Simulador:
    """Simulador de un modelo con sus forzamientos y estados iniciales fijos. Nunca ve el caudal observado.

    ciclos_calentamiento: número de repeticiones del año 1980 ANTES de la corrida (spin-up). 0 = no
    se repite nada: el calentamiento es solo el del protocolo (1980-01-01 a 1981-03-31). La decisión
    se fija en parametros/protocolo.yaml (calentamiento.ciclos_previos) antes de calibrar.
    """
    vectorizado = True

    def __init__(self, modelo: str, forzamientos: Forzamientos | None = None, estados0: Mapping | None = None,
                 ciclos_calentamiento: int = 0):
        _base(modelo)
        self.modelo = modelo
        self.F = forzamientos if forzamientos is not None else leer_forzamientos()
        self.estados0 = dict(estados0 or {})
        self.ciclos = int(ciclos_calentamiento)
        self.parametros = parametros_de(modelo)

    def __call__(self, par: Mapping) -> pd.DataFrame:
        arr, _ = _como_arreglos(par, self.modelo)
        e0 = estados_tras_ciclos(self.modelo, self.F, arr, self.estados0, self.ciclos)
        df = simular(self.modelo, self.F, par, e0)
        df.attrs["ciclos_calentamiento"] = self.ciclos
        return df

    def lote(self, par: Mapping) -> np.ndarray:
        """q (mm/d) de S conjuntos a la vez: arreglo (S, T). Mismo núcleo que __call__."""
        arr, _ = _como_arreglos(par, self.modelo)
        e0 = estados_tras_ciclos(self.modelo, self.F, arr, self.estados0, self.ciclos)
        return _nucleo(self.modelo, self.F, arr, e0, todo=False)["q"].T


def ciclos_del_protocolo() -> int:
    """calentamiento.ciclos_previos de parametros/protocolo.yaml (0 si no está)."""
    import yaml
    ruta = Path(__file__).resolve().parents[1] / "parametros" / "protocolo.yaml"
    with open(ruta, encoding="utf-8") as f:
        prot = yaml.safe_load(f)
    return int((prot.get("calentamiento") or {}).get("ciclos_previos", 0))


def simulador_para(modelo: str, forzamientos: Forzamientos | None = None, estados0: Mapping | None = None,
                   ciclos_calentamiento: int | None = None) -> Simulador:
    """Contrato con codigo/correr_calibraciones.py (ver REVISION_AVANCE_T3.md, sección 4).

    Si no se dan ciclos, se leen del protocolo: así calibración, validación y experimentos usan
    siempre el mismo calentamiento.
    """
    ciclos = ciclos_del_protocolo() if ciclos_calentamiento is None else ciclos_calentamiento
    return Simulador(modelo, forzamientos, estados0, ciclos)


def _medir():
    """Mide el tiempo de una corrida y de una población (para elegir el presupuesto de DE)."""
    F = leer_forzamientos()
    par = {"Sc": 200.0, "k": 0.05, "FC": 250.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.3, "k2": 0.05,
           "TT": 0.0, "CFMAX": 4.0, "lambda": 1.0, "n_nash": 2.0, "k_nash": 1.0}
    print(f"{F.n_dias} días, {F.n_unidades} unidades")
    for modelo in MODELOS:
        p = {n: par[n] for n in parametros_de(modelo)}
        t0 = time.perf_counter()
        simular(modelo, F, p)
        t1 = time.perf_counter()
        sim = Simulador(modelo, F)
        S = 120
        sim.lote({n: np.full(S, v) for n, v in p.items()})
        t2 = time.perf_counter()
        print(f"{modelo:4s}: una corrida completa {t1 - t0:5.2f} s · población de {S}: {t2 - t1:5.2f} s "
              f"({1000 * (t2 - t1) / S:.1f} ms por conjunto)")


if __name__ == "__main__":
    _medir()
