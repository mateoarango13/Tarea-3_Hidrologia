"""Diagnóstico de la equifinalidad (§6.3): perfiles del NSE en A alrededor del óptimo de M2 · V1.

No es un experimento nuevo de §3B.2: ayuda a explicar por qué el hipercubo latino no encontró conjuntos
aceptables con el δ del protocolo. Para cada parámetro de M2 se recorre todo su rango (121 valores)
dejando los otros siete en el óptimo de V1_M2 (semilla 2026), y se calcula el NSE del bloque A con el
mismo simulador y la misma métrica de la calibración. Los valores con k2 ≥ k1 no son válidos (el
muestreo también los descarta) y no cuentan como aceptables.

Qué reporta, por parámetro
  - posición del óptimo en su rango (0 = borde inferior, 1 = borde superior);
  - fracción del rango en que el NSE en A sigue sobre el umbral con δ = 0.05 y con δ = 0.20;
  - la posición mediana de ese parámetro en los 50 mejores conjuntos del hipercubo latino.
El producto de las fracciones da un orden de magnitud del volumen aceptable si los parámetros no se
compensaran entre sí; las compensaciones (por ejemplo TT–CFMAX) lo agrandan. Multiplicado por el
tamaño de la muestra, indica cuántos aceptables cabría esperar.

Si existe el análisis complementario con δ = 0.20 (equifinalidad.py --delta 0.20), además vuelve a
simular sus conjuntos aceptables y guarda las medias del bloque B de q, ET, SM, U, L y SWE de cada uno:
así se ve cuánto difieren los estados internos entre conjuntos que reproducen el caudal de forma parecida.

Uso: python codigo/experimentos/perfiles_equifinalidad.py
Salidas: resultados/equifinalidad/perfiles/{perfiles_nse_optimo,perfiles_resumen,perfiles_extra}.csv
         resultados/equifinalidad/perfiles/estados_aceptables_delta_0.20{,_resumen}.csv (si hay δ = 0.20)
         figuras/equifinalidad/perfiles_nse_optimo.png
         figuras/equifinalidad/puntos_nse_dos_umbrales.png (puntos de la muestra LHS con los umbrales de
         δ = 0.05 y δ = 0.20 y el óptimo de V1; es la figura de puntos que usa el informe)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis, observado  # noqa: E402
from calibrar import leer_rangos  # noqa: E402
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from metricas import MetricaNoDefinida, calcular_todas  # noqa: E402
from protocolo import mascaras_experimento  # noqa: E402
from simular import simulador_para  # noqa: E402

N_PUNTOS = 121
DELTAS = (0.05, 0.20)
N_MEJORES = 50
ETIQUETAS = {"FC": "FC (mm)", "beta": "β (–)", "LP": "LP (–)", "PERC": "PERC (mm/d)", "k1": "k₁ (1/d)",
             "k2": "k₂ (1/d)", "TT": "TT (°C)", "CFMAX": "CFMAX (mm/(°C·d))"}


def nse_a(sim, lote: dict, q_obs, mcal, eps) -> np.ndarray:
    out = []
    for q in sim.lote(lote):
        try:
            out.append(calcular_todas(q_obs, q, mcal, eps)["NSE"])
        except MetricaNoDefinida:
            out.append(np.nan)
    return np.array(out)


def figura(perf: pd.DataFrame, res: pd.DataFrame, opt: dict, nse_opt: float, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    nombres = list(res.index)
    fig, ejes = plt.subplots(2, 4, figsize=(12, 5.6), sharey=True)
    for ax, p in zip(ejes.ravel(), nombres):
        d = perf[perf["parametro"] == p]
        ax.plot(d["valor"], d["NSE_A"], color=SERIE[0], lw=1.6, label="NSE en A (otros siete en el óptimo)")
        for k, (delta, color, estilo) in enumerate(((0.05, SERIE[1], "--"), (0.20, TINTA_2, ":"))):
            ax.axhline(nse_opt - delta, color=color, lw=1.1, ls=estilo, label=f"Umbral con δ = {delta:.2f}")
        ax.plot([opt[p]], [nse_opt], "o", ms=6, color=TINTA, mec="white", mew=1.2, label="Óptimo de V1")
        ax.set_xlabel(ETIQUETAS.get(p, p))
        f05 = res.loc[p, "fraccion_rango_delta_0.05"]
        ax.set_title(f"{100 * f05:.0f} % del rango sobre el umbral (δ = 0.05)", fontsize=8.5, fontweight="normal",
                     color=TINTA_2)
    for ax in ejes[:, 0]:
        ax.set_ylabel("NSE en A (calibración)")
    ejes[0, 0].set_ylim(0.3, nse_opt + 0.05)
    manijas, textos = ejes[0, 0].get_legend_handles_labels()
    fig.legend(manijas, textos, loc="lower center", ncols=4, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Perfiles del NSE en A alrededor del óptimo de M2 · V1: cada panel mueve un parámetro y fija los demás",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(ruta)
    plt.close(fig)


def figura_dos_umbrales(t: pd.DataFrame, rangos: dict, opt: dict, nse_opt: float, ruta: Path) -> None:
    """Puntos NSE en A frente a cada parámetro de la muestra LHS, con los umbrales de δ = 0.05 y δ = 0.20.

    Resalta los conjuntos sobre el umbral de δ = 0.20 y marca el óptimo de V1. El eje vertical empieza
    en 0 para que se vea la parte alta de la nube, que es la que decide qué conjuntos son aceptables.
    """
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    aplicar_estilo()
    nombres = list(rangos)
    u05, u20 = nse_opt - 0.05, nse_opt - 0.20
    sobre = t["NSE_A"] >= u20
    fig, ejes = plt.subplots(2, (len(nombres) + 1) // 2, figsize=(12, 5.8), sharey=True)
    for ax, p in zip(ejes.ravel(), nombres):
        ax.plot(t.loc[~sobre, p], t.loc[~sobre, "NSE_A"], ".", ms=2.5, color=EJE)
        ax.plot(t.loc[sobre, p], t.loc[sobre, "NSE_A"], "o", ms=4, color=SERIE[0], mec="white", mew=0.4)
        ax.axhline(u05, color=SERIE[1], lw=1.1, ls="--")
        ax.axhline(u20, color=TINTA_2, lw=1.1, ls=":")
        ax.plot([opt[p]], [nse_opt], "o", ms=6, color=TINTA, mec="white", mew=1.2)
        lo, hi = rangos[p]
        ax.set_xlim(lo - 0.03 * (hi - lo), hi + 0.03 * (hi - lo))
        ax.set_xlabel(ETIQUETAS.get(p, p))
    for ax in ejes[:, 0]:
        ax.set_ylabel("NSE en A (calibración)")
    ejes[0, 0].set_ylim(0.0, nse_opt + 0.05)
    manijas = [Line2D([], [], ls="", marker=".", ms=6, color=EJE, label="Muestra LHS"),
               Line2D([], [], ls="", marker="o", ms=5, color=SERIE[0], label=f"NSE en A ≥ {u20:.3f} ({int(sobre.sum())} conjuntos)"),
               Line2D([], [], ls="", marker="o", ms=6, color=TINTA, mec="white", label=f"Óptimo de V1 ({nse_opt:.3f})"),
               Line2D([], [], color=SERIE[1], lw=1.1, ls="--", label=f"Umbral con δ = 0.05 ({u05:.3f})"),
               Line2D([], [], color=TINTA_2, lw=1.1, ls=":", label=f"Umbral con δ = 0.20 ({u20:.3f})")]
    fig.legend(handles=manijas, loc="lower center", ncols=5, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(f"Equifinalidad de M2: {int((t['NSE_A'] >= u05).sum())} conjuntos sobre el umbral del protocolo y "
                 f"{int(sobre.sum())} sobre el de δ = 0.20, de {len(t):,} válidos".replace(",", " "), fontsize=10.5,
                 fontweight="bold", color=TINTA)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(ruta)
    plt.close(fig)


def medias_bloque_b(df: pd.DataFrame, mval) -> dict:
    """Medias del bloque B de las variables que el caudal no observa directamente."""
    b = df[mval]
    return {"q_mm_d": b["q"].mean(), "ET_mm_anio": 365.25 * b["E"].mean(), "SM_mm": b["SM"].mean(),
            "SM_rel": (b["SM"] / b["FC"]).mean(), "U_mm": b["U"].mean(), "L_mm": b["L"].mean(),
            "SWE_mm": b["SWE"].mean(), "qb_sobre_q": b["q_b"].sum() / b["q"].sum()}


def estados_aceptables(sim, nombres: list, opt: dict, mval, carpeta_delta: Path, res_dir: Path) -> str | None:
    """Re-simula los aceptables del análisis complementario y resume sus estados internos en B."""
    ruta = carpeta_delta / "muestra_lhs_metricas.csv"
    if not ruta.exists():
        return None
    t = pd.read_csv(ruta)
    acept = t[t["aceptable"]].reset_index(drop=True)
    filas = [{"conjunto": "óptimo V1", "NSE_A": np.nan, "NSE_B": np.nan, "PBIAS_B": np.nan, **opt,
              **medias_bloque_b(sim(opt), mval)}]
    for i, r in acept.iterrows():
        par = {k: float(r[k]) for k in nombres}
        filas.append({"conjunto": f"LHS {i + 1}", "NSE_A": r["NSE_A"], "NSE_B": r["NSE_B"], "PBIAS_B": r["PBIAS_B"],
                      **par, **medias_bloque_b(sim(par), mval)})
    est = pd.DataFrame(filas)
    sufijo = carpeta_delta.name.replace("delta_", "")
    est.to_csv(res_dir / f"estados_aceptables_delta_{sufijo}.csv", index=False, float_format="%.5g")
    vars_ = ["q_mm_d", "ET_mm_anio", "SM_mm", "SM_rel", "U_mm", "L_mm", "SWE_mm", "qb_sobre_q"]
    a = est[est["conjunto"] != "óptimo V1"][vars_]
    resumen = pd.DataFrame({"n_conjuntos": len(a), "minimo": a.min(), "mediana": a.median(), "maximo": a.max(),
                            "maximo_sobre_minimo": a.max() / a.min(), "optimo_V1": est.iloc[0][vars_].astype(float)})
    resumen.to_csv(res_dir / f"estados_aceptables_delta_{sufijo}_resumen.csv", float_format="%.4g")
    print(resumen.to_string(float_format=lambda x: f"{x:.3f}"))
    return str(ruta.relative_to(ruta.parents[3]))


def main() -> int:
    hip = exigir_hipotesis(["equifinalidad"], False)
    res_dir, fig_dir = carpetas("equifinalidad", None, False)
    res_dir = res_dir / "perfiles"
    res_dir.mkdir(parents=True, exist_ok=True)
    F = leer_forzamientos()
    _, m, _, _, eps, q_obs = observado(False, F)
    mcal, mval = mascaras_experimento(m, "V1")
    sol = cargar_solucion("V1_M2")
    opt = {k: float(v) for k, v in sol["parametros"].items()}
    nse_opt = float(sol["metricas"]["calibracion"]["NSE"])
    rangos, _ = leer_rangos(["M2", "nieve"])
    nombres = list(rangos)
    sim = simulador_para("M2", F)

    filas = []
    for p in nombres:
        lo, hi = rangos[p]
        valores = np.linspace(lo, hi, N_PUNTOS)
        lote = {k: np.full(N_PUNTOS, opt[k]) for k in nombres}
        lote[p] = valores
        valido = lote["k2"] < lote["k1"]
        nse = np.where(valido, nse_a(sim, lote, q_obs, mcal, eps), np.nan)
        filas += [{"parametro": p, "valor": v, "posicion_en_rango": (v - lo) / (hi - lo), "valido": bool(ok),
                   "NSE_A": x} for v, ok, x in zip(valores, valido, nse)]
    perf = pd.DataFrame(filas)

    lhs = Path(res_dir.parent / "muestra_lhs_metricas.csv")
    muestra_lhs = pd.read_csv(lhs) if lhs.exists() else None
    mejores = muestra_lhs.nlargest(N_MEJORES, "NSE_A") if muestra_lhs is not None else None
    resumen = []
    for p in nombres:
        lo, hi = rangos[p]
        d = perf[perf["parametro"] == p]
        fila = {"parametro": p, "minimo_rango": lo, "maximo_rango": hi, "optimo_V1": opt[p],
                "posicion_optimo_en_rango": (opt[p] - lo) / (hi - lo)}
        for delta in DELTAS:
            fila[f"fraccion_rango_delta_{delta:.2f}"] = float((d["NSE_A"] >= nse_opt - delta).mean())
        if mejores is not None:
            fila[f"posicion_mediana_{N_MEJORES}_mejores_LHS"] = float(((mejores[p] - lo) / (hi - lo)).median())
        resumen.append(fila)
    res = pd.DataFrame(resumen).set_index("parametro")
    extra = {"NSE_optimo_V1_M2": nse_opt, "n_puntos_por_parametro": N_PUNTOS}
    for delta in DELTAS:
        prod = float(res[f"fraccion_rango_delta_{delta:.2f}"].prod())
        extra[f"producto_fracciones_delta_{delta:.2f}"] = prod
        extra[f"aceptables_esperados_en_50000_delta_{delta:.2f}"] = 50000 * prod
    if mejores is not None:
        extra[f"NSE_A_de_los_{N_MEJORES}_mejores_LHS"] = f"{mejores['NSE_A'].min():.3f} a {mejores['NSE_A'].max():.3f}"
        extra["fraccion_muestra_LHS_con_NSE_A_negativo"] = float((muestra_lhs["NSE_A"] < 0).mean())

    perf.to_csv(res_dir / "perfiles_nse_optimo.csv", index=False, float_format="%.5g")
    res.to_csv(res_dir / "perfiles_resumen.csv", float_format="%.4g")
    pd.Series(extra).to_csv(res_dir / "perfiles_extra.csv", header=["valor"])
    figura(perf, res, opt, nse_opt, fig_dir / "perfiles_nse_optimo.png")
    if muestra_lhs is not None:
        figura_dos_umbrales(muestra_lhs, rangos, opt, nse_opt, fig_dir / "puntos_nse_dos_umbrales.png")
    entrada = estados_aceptables(sim, nombres, opt, mval, res_dir.parent / "delta_0.20", res_dir)
    if entrada:
        extra["aceptables_releidos_de"] = entrada
    escribir_procedencia(res_dir, hip, [sol["_archivo"]], False, extra)
    print(res.to_string(float_format=lambda x: f"{x:.3f}"))
    print(pd.Series(extra).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
