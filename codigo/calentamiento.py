"""Suficiencia del calentamiento con estados iniciales contrastantes (§5.1).

Qué hace
  Corre cada modelo dos veces con los MISMOS parámetros y forzamientos, cambiando solo el estado
  inicial del 1-ene-1980:
    seco:    S = 0 (M1); SWE = 0, SM = 0, U = 0, L = 0 (HBV)
    húmedo:  S = 300 mm (M1); SWE = 200 mm en cada banda, SM = FC, U = 50 mm, L = 300 mm (HBV)
  y mide la diferencia de caudal |q_húmedo − q_seco| al terminar el calentamiento (31-mar-1981)
  y en el bloque A. No usa caudal observado.
  Conjuntos de parámetros:
    - «central» (centro de cada rango de parametros/rangos.yaml) y «lento» (k o k2 en su mínimo);
    - una muestra de hipercubo latino de N conjuntos (semilla fija) dentro de los rangos, con k2 < k1:
      dice en qué fracción del espacio de parámetros alcanza el calentamiento;
    - las soluciones calibradas de parametros/soluciones/ (V1_*_s2026.json), si ya existen.
      ESTA es la verificación que cuenta para el informe; las demás la anticipan.
  Criterio de suficiencia (propuesta, a confirmar por el equipo): |Δq| < 0.01 mm/d el último día
  del calentamiento, es decir, < 0.5 % del caudal medio observado (≈ 1.95 mm/d).

Salidas
  resultados/calentamiento/calentamiento_resumen.csv y calentamiento_muestra.csv
  figuras/calentamiento/calentamiento.png

Uso
  python codigo/calentamiento.py [--n 500]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import qmc

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from simular import Simulador  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DIR_RES = RAIZ / "resultados" / "calentamiento"
DIR_FIG = RAIZ / "figuras" / "calentamiento"
FIN_CALENTAMIENTO = pd.Timestamp("1981-03-31")
FIN_A = pd.Timestamp("2000-03-31")
UMBRAL = 0.01      # mm/d
SECO = {"S": 0.0, "SWE": 0.0, "SM_rel": 0.0, "U": 0.0, "L": 0.0}
HUMEDO = {"S": 300.0, "SWE": 200.0, "SM_rel": 1.0, "U": 50.0, "L": 300.0}
BLOQUES = {"M1": ["M1"], "M2": ["M2", "nieve"], "M4a": ["M2", "nieve"], "M4b": ["M2", "nieve", "M4b"]}


def rangos_de(modelo: str) -> dict:
    with open(RAIZ / "parametros" / "rangos.yaml", encoding="utf-8") as f:
        todo = yaml.safe_load(f)
    r = {}
    for b in BLOQUES[modelo]:
        r.update({n: tuple(map(float, v)) for n, v in todo[b]["parametros"].items()})
    if modelo == "M4b":
        r.pop("FC")
    return r


def conjuntos(modelo: str, n: int, semilla: int = 2026) -> pd.DataFrame:
    r = rangos_de(modelo)
    nombres = list(r)
    lo = np.array([r[k][0] for k in nombres])
    hi = np.array([r[k][1] for k in nombres])
    filas = [dict(zip(nombres, (lo + hi) / 2)), dict(zip(nombres, (lo + hi) / 2))]
    lento = "k" if modelo == "M1" else "k2"
    filas[1][lento] = r[lento][0]
    etiquetas = ["central", f"lento ({lento} mínimo)"]
    muestra = qmc.scale(qmc.LatinHypercube(d=len(nombres), seed=semilla).random(n), lo, hi)
    for i, x in enumerate(muestra):
        filas.append(dict(zip(nombres, x)))
        etiquetas.append(f"LHS {i}")
    for ruta in sorted((RAIZ / "parametros" / "soluciones").glob(f"V*_{modelo}_s*.json")):
        sol = json.loads(ruta.read_text(encoding="utf-8"))
        filas.append({k: sol["parametros"][k] for k in nombres})
        etiquetas.append(f"calibrado {ruta.stem}")
    df = pd.DataFrame(filas)
    df.insert(0, "conjunto", etiquetas)
    if modelo != "M1":
        df = df[df["k2"] < df["k1"]].reset_index(drop=True)
    return df


def evaluar_modelo(modelo: str, n: int, F, ciclos: int = 0) -> tuple[pd.DataFrame, dict]:
    df = conjuntos(modelo, n)
    par = {c: df[c].to_numpy() for c in df.columns if c != "conjunto"}
    q_seco = Simulador(modelo, F, SECO, ciclos).lote(par)
    q_hum = Simulador(modelo, F, HUMEDO, ciclos).lote(par)
    dif = np.abs(q_hum - q_seco)
    fechas = F.fechas
    i_fin = int(np.flatnonzero(fechas == FIN_CALENTAMIENTO)[0])
    en_A = (fechas > FIN_CALENTAMIENTO) & (fechas <= FIN_A)
    # último día con |Δq| ≥ UMBRAL (desde ahí en adelante la diferencia es despreciable)
    sobre = dif >= UMBRAL
    ultimo = np.where(sobre.any(axis=1), F.n_dias - 1 - np.argmax(sobre[:, ::-1], axis=1), -1)
    df["dif_q_fin_calentamiento_mm_d"] = dif[:, i_fin]
    df["dif_q_max_bloque_A_mm_d"] = dif[:, en_A].max(axis=1)
    df["dif_volumen_bloque_A_mm"] = (q_hum - q_seco)[:, en_A].sum(axis=1)
    df["ultimo_dia_sobre_umbral"] = [str(fechas[i].date()) if i >= 0 else "nunca" for i in ultimo]
    df["suficiente"] = df["dif_q_fin_calentamiento_mm_d"] < UMBRAL
    df.insert(0, "modelo", modelo)
    df.insert(1, "ciclos_previos", ciclos)
    series = {"fechas": fechas, "seco": q_seco[:2], "humedo": q_hum[:2], "etiquetas": df["conjunto"].iloc[:2].tolist()}
    return df, series


def figura(series_por_modelo: dict, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    modelos = list(series_por_modelo)
    fig, ejes = plt.subplots(len(modelos), 2, figsize=(10, 2.1 * len(modelos)), sharex=True)
    for i, m in enumerate(modelos):
        s = series_por_modelo[m]
        corte = s["fechas"] <= pd.Timestamp("1983-03-31")
        for j in range(2):
            ax = ejes[i, j]
            ax.plot(s["fechas"][corte], s["humedo"][j][corte], color=SERIE[0], lw=1.4, label="Inicio húmedo")
            ax.plot(s["fechas"][corte], s["seco"][j][corte], color=SERIE[1], lw=1.4, label="Inicio seco")
            ax.axvline(FIN_CALENTAMIENTO, color=EJE, lw=1.0, ls="--")
            ax.set_title(f"{m} · {s['etiquetas'][j]}", fontsize=9.5)
            ax.set_ylabel("q (mm/d)")
    ejes[0, 0].legend(loc="upper right")
    ejes[0, 1].annotate("fin del calentamiento", (FIN_CALENTAMIENTO, 0.92), xycoords=("data", "axes fraction"),
                        xytext=(4, 0), textcoords="offset points", fontsize=7.5, color=TINTA_2)
    fig.suptitle("Calentamiento: mismo forzamiento y parámetros, estados iniciales seco y húmedo",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500, help="tamaño de la muestra LHS por modelo")
    ap.add_argument("--ciclos", type=int, nargs="*", default=[0, 3],
                    help="ciclos de spin-up a comparar (protocolo.yaml: calentamiento.ciclos_previos)")
    args = ap.parse_args(argv)
    DIR_RES.mkdir(parents=True, exist_ok=True)
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    F = leer_forzamientos()
    tablas, series = [], {}
    for ciclos in args.ciclos:
        for modelo in ("M1", "M2", "M4a", "M4b"):
            t, s = evaluar_modelo(modelo, args.n, F, ciclos)
            tablas.append(t)
            if ciclos == args.ciclos[0]:
                series[modelo] = s
    todo = pd.concat(tablas, ignore_index=True)
    todo.to_csv(DIR_RES / "calentamiento_muestra.csv", index=False, float_format="%.5g")
    filas = []
    for (ciclos, modelo), t in todo.groupby(["ciclos_previos", "modelo"], sort=False):
        lhs = t[t["conjunto"].str.startswith("LHS")]
        fila = {"ciclos_previos": ciclos, "modelo": modelo, "n_lhs_validos": len(lhs),
                "fraccion_lhs_suficiente": float(lhs["suficiente"].mean()),
                "dif_q_fin_cal_mediana_lhs": float(lhs["dif_q_fin_calentamiento_mm_d"].median()),
                "dif_q_fin_cal_p95_lhs": float(lhs["dif_q_fin_calentamiento_mm_d"].quantile(0.95))}
        for _, r in t[~t["conjunto"].str.startswith("LHS")].iterrows():
            fila[f"dif_q_fin_cal[{r['conjunto']}]"] = r["dif_q_fin_calentamiento_mm_d"]
            fila[f"suficiente[{r['conjunto']}]"] = bool(r["suficiente"])
        filas.append(fila)
    resumen = pd.DataFrame(filas)
    resumen.to_csv(DIR_RES / "calentamiento_resumen.csv", index=False, float_format="%.5g")
    figura(series, DIR_FIG / "calentamiento.png")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(resumen.T.to_string())
    peores = todo[todo["conjunto"].str.startswith("LHS") & ~todo["suficiente"]]
    if len(peores):
        print("\nConjuntos LHS donde NO alcanza (medianas de sus parámetros):")
        cols = [c for c in ("k", "k2", "PERC", "lambda", "FC", "beta") if c in peores]
        print(peores.groupby(["ciclos_previos", "modelo"])[cols].median().round(3))
    return 0


if __name__ == "__main__":
    sys.exit(main())
