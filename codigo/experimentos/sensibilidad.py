"""Experimentos controlados (§6.2) con M2 calibrado (V1_M2) sin recalibrar, y P/ETp con M1 (V1_M1).

Hipótesis previa: hipotesis/C2_*.md (Tomás). Sin ella en un commit, el script no corre.

Perturbaciones (una a la vez; las demás constantes)
  FC ±25 % y ±50 % · ETp ±10 % y ±20 % · P ±10 % y ±20 % · PERC, k1, k2 ±50 %
  - k1 y k2 respetan k2 < k1 y 0 < k ≤ 0.99: si la perturbación las viola, se ajusta al límite y
    se reporta la perturbación efectiva (columna «cambio_efectivo_pct»).
  - Las perturbaciones permanentes repiten el calentamiento: cada corrida es continua desde
    1980-01-01 y las salidas se calculan en A ∪ B (1981-04-01 a 2020-03-31).
  - Humedad antecedente: SM inicial = 10, 50 y 90 % de FC al comienzo de un MISMO evento, con
    los demás estados (SWE, U, L) iguales a los de la corrida base ese día; sin nuevo
    calentamiento. Evento (regla objetiva, sin mirar el caudal observado): el día de B con
    mayor entrada líquida al suelo (lluvia + fusión) de la corrida base; ventana de 10 días
    antes a 40 días después.
Salidas: caudal medio, Q5, Q95 (excedencia), ET real, almacenamiento medio y SM medio; cambio
porcentual frente a la base; elasticidad (Δq/q)/(ΔX/X); ciclo mensual de q de cada corrida.

Uso: python codigo/experimentos/sensibilidad.py   [--prueba --soluciones DIR --salida DIR]
"""
from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (argumentos, cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis,  # noqa: E402
                   q_exc)
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from simular import simular, simulador_para  # noqa: E402

PERIODO = ("1981-04-01", "2020-03-31")
CAMBIOS = {"FC": [-50, -25, 25, 50], "ETp": [-20, -10, 10, 20], "P": [-20, -10, 10, 20],
           "PERC": [-50, 50], "k1": [-50, 50], "k2": [-50, 50]}
MARGEN = 1e-6


def forzamiento_perturbado(F, variable: str, pct: float):
    f = 1.0 + pct / 100.0
    if variable == "P":
        return replace(F, P=F.P * f, P_u=F.P_u * f)
    if variable == "ETp":
        return replace(F, ETp=F.ETp * f, ETp_u=F.ETp_u * f)
    return F


def parametro_perturbado(par: dict, nombre: str, pct: float) -> tuple[dict, float]:
    p = dict(par)
    nuevo = par[nombre] * (1.0 + pct / 100.0)
    if nombre == "k1":
        nuevo = min(max(nuevo, par["k2"] + MARGEN), 0.99)
    elif nombre == "k2":
        nuevo = min(nuevo, par["k1"] - MARGEN)
    p[nombre] = nuevo
    return p, 100.0 * (nuevo / par[nombre] - 1.0)


def resumen_corrida(df: pd.DataFrame, modelo: str) -> dict:
    d = df.loc[PERIODO[0]:PERIODO[1]]
    almacen = d["S"] if modelo == "M1" else d[["SWE", "SM", "U", "L"]].sum(axis=1)
    out = {"q_medio_mm_d": d["q"].mean(), "Q5_mm_d": q_exc(d["q"], 5), "Q95_mm_d": q_exc(d["q"], 95),
           "ET_real_mm_d": d["E"].mean(), "almacenamiento_medio_mm": almacen.mean(),
           "P_media_mm_d": d["P"].mean(), "ETp_media_mm_d": d["ETp"].mean()}
    if modelo != "M1":
        out["SM_medio_mm"] = d["SM"].mean()
        out["q_b_sobre_q"] = d["q_b"].sum() / d["q"].sum()
    return out


