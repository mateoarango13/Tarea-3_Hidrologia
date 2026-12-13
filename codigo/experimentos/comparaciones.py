"""Comparación científica entre configuraciones (§6.4).

Partes y la hipótesis que exige cada una (§3B.2)
  M1_M2  (hipotesis/A2_*.md, Mateo): ¿qué aporta la complejidad de los procesos?
         V1_M1 frente a V1_M2: métricas en A y B, número de parámetros, costo, balance, ciclo
         mensual y hidrograma de la temporada de deshielo de un año de B.
  M2_M4  (hipotesis/B1_*.md, Bryan):
         - ¿qué aporta la heterogeneidad del forzamiento? V1_M2 frente a V1_M4a recalibrado y frente
           a M4a con los parámetros de V1_M2 SIN reajuste (aísla el efecto del forzamiento);
         - ¿qué aporta la información de suelos? V1_M4b (FC_i = λ·AWC_i) frente a una versión
           homogénea con FC = Σ (A_i/A)·λ·AWC_i y los demás parámetros de V1_M4b, antes de
           recalibrar; y frente a V1_M4a recalibrado;
         - aporte de cada unidad al caudal (volúmenes, no láminas) y régimen de nieve por unidad.
La comparación M2 con y sin Nash está en transito_nash.py.

Uso: python codigo/experimentos/comparaciones.py [--parte M1_M2 M2_M4] [--prueba ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (argumentos, cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis, guardar_fusionando,  # noqa: E402
                   observado)
from balance import resumen as resumen_balance  # noqa: E402
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from firmas import ciclo_mensual  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from metricas import calcular_todas  # noqa: E402
from protocolo import mascaras_experimento  # noqa: E402
from simular import HBV, NIEVE, parametros_de, simulador_para  # noqa: E402

PARTES = {"M1_M2": "comparacion_M1_M2", "M2_M4": "comparacion_M2_M4"}


def fila_metricas(nombre: str, modelo: str, par: dict, F, q_obs, mcal, mval, eps, sol: dict | None = None) -> tuple[dict, pd.DataFrame]:
    df = simulador_para(modelo, F)(par)
    fila = {"configuracion": nombre, "modelo": modelo, "n_parametros_calibrados": len(sol["parametros_calibrados"]) if sol else 0,
            "recalibrado": sol is not None}
    for per, mk in (("A", mcal), ("B", mval)):
        met = calcular_todas(q_obs, df["q"].to_numpy(), mk, eps)
        for k in ("NSE", "KGE", "KGE_r", "KGE_alfa", "KGE_beta", "PBIAS", "NSElog"):
            fila[f"{k}_{per}"] = met[k]
    if sol:
        fila["segundos_calibracion"] = sol.get("segundos")
        fila["simulaciones"] = sol.get("evaluaciones_contadas")
    bal = resumen_balance(df)
    fila["balance_max_residual_mm"] = max(v["max_abs_dia"] for v in bal["compartimentos"].values())
    fila.update({f"par_{k}": v for k, v in par.items()})
    return fila, df


def figura_m1_m2(dfs: dict, q_obs, fechas, mval, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    mascara = mval & np.isfinite(q_obs)
    meses = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1, 1.6]})
    colores = {"Observado": TINTA, "M1": SERIE[1], "M2": SERIE[0]}
    series = {"Observado": q_obs, **{k: v["q"].to_numpy() for k, v in dfs.items()}}
    for nombre, q in series.items():
        a1.plot(range(12), ciclo_mensual(q, fechas, mascara).reindex(meses).to_numpy(), color=colores[nombre],
                marker="o", ms=4, label=nombre)
    a1.set_xticks(range(12), ["abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic", "ene", "feb", "mar"])
    a1.set_ylabel("q medio (mm/d)")
    a1.set_title("Ciclo mensual en B")
    a1.legend(loc="upper left")
    anio = 2008
    sel = (fechas >= pd.Timestamp(f"{anio}-04-01")) & (fechas <= pd.Timestamp(f"{anio + 1}-03-31"))
    for nombre, q in series.items():
        a2.plot(fechas[sel], q[sel], color=colores[nombre], lw=1.8 if nombre == "Observado" else 1.3, label=nombre)
    a2.set_ylabel("q (mm/d)")
    a2.set_title(f"Año hidrológico {anio}/{anio + 1}: lluvias de invierno y deshielo")
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def aporte_unidades(df: pd.DataFrame, pesos, nombres, mval) -> pd.DataFrame:
    filas = []
    q_total = df["q"].to_numpy()[mval].sum()
    for i, (w, nom) in enumerate(zip(pesos, nombres), start=1):
        q_i = df[f"q_U{i}"].to_numpy()[mval]
        filas.append({"unidad": f"U{i}", "nombre": nom, "fraccion_area": w,
                      "q_medio_lamina_unidad_mm_d": q_i.mean(),
                      "fraccion_del_volumen_de_q": w * q_i.sum() / q_total,
                      "SWE_max_medio_anual_mm": df[f"SWE_U{i}"].loc[mval].groupby(df.index[mval].year).max().mean(),
                      "fusion_media_mm_d": df[f"fusion_U{i}"].to_numpy()[mval].mean(),
                      "E_media_mm_d": df[f"E_U{i}"].to_numpy()[mval].mean(),
                      "FC_U_mm": df[f"FC_U{i}"].iloc[0]})
    return pd.DataFrame(filas)


def main(argv=None) -> int:
    ap = argumentos(__doc__.splitlines()[0])
    ap.add_argument("--parte", nargs="*", choices=list(PARTES), default=list(PARTES))
    args = ap.parse_args(argv)
    hip = exigir_hipotesis([PARTES[p] for p in args.parte], args.prueba)
    res, fig = carpetas("comparaciones", args.salida, args.prueba)
    F = leer_forzamientos()
    cuenca, m, clasif, prot, eps, q_obs = observado(args.prueba, F)
    mcal, mval = mascaras_experimento(m, "V1")
    usadas, filas = [], []

    if "M1_M2" in args.parte:
        dfs = {}
        for mod in ("M1", "M2"):
            s = cargar_solucion(f"V1_{mod}", args.soluciones)
            usadas.append(s["_archivo"])
            f, dfs[mod] = fila_metricas(f"{mod} recalibrado (V1)", mod, s["parametros"], F, q_obs, mcal, mval, eps, s)
            filas.append({"parte": "M1_M2", **f})
        figura_m1_m2(dfs, q_obs, F.fechas, mval, fig / "M1_vs_M2.png")

    if "M2_M4" in args.parte:
        s2, s4a, s4b = (cargar_solucion(i, args.soluciones) for i in ("V1_M2", "V1_M4a", "V1_M4b"))
        usadas += [s2["_archivo"], s4a["_archivo"], s4b["_archivo"]]
        p2 = {k: s2["parametros"][k] for k in parametros_de("M2")}
        lam = s4b["parametros"]["lambda"]
        FC_homog = float(np.dot(F.w_u, lam * F.AWC_u))
        p4b = {k: s4b["parametros"][k] for k in parametros_de("M4b")}
        homog = {**{k: p4b[k] for k in HBV[1:] + NIEVE}, "FC": FC_homog}
        casos = [("M2 recalibrado (V1)", "M2", p2, s2),
                 ("M4a recalibrado (V1)", "M4a", s4a["parametros"], s4a),
                 ("M4a con parámetros de M2, sin reajuste", "M4a", p2, None),
                 ("M4b recalibrado (V1): FC_i = λ·AWC_i", "M4b", p4b, s4b),
                 (f"M4a homogéneo con FC = Σ w_i·λ·AWC_i = {FC_homog:.1f} mm y parámetros de M4b", "M4a", homog, None)]
        dfs = {}
        for nombre, mod, par, sol in casos:
            f, dfs[nombre] = fila_metricas(nombre, mod, par, F, q_obs, mcal, mval, eps, sol)
            filas.append({"parte": "M2_M4", **f})
        for nombre in ("M4a recalibrado (V1)", "M4b recalibrado (V1): FC_i = λ·AWC_i"):
            u = aporte_unidades(dfs[nombre], F.w_u, F.nombres_u, mval)
            u.to_csv(res / f"aporte_unidades_{nombre.split()[0]}.csv", index=False, float_format="%.4f")

    # Se corre por partes (M1_M2 con la hipótesis A2 y M2_M4 con la B1): cada parte reemplaza solo sus filas.
    tabla = guardar_fusionando(pd.DataFrame(filas), res / "comparaciones.csv", "parte", list(PARTES), float_format="%.5g")
    escribir_procedencia(res, hip, usadas, args.prueba, {"partes": args.parte}, fusionar=True)
    with pd.option_context("display.width", 220, "display.max_colwidth", 60):
        print(tabla[["parte", "configuracion", "NSE_A", "NSE_B", "KGE_B", "PBIAS_B", "NSElog_B",
                     "balance_max_residual_mm"]].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
