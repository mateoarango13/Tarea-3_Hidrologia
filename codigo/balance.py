"""Balance de masa INDEPENDIENTE de cada modelo (§3.6 y auditoría §3B.3).

Qué hace
  Recalcula el balance con las series GUARDADAS por codigo/simular.py, sin usar las variables
  internas del paso diario (W, U*, L*). Para cada compartimento y cada día:
      residual = ΔS − (Σ entradas − Σ salidas),   con ΔS = S(t) − S(t−1)
  y S(−1) = estado inicial guardado en df.attrs. Si el código que actualiza los estados
  tuviera un error de masa, este cálculo lo detectaría: no es cero por construcción.

Compartimentos
  M1:            S:   ΔS = P − E − q
  HBV (M2, M4):  SWE: ΔSWE = nevada − fusión                    (por banda y agregado)
                 SM:  ΔSM  = P_suelo − R − X − E                 (P_suelo = lluvia + fusión)
                 U:   ΔU   = R + X − D − q_r
                 L:   ΔL   = D − q_b
                 Nash (M2N): Δalmacén = q_r − q_r,transitado
                 Total: ΔS_total = P − E − q
  No hay pérdidas externas en los modelos (ni extracciones ni glaciares): todo residual distinto
  de cero sería error numérico o de código. La regulación real (embalse El Yeso y derechos de
  agua, ≈ 20 % del caudal medio) no está en el modelo y se discute en el informe.

Tolerancia explícita
  TOL_DIA = 1e-9 mm por día y compartimento (redondeo de punto flotante en láminas de hasta
  ~10³ mm) y TOL_ACUM = 1e-6 mm acumulados en 40 años.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TOL_DIA = 1.0e-9
TOL_ACUM = 1.0e-6


def _delta(serie: np.ndarray, inicial: float) -> np.ndarray:
    s = np.asarray(serie, float)
    return np.diff(np.concatenate([[float(inicial)], s]))


def _fila(nombre: str, residual: np.ndarray, entradas: float, salidas: float, s0: float, s1: float) -> dict:
    return {"compartimento": nombre, "S_inicial_mm": s0, "S_final_mm": s1, "entradas_mm": entradas,
            "salidas_mm": salidas, "dS_mm": s1 - s0, "residual_acumulado_mm": float(np.sum(residual)),
            "residual_max_abs_dia_mm": float(np.max(np.abs(residual))),
            "cierra": bool(np.max(np.abs(residual)) <= TOL_DIA and abs(np.sum(residual)) <= TOL_ACUM)}


def balance(df: pd.DataFrame, desde=None, hasta=None) -> pd.DataFrame:
    """Tabla de balance por compartimento (residuales diarios resumidos) en [desde, hasta]."""
    modelo = df.attrs["modelo"]
    ini = df.attrs["estados_iniciales"]
    pesos = np.asarray(df.attrs.get("pesos_unidades", [1.0]), float)
    res = residuales_diarios(df)
    m = np.ones(len(df), bool)
    if desde is not None:
        m &= df.index >= pd.Timestamp(desde)
    if hasta is not None:
        m &= df.index <= pd.Timestamp(hasta)
    idx = np.flatnonzero(m)
    i0, i1 = idx[0], idx[-1]

    def estado_previo(col: str, inicial: float) -> float:
        return float(inicial) if i0 == 0 else float(df[col].iloc[i0 - 1])

    filas = []
    if modelo == "M1":
        e = df["P"].to_numpy()[m].sum()
        s = (df["E"] + df["q"]).to_numpy()[m].sum()
        filas.append(_fila("S", res["S"][m], e, s, estado_previo("S", ini["S"]), float(df["S"].iloc[i1])))
        return pd.DataFrame(filas)

    swe0 = float(np.dot(pesos, ini["SWE"]))
    sm0 = float(np.dot(pesos, ini["SM"])) if np.ndim(ini["SM"]) else float(ini["SM"])
    u0 = float(np.dot(pesos, ini["U"])) if np.ndim(ini["U"]) else float(ini["U"])
    l0 = float(np.dot(pesos, ini["L"])) if np.ndim(ini["L"]) else float(ini["L"])
    col = lambda n: df[n].to_numpy()[m]  # noqa: E731
    filas.append(_fila("SWE (nieve)", res["SWE"][m], col("nevada").sum(), col("fusion").sum(),
                       estado_previo("SWE", swe0), float(df["SWE"].iloc[i1])))
    filas.append(_fila("SM (suelo)", res["SM"][m], col("entrada_liquida").sum(),
                       (col("R") + col("X") + col("E")).sum(), estado_previo("SM", sm0), float(df["SM"].iloc[i1])))
    filas.append(_fila("U (superior)", res["U"][m], (col("R") + col("X")).sum(), (col("D") + col("q_r")).sum(),
                       estado_previo("U", u0), float(df["U"].iloc[i1])))
    filas.append(_fila("L (inferior)", res["L"][m], col("D").sum(), col("q_b").sum(),
                       estado_previo("L", l0), float(df["L"].iloc[i1])))
    total_cols = ["SWE", "SM", "U", "L"] + (["almacen_transito"] if "almacen_transito" in df else [])
    total = df[total_cols].sum(axis=1).to_numpy()
    total0 = swe0 + sm0 + u0 + l0
    if "almacen_transito" in df:
        filas.append(_fila("Tránsito de Nash", res["transito"][m], col("q_r").sum(), col("q_r_transitado").sum(),
                           estado_previo("almacen_transito", 0.0), float(df["almacen_transito"].iloc[i1])))
    filas.append(_fila("Total", res["total"][m], col("P").sum(), (col("E") + col("q")).sum(),
                       total0 if i0 == 0 else float(total[i0 - 1]), float(total[i1])))
    return pd.DataFrame(filas)


def residuales_diarios(df: pd.DataFrame) -> dict:
    """Residual diario de cada compartimento (mm), calculado solo con las series guardadas."""
    modelo = df.attrs["modelo"]
    ini = df.attrs["estados_iniciales"]
    pesos = np.asarray(df.attrs.get("pesos_unidades", [1.0]), float)
    g = lambda n: df[n].to_numpy(float)  # noqa: E731
    if modelo == "M1":
        return {"S": _delta(g("S"), ini["S"]) - (g("P") - g("E") - g("q"))}

    out = {}
    # Nieve: agregada y por banda
    out["SWE"] = _delta(g("SWE"), np.dot(pesos, ini["SWE"])) - (g("nevada") - g("fusion"))
    for i in range(1, len(pesos) + 1):
        out[f"SWE_U{i}"] = _delta(g(f"SWE_U{i}"), ini["SWE"][i - 1]) - (g(f"nevada_U{i}") - g(f"fusion_U{i}"))
    agregado = not np.ndim(ini["SM"])
    sm0 = ini["SM"] if agregado else np.dot(pesos, ini["SM"])
    u0 = ini["U"] if agregado else np.dot(pesos, ini["U"])
    l0 = ini["L"] if agregado else np.dot(pesos, ini["L"])
    out["SM"] = _delta(g("SM"), sm0) - (g("entrada_liquida") - g("R") - g("X") - g("E"))
    out["U"] = _delta(g("U"), u0) - (g("R") + g("X") - g("D") - g("q_r"))
    out["L"] = _delta(g("L"), l0) - (g("D") - g("q_b"))
    if not agregado:
        for i in range(1, len(pesos) + 1):
            s = f"_U{i}"
            out["SM" + s] = _delta(g("SM" + s), ini["SM"][i - 1]) - (
                g("entrada_liquida" + s) - g("R" + s) - g("X" + s) - g("E" + s))
            out["U" + s] = _delta(g("U" + s), ini["U"][i - 1]) - (g("R" + s) + g("X" + s) - g("D" + s) - g("q_r" + s))
            out["L" + s] = _delta(g("L" + s), ini["L"][i - 1]) - (g("D" + s) - g("q_b" + s))
    total = g("SWE") + g("SM") + g("U") + g("L")
    total0 = np.dot(pesos, ini["SWE"]) + sm0 + u0 + l0
    if "almacen_transito" in df:
        out["transito"] = _delta(g("almacen_transito"), 0.0) - (g("q_r") - g("q_r_transitado"))
        total = total + g("almacen_transito")
    out["total"] = _delta(total, total0) - (g("P") - g("E") - g("q"))
    return out


def resumen(df: pd.DataFrame) -> dict:
    """Máximo residual diario y acumulado de cada compartimento; True si todo cierra."""
    r = residuales_diarios(df)
    tabla = {n: {"max_abs_dia": float(np.max(np.abs(v))), "acumulado": float(np.sum(v))} for n, v in r.items()}
    cierra = all(v["max_abs_dia"] <= TOL_DIA and abs(v["acumulado"]) <= TOL_ACUM for v in tabla.values())
    return {"cierra": cierra, "compartimentos": tabla, "tol_dia_mm": TOL_DIA, "tol_acumulada_mm": TOL_ACUM}