def experimentos_permanentes(modelo: str, par: dict, F) -> tuple[pd.DataFrame, pd.DataFrame]:
    sim = simulador_para(modelo, F)
    base = sim(par)
    filas = [{"factor": "base", "cambio_pct": 0.0, "cambio_efectivo_pct": 0.0, **resumen_corrida(base, modelo)}]
    ciclos = {"base": base["q"].loc[PERIODO[0]:PERIODO[1]].groupby(base.loc[PERIODO[0]:PERIODO[1]].index.month).mean()}
    factores = ["P", "ETp"] if modelo == "M1" else list(CAMBIOS)
    for factor in factores:
        for pct in CAMBIOS[factor]:
            if factor in ("P", "ETp"):
                df = simulador_para(modelo, forzamiento_perturbado(F, factor, pct))(par)
                efectivo = pct
            else:
                p, efectivo = parametro_perturbado(par, factor, pct)
                df = sim(p)
            fila = {"factor": factor, "cambio_pct": pct, "cambio_efectivo_pct": efectivo, **resumen_corrida(df, modelo)}
            filas.append(fila)
            ciclos[f"{factor} {pct:+d} %"] = df["q"].loc[PERIODO[0]:PERIODO[1]].groupby(
                df.loc[PERIODO[0]:PERIODO[1]].index.month).mean()
    t = pd.DataFrame(filas)
    b = t.iloc[0]
    for c in ["q_medio_mm_d", "Q5_mm_d", "Q95_mm_d", "ET_real_mm_d", "almacenamiento_medio_mm"]:
        t[f"dif_{c}_pct"] = 100.0 * (t[c] / b[c] - 1.0)
    t["elasticidad_q"] = np.where(t["cambio_efectivo_pct"] != 0, t["dif_q_medio_mm_d_pct"] / t["cambio_efectivo_pct"], np.nan)
    t.insert(0, "modelo", modelo)
    ciclo = pd.DataFrame(ciclos)
    ciclo.index.name = "mes"
    return t, ciclo


def ventana(F, i0: int, i1: int):
    corte = {c: getattr(F, c)[i0:i1] for c in ("P", "T", "ETp", "P_u", "T_u", "ETp_u")}
    return replace(F, fechas=F.fechas[i0:i1], **corte)


