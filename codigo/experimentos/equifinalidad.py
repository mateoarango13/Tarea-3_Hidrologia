"""Equifinalidad de M2 (§6.3): muestreo independiente por hipercubo latino y conjuntos aceptables.

Hipótesis previa: hipotesis/C2_*.md (Tomás). Configuración: parametros/calibracion.yaml (equifinalidad).

Qué hace
  1. Muestra n conjuntos (por defecto 5000, semilla 2026) dentro de los rangos de M2 + nieve
     fijados antes de calibrar, con scipy.stats.qmc.LatinHypercube. Descarta k2 ≥ k1 y lo reporta.
     La población final de la evolución diferencial NO se usa (está concentrada en el óptimo).
  2. Simula todos con el MISMO simulador de la calibración (camino por lotes) y calcula NSE en la
     máscara de calibración de V1 (bloque A) y, solo para describirlos, las métricas en B.
  3. Aceptables: NSE_A ≥ NSE óptimo de V1_M2 − δ (δ = 0.05), elegidos SOLO por calibración.
     Si son menos de 20, lo dice y propone ampliar la muestra (--n). Siempre escribe además
     aceptables_segun_delta.csv: cuántos conjuntos pasarían con otros δ (solo para describir la
     muestra; el δ del análisis es el de calibracion.yaml salvo que se pida otro con --delta).
     Con --delta distinto del de calibracion.yaml, todo se guarda aparte, en
     resultados/equifinalidad/delta_<δ>/, para no mezclarlo con el análisis principal.
  4. Distribuciones (gráficos de puntos NSE–parámetro), correlaciones de Spearman entre
     parámetros aceptables y envolventes mín–máx de q, ET y SM/FC en validación (bloque B).
     Las envolventes NO son intervalos probabilísticos calibrados.

Uso: python codigo/experimentos/equifinalidad.py [--n 50000] [--delta 0.05] [--prueba --soluciones DIR --salida DIR]
(codigo/correr_todo.py usa --n 50000: con 5000 hubo 0 aceptables.)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import qmc, spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (argumentos, cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis,  # noqa: E402
                   observado)
from calibrar import leer_configuracion, leer_rangos  # noqa: E402
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from metricas import MetricaNoDefinida, calcular_todas  # noqa: E402
from protocolo import mascaras_experimento  # noqa: E402
from simular import simulador_para  # noqa: E402

LOTE = 500


def muestra(rangos: dict, n: int, semilla: int) -> tuple[pd.DataFrame, int]:
    nombres = list(rangos)
    lo = np.array([rangos[k][0] for k in nombres])
    hi = np.array([rangos[k][1] for k in nombres])
    X = qmc.scale(qmc.LatinHypercube(d=len(nombres), seed=semilla).random(n), lo, hi)
    df = pd.DataFrame(X, columns=nombres)
    validos = df["k2"] < df["k1"]
    return df[validos].reset_index(drop=True), int((~validos).sum())


def evaluar_muestra(sim, df: pd.DataFrame, q_obs, mcal, mval, eps) -> pd.DataFrame:
    filas = []
    for i0 in range(0, len(df), LOTE):
        bloque = df.iloc[i0:i0 + LOTE]
        Q = sim.lote({c: bloque[c].to_numpy() for c in bloque.columns})
        for q in Q:
            fila = {}
            for per, m in (("A", mcal), ("B", mval)):
                try:
                    met = calcular_todas(q_obs, q, m, eps)
                    fila.update({f"NSE_{per}": met["NSE"], f"KGE_{per}": met["KGE"], f"PBIAS_{per}": met["PBIAS"]})
                except MetricaNoDefinida:
                    fila.update({f"NSE_{per}": np.nan, f"KGE_{per}": np.nan, f"PBIAS_{per}": np.nan})
            filas.append(fila)
        print(f"  {min(i0 + LOTE, len(df))}/{len(df)} conjuntos simulados", flush=True)
    return pd.concat([df, pd.DataFrame(filas)], axis=1)


def envolventes(sim, aceptables: pd.DataFrame, nombres: list, mval, fechas) -> pd.DataFrame:
    q, et, sm = [], [], []
    for _, r in aceptables.iterrows():
        df = sim({k: r[k] for k in nombres})
        q.append(df["q"].to_numpy()[mval])
        et.append(df["E"].to_numpy()[mval])
        sm.append((df["SM"] / df["FC"]).to_numpy()[mval])
    out = {"fecha": fechas[mval]}
    for nombre, x in (("q", np.array(q)), ("ET", np.array(et)), ("SM_rel", np.array(sm))):
        out[f"{nombre}_min"], out[f"{nombre}_max"] = x.min(axis=0), x.max(axis=0)
        out[f"{nombre}_mediana"] = np.median(x, axis=0)
    return pd.DataFrame(out).set_index("fecha")


def figura_puntos(t: pd.DataFrame, nombres: list, umbral: float, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    n = len(nombres)
    fig, ejes = plt.subplots(2, (n + 1) // 2, figsize=(12, 5.8), sharey=True)
    acept = t["aceptable"]
    for ax, p in zip(ejes.ravel(), nombres):
        ax.plot(t.loc[~acept, p], t.loc[~acept, "NSE_A"], ".", ms=2.5, color=EJE, label="Muestra LHS")
        ax.plot(t.loc[acept, p], t.loc[acept, "NSE_A"], "o", ms=3.5, color=SERIE[0], label="Aceptables")
        ax.axhline(umbral, color=SERIE[1], lw=1.2, ls="--")
        ax.set_xlabel(p)
    for ax in ejes[:, 0]:
        ax.set_ylabel("NSE en A (calibración)")
    ejes[0, 0].set_ylim(max(-1.0, float(np.nanmin(t["NSE_A"]))), 1.0)
    ejes[0, 0].legend(loc="lower left")
    fig.suptitle(f"Equifinalidad de M2: {int(acept.sum())} conjuntos aceptables (NSE_A ≥ {umbral:.3f}) de {len(t)}",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_envolventes(env: pd.DataFrame, q_obs_val: pd.Series, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    fig, ejes = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
    for ax, (v, nombre, unidad) in zip(ejes, [("q", "Caudal", "mm/d"), ("ET", "ET real", "mm/d"),
                                             ("SM_rel", "Humedad del suelo SM/FC", "–")]):
        ax.fill_between(env.index, env[f"{v}_min"], env[f"{v}_max"], color=SERIE[0], alpha=0.25, lw=0,
                        label="Envolvente mín–máx de los aceptables")
        ax.plot(env.index, env[f"{v}_mediana"], color=SERIE[0], lw=1.0, label="Mediana de los aceptables")
        ax.set_ylabel(f"{nombre}\n({unidad})")
    ejes[0].plot(q_obs_val.index, q_obs_val.to_numpy(), color=TINTA, lw=0.8, label="q observado")
    ejes[0].legend(loc="upper right", ncols=3)
    fig.suptitle("Envolventes de equifinalidad en validación (bloque B); no son intervalos de confianza",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argumentos(__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=None, help="tamaño de la muestra (por defecto, calibracion.yaml)")
    ap.add_argument("--delta", type=float, default=None,
                    help="δ distinto del de calibracion.yaml; los resultados van a la subcarpeta delta_<δ>")
    args = ap.parse_args(argv)
    hip = exigir_hipotesis(["equifinalidad"], args.prueba)
    res, fig = carpetas("equifinalidad", args.salida, args.prueba)
    cfg = leer_configuracion()["equifinalidad"]
    n = args.n or int(cfg["n_conjuntos"])
    semilla, delta, minimo = int(cfg["semilla"]), float(cfg["delta_nse"]), int(cfg["minimo_aceptables"])
    if args.delta is not None and abs(args.delta - delta) > 1e-12:
        delta = float(args.delta)
        res, fig = res / f"delta_{delta:.2f}", fig / f"delta_{delta:.2f}"
        res.mkdir(parents=True, exist_ok=True)
        fig.mkdir(parents=True, exist_ok=True)
        print(f"δ = {delta} distinto del de calibracion.yaml: resultados en {res}")
    F = leer_forzamientos()
    cuenca, m, clasif, prot, eps, q_obs = observado(args.prueba, F)
    mcal, mval = mascaras_experimento(m, "V1")
    sol = cargar_solucion("V1_M2", args.soluciones)
    nse_opt = float(sol["metricas"]["calibracion"]["NSE"])
    rangos, _ = leer_rangos(["M2", "nieve"])
    df, descartados = muestra(rangos, n, semilla)
    print(f"Muestra LHS: {n} conjuntos, semilla {semilla}; descartados por k2 ≥ k1: {descartados}")
    sim = simulador_para("M2", F)
    t = evaluar_muestra(sim, df, q_obs, mcal, mval, eps)
    umbral = nse_opt - delta
    t["aceptable"] = t["NSE_A"] >= umbral
    t.to_csv(res / "muestra_lhs_metricas.csv", index=False, float_format="%.5g")
    deltas = sorted({0.05, 0.10, 0.15, 0.20, 0.25, 0.30, round(delta, 4)})
    pd.DataFrame([{"delta_NSE": d, "umbral_NSE_A": nse_opt - d, "n_aceptables": int((t["NSE_A"] >= nse_opt - d).sum()),
                   "fraccion_de_validos": float((t["NSE_A"] >= nse_opt - d).mean())} for d in deltas]
                 ).assign(NSE_A_maximo_muestra=float(t["NSE_A"].max())).to_csv(
        res / "aceptables_segun_delta.csv", index=False, float_format="%.6g")
    acept = t[t["aceptable"]]
    nombres = list(rangos)
    resumen = {"n_muestra": n, "semilla": semilla, "descartados_k2_mayor_k1": descartados, "n_validos": len(t),
               "NSE_optimo_V1_M2": nse_opt, "delta_NSE": delta, "umbral_NSE": umbral, "n_aceptables": len(acept),
               "minimo_requerido": minimo, "suficientes": len(acept) >= minimo}
    pd.Series(resumen).to_csv(res / "resumen.csv", header=["valor"])
    figura_puntos(t, nombres, umbral, fig / "puntos_nse_parametros.png")
    if len(acept) >= 3:
        rho = pd.DataFrame(spearmanr(acept[nombres]).statistic, index=nombres, columns=nombres)
        rho.to_csv(res / "correlaciones_spearman_aceptables.csv", float_format="%.3f")
        acept[nombres].describe().T.to_csv(res / "distribucion_parametros_aceptables.csv", float_format="%.4g")
        env = envolventes(sim, acept, nombres, mval, F.fechas)
        env.to_csv(res / "envolventes_validacion.csv", float_format="%.5f")
        q_val = pd.Series(q_obs[mval], index=F.fechas[mval])
        figura_envolventes(env, q_val, fig / "envolventes_validacion.png")
    if len(acept) < minimo:
        print(f"ATENCIÓN: solo {len(acept)} aceptables (< {minimo}). Amplíe la muestra con --n o explique la limitación.")
    escribir_procedencia(res, hip, [sol["_archivo"]], args.prueba, resumen)
    print(pd.Series(resumen).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
