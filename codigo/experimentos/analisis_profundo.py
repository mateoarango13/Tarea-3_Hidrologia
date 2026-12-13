"""Análisis profundo de los almacenamientos (§6.0) para M2 y para M4b, con la solución V1 de cada uno.

Hipótesis previa (§3B.2): M2 → hipotesis/A4_*.md (Mateo); M4b → hipotesis/B2_*.md (Bryan).

Qué hace
  1. Corre el modelo calibrado y guarda TODAS las series diarias (estados y flujos) en
     resultados/analisis_profundo/series_<modelo>.csv.gz (para M4b también por unidad).
  2. Series sincronizadas del bloque B completo: lluvia y nieve, ETp y ET real, SWE, SM y SM/FC,
     U y L, flujos internos (R, X, D) y caudales (q_r, q_b, q simulado y observado).
  3. Tres episodios de B elegidos con reglas objetivas, escritas aquí ANTES de ver resultados:
       creciente: día de mayor q observado en B; ventana de 20 días antes a 40 después;
       recesión prolongada: la racha más larga de B en que la media móvil de 7 días del q
         observado baja todos los días; ventana desde 5 días antes del inicio hasta el fin;
       transición seca–húmeda: primer par de años hidrológicos consecutivos de B clasificados
         seco → húmedo (si no hay, el par con mayor aumento de P anual); ventana del 1 de enero
         al 31 de diciembre del año calendario en que empieza el año húmedo.
  4. Tabla de balance por compartimento y por episodio (y para todo B): almacenamiento inicial y
     final, entradas, salidas y residual, calculada de forma independiente (codigo/balance.py).
  5. Tiempos de vaciado τ = −1/ln(1 − k) de U y L.
En M4b los estados agregados son láminas equivalentes sobre la cuenca, Σ (A_i/A)·S_i: se suman
volúmenes, no láminas (§6.0).

Uso: python codigo/experimentos/analisis_profundo.py --modelo M2 M4b [--prueba ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (argumentos, cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis, guardar_fusionando,  # noqa: E402
                   observado)
from balance import balance  # noqa: E402
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from protocolo import mascaras_experimento  # noqa: E402
from simular import simulador_para  # noqa: E402

HIP = {"M2": "analisis_profundo_M2", "M4b": "analisis_profundo_M4b"}


def episodios(cuenca: pd.DataFrame, q_obs: np.ndarray, mval: np.ndarray, clasif: pd.DataFrame) -> dict:
    fechas = cuenca.index
    qB = np.where(mval, q_obs, np.nan)
    i_max = int(np.nanargmax(qB))
    ep = {"creciente": (fechas[i_max - 20], fechas[min(i_max + 40, len(fechas) - 1)])}
    qm = pd.Series(q_obs).rolling(7, center=True, min_periods=7).mean().to_numpy()
    baja = np.r_[False, np.diff(qm) < 0] & mval            # media móvil de 7 días en descenso
    mejor, ini, run_ini = 0, 0, None
    for i, s in enumerate(baja):
        if s and run_ini is None:
            run_ini = i
        if (not s or i == len(baja) - 1) and run_ini is not None:
            fin = i if s else i - 1
            if fin - run_ini + 1 > mejor:
                mejor, ini = fin - run_ini + 1, run_ini
            run_ini = None
    ep["recesion"] = (fechas[ini - 5], fechas[ini + mejor - 1])
    anios = [a for a in clasif.index if pd.Timestamp(f"{a}-04-01") >= pd.Timestamp("2000-04-01")
             and pd.Timestamp(f"{a + 1}-03-31") <= pd.Timestamp("2020-03-31")]
    par = next(((a, a + 1) for a in anios if a + 1 in anios and clasif.loc[a, "clase"] == "seco"
                and clasif.loc[a + 1, "clase"] == "humedo"), None)
    if par is None:
        P = clasif["P_anual_mm"]
        dif = {a: float(P.loc[a + 1] - P.loc[a]) for a in anios if a + 1 in anios}
        a = max(dif, key=dif.get)
        par = (a, a + 1)
    ep["transicion"] = (pd.Timestamp(f"{par[1]}-01-01"), pd.Timestamp(f"{par[1]}-12-31"))
    return ep


def figura_series(df: pd.DataFrame, q_obs: np.ndarray, desde, hasta, titulo: str, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    sel = (df.index >= desde) & (df.index <= hasta)
    d, qo, t = df.loc[sel], q_obs[sel], df.index[sel]
    fig, ejes = plt.subplots(7, 1, figsize=(12.5, 13), sharex=True)
    ejes[0].bar(t, d["lluvia"], color=SERIE[0], width=1.0, label="lluvia")
    ejes[0].bar(t, d["nevada"], bottom=d["lluvia"], color=SERIE[2], width=1.0, label="nevada")
    ejes[0].set_ylabel("P (mm/d)")
    ejes[0].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    ejes[1].plot(t, d["ETp"], color=SERIE[3], lw=1.0, label="ETp")
    ejes[1].plot(t, d["E"], color=SERIE[1], lw=1.2, label="ET real")
    ejes[1].set_ylabel("ET (mm/d)")
    ejes[1].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    ejes[2].plot(t, d["SWE"], color=SERIE[2], lw=1.2)
    ejes[2].set_ylabel("SWE (mm)")
    ejes[3].plot(t, d["SM"] / d["FC"], color=SERIE[5], lw=1.2)
    ejes[3].set_ylim(0, 1.05)
    ejes[3].set_ylabel("SM / FC (–)")
    ejes[4].plot(t, d["U"], color=SERIE[6], lw=1.2, label="U (superior)")
    ejes[4].plot(t, d["L"], color=SERIE[4], lw=1.2, label="L (inferior)")
    ejes[4].set_ylabel("U, L (mm)")
    ejes[4].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    ejes[5].plot(t, d["R"], color=SERIE[0], lw=1.0, label="R (recarga)")
    ejes[5].plot(t, d["X"], color=SERIE[7], lw=1.0, label="X (exceso por saturación)")
    ejes[5].plot(t, d["D"], color=SERIE[4], lw=1.0, label="D (percolación)")
    ejes[5].set_ylabel("Flujos (mm/d)")
    ejes[5].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    ejes[6].plot(t, qo, color=TINTA, lw=1.4, label="q observado")
    ejes[6].plot(t, d["q"], color=SERIE[0], lw=1.2, label="q simulado")
    ejes[6].plot(t, d["q_b"], color=SERIE[4], lw=1.0, ls="--", label="q_b (lento)")
    ejes[6].plot(t, d["q_r"], color=SERIE[1], lw=0.9, label="q_r (rápido)")
    ejes[6].set_ylabel("q (mm/d)")
    ejes[6].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    fig.suptitle(titulo, fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_unidades(df: pd.DataFrame, desde, hasta, n_u: int, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    sel = (df.index >= desde) & (df.index <= hasta)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 5.5), sharex=True)
    for i in range(1, n_u + 1):
        a1.plot(df.index[sel], df[f"SWE_U{i}"][sel], color=SERIE[i - 1], lw=1.1, label=f"U{i}")
        a2.plot(df.index[sel], (df[f"SM_U{i}"] / df[f"FC_U{i}"])[sel], color=SERIE[i - 1], lw=1.1, label=f"U{i}")
    a1.set_ylabel("SWE por unidad (mm)")
    a2.set_ylabel("SM_i / FC_i (–)")
    a1.legend(loc="upper right", ncols=n_u)
    fig.suptitle("M4b: nieve y humedad por unidad de elevación, bloque B", fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argumentos(__doc__.splitlines()[0])
    ap.add_argument("--modelo", nargs="*", choices=list(HIP), default=list(HIP))
    args = ap.parse_args(argv)
    hip = exigir_hipotesis([HIP[mo] for mo in args.modelo], args.prueba)
    res, fig = carpetas("analisis_profundo", args.salida, args.prueba)
    F = leer_forzamientos()
    cuenca, m, clasif, prot, eps, q_obs = observado(args.prueba, F)
    _, mval = mascaras_experimento(m, "V1")
    ep = episodios(cuenca, q_obs, mval, clasif)
    pd.DataFrame([{"episodio": k, "desde": v[0].date(), "hasta": v[1].date()} for k, v in ep.items()]).to_csv(
        res / "episodios.csv", index=False)
    usadas, tablas, taus = [], [], []
    for mo in args.modelo:
        sol = cargar_solucion(f"V1_{mo}", args.soluciones)
        usadas.append(sol["_archivo"])
        df = simulador_para(mo, F)(sol["parametros"])
        df.assign(q_obs=q_obs).to_csv(res / f"series_{mo}.csv.gz", float_format="%.5f")
        figura_series(df, q_obs, pd.Timestamp("2000-04-01"), pd.Timestamp("2020-03-31"),
                      f"{mo} calibrado (V1): series sincronizadas del bloque B (validación)", fig / f"{mo}_bloque_B.png")
        for nombre, (d0, d1) in [("B completo", (pd.Timestamp("2000-04-01"), pd.Timestamp("2020-03-31"))), *ep.items()]:
            if nombre != "B completo":
                titulo = {"creciente": "creciente", "recesion": "recesión prolongada",
                          "transicion": "transición seca–húmeda"}[nombre]
                figura_series(df, q_obs, d0, d1, f"{mo} calibrado (V1): {titulo} ({d0.date()} a {d1.date()})",
                              fig / f"{mo}_{nombre}.png")
            b = balance(df, d0, d1)
            b.insert(0, "episodio", nombre)
            b.insert(0, "modelo", mo)
            tablas.append(b)
        if mo == "M4b":
            figura_unidades(df, pd.Timestamp("2000-04-01"), pd.Timestamp("2020-03-31"), F.n_unidades,
                            fig / "M4b_unidades_bloque_B.png")
        k1, k2 = sol["parametros"]["k1"], sol["parametros"]["k2"]
        taus.append({"modelo": mo, "k1": k1, "tau_U_d": -1 / np.log(1 - k1), "k2": k2, "tau_L_d": -1 / np.log(1 - k2),
                     "FC_mm": float(df["FC"].iloc[0]), "SM_rel_medio_B": float((df["SM"] / df["FC"]).loc["2000-04-01":"2020-03-31"].mean()),
                     "fraccion_dias_B_SM_mayor_LP": float(((df["SM"] / df["FC"]) > sol["parametros"]["LP"]).loc["2000-04-01":"2020-03-31"].mean())})
    # Se corre por partes (M2 con la hipótesis A4 y M4b con la B2): cada parte reemplaza solo sus filas.
    orden = list(HIP)
    tabla = guardar_fusionando(pd.concat(tablas, ignore_index=True), res / "balance_por_episodio.csv", "modelo", orden,
                               float_format="%.4f")
    guardar_fusionando(pd.DataFrame(taus), res / "tiempos_de_vaciado.csv", "modelo", orden, float_format="%.4f")
    escribir_procedencia(res, hip, usadas, args.prueba,
                         {"episodios": {k: [str(v[0].date()), str(v[1].date())] for k, v in ep.items()}}, fusionar=True)
    with pd.option_context("display.width", 220):
        print(pd.DataFrame(taus).round(3).to_string(index=False))
        print(tabla[tabla["compartimento"] == "Total"].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