def humedad_antecedente(par: dict, F, base: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    enB = (base.index >= "2000-04-01") & (base.index <= "2020-03-31")
    t_ev = base.index[enB][np.argmax(base["entrada_liquida"].to_numpy()[enB])]
    i_ev = base.index.get_loc(t_ev)
    i0, i1 = i_ev - 10, i_ev + 41
    previo = base.iloc[i0 - 1]
    swe = [previo[f"SWE_U{i}"] for i in range(1, F.n_unidades + 1)]
    Fv = ventana(F, i0, i1)
    series, filas = {}, []
    for frac in (0.1, 0.5, 0.9):
        e0 = {"SWE": np.array(swe), "SM": frac * par["FC"], "U": previo["U"], "L": previo["L"]}
        df = simular("M2", Fv, par, e0)
        series[frac] = df
        filas.append({"SM_inicial_frac_FC": frac, "SM_inicial_mm": frac * par["FC"], "q_total_mm": df["q"].sum(),
                      "q_pico_mm_d": df["q"].max(), "R_total_mm": df["R"].sum(), "X_total_mm": df["X"].sum(),
                      "E_total_mm": df["E"].sum(), "q_r_total_mm": df["q_r"].sum(), "q_b_total_mm": df["q_b"].sum(),
                      "SM_final_mm": df["SM"].iloc[-1]})
    info = {"fecha_evento": str(t_ev.date()), "ventana": [str(Fv.fechas[0].date()), str(Fv.fechas[-1].date())],
            "entrada_liquida_dia_evento_mm": float(base.loc[t_ev, "entrada_liquida"])}
    return pd.DataFrame(filas), {"series": series, **info}


def figura_barras(t: pd.DataFrame, ruta: Path, titulo: str) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    variables = [("dif_q_medio_mm_d_pct", "q medio"), ("dif_Q5_mm_d_pct", "Q5 (alto)"),
                 ("dif_Q95_mm_d_pct", "Q95 (bajo)"), ("dif_ET_real_mm_d_pct", "ET real"),
                 ("dif_almacenamiento_medio_mm_pct", "Almacenamiento")]
    d = t[t["factor"] != "base"].copy()
    d["etiqueta"] = d["factor"] + " " + d["cambio_pct"].map(lambda x: f"{x:+.0f} %")
    fig, ejes = plt.subplots(1, len(variables), figsize=(13, 0.32 * len(d) + 1.6), sharey=True)
    y = np.arange(len(d))
    for ax, (col, nombre) in zip(ejes, variables):
        ax.barh(y, d[col], color=[SERIE[0] if v >= 0 else SERIE[1] for v in d[col]], height=0.7)
        ax.axvline(0, color=EJE, lw=0.8)
        ax.set_title(nombre, fontsize=9.5)
        ax.set_xlabel("cambio (%)")
    ejes[0].set_yticks(y, d["etiqueta"])
    ejes[0].invert_yaxis()
    fig.suptitle(titulo, fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_evento(ev: dict, par: dict, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    fig, ejes = plt.subplots(4, 1, figsize=(8.5, 8), sharex=True)
    colores = {0.1: SERIE[1], 0.5: SERIE[3], 0.9: SERIE[0]}
    primera = next(iter(ev["series"].values()))
    ejes[0].bar(primera.index, primera["entrada_liquida"], color=TINTA_2, width=0.9)
    ejes[0].set_ylabel("Lluvia + fusión\n(mm/d)")
    for frac, df in ev["series"].items():
        etiqueta = f"SM inicial = {int(frac * 100)} % de FC"
        ejes[1].plot(df.index, df["SM"] / par["FC"], color=colores[frac], label=etiqueta)
        ejes[2].plot(df.index, df["R"] + df["X"], color=colores[frac])
        ejes[3].plot(df.index, df["q"], color=colores[frac])
    ejes[1].set_ylabel("SM / FC (–)")
    ejes[2].set_ylabel("Recarga R + X\n(mm/d)")
    ejes[3].set_ylabel("q simulado\n(mm/d)")
    ejes[1].legend(loc="lower right")
    fig.suptitle(f"Humedad antecedente, M2 calibrado (V1): evento del {ev['fecha_evento']}",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    args = argumentos(__doc__.splitlines()[0]).parse_args(argv)
    hip = exigir_hipotesis(["sensibilidad"], args.prueba)
    res, fig = carpetas("sensibilidad", args.salida, args.prueba)
    F = leer_forzamientos()
    s2, s1 = cargar_solucion("V1_M2", args.soluciones), cargar_solucion("V1_M1", args.soluciones)
    tablas, ciclos = [], {}
    for modelo, sol in (("M2", s2), ("M1", s1)):
        t, c = experimentos_permanentes(modelo, sol["parametros"], F)
        tablas.append(t)
        ciclos[modelo] = c
        c.to_csv(res / f"ciclo_mensual_q_{modelo}.csv", float_format="%.5f")
        figura_barras(t, fig / f"sensibilidad_{modelo}.png",
                      f"Sensibilidad de {modelo} calibrado (V1), A ∪ B: cambio frente a la corrida base")
    tabla = pd.concat(tablas, ignore_index=True)
    tabla.to_csv(res / "sensibilidad.csv", index=False, float_format="%.5g")
    base = simulador_para("M2", F)(s2["parametros"])
    ev_tabla, ev = humedad_antecedente(s2["parametros"], F, base)
    ev_tabla.to_csv(res / "humedad_antecedente.csv", index=False, float_format="%.4f")
    figura_evento(ev, s2["parametros"], fig / "humedad_antecedente.png")
    escribir_procedencia(res, hip, [s2["_archivo"], s1["_archivo"]], args.prueba,
                         {k: v for k, v in ev.items() if k != "series"})
    with pd.option_context("display.width", 200, "display.max_columns", 12):
        print(tabla[["modelo", "factor", "cambio_pct", "cambio_efectivo_pct", "dif_q_medio_mm_d_pct", "dif_Q5_mm_d_pct",
                     "dif_Q95_mm_d_pct", "dif_ET_real_mm_d_pct", "elasticidad_q"]].round(2).to_string(index=False))
        print(ev_tabla.round(2).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
