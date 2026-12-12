"""Tabla final de parámetros y métricas (§5, §6.4), firmas simuladas (§6.1) y ET simulada frente al
balance de largo plazo (§2). Lee TODAS las soluciones de parametros/soluciones/.

Hipótesis previa: hipotesis/C1_*.md (Tomás), la misma que exige la calibración.

Salidas (resultados/tabla_final/ y figuras/tabla_final/)
  - parametros_metricas.csv: una fila por calibración y semilla: parámetros, NSE, KGE (r, α, β),
    PBIAS, NSElog, MAE y RMSE en calibración y validación, simulaciones, segundos, convergencia y
    máximo residual del balance independiente (codigo/balance.py).
  - firmas_V1.csv: firmas del observado y de cada modelo de V1 en B, con la MISMA máscara (días
    de B con caudal observado): q medio, Q5/Q50/Q95, pendiente de la CDC, C, BFI de Ladson,
    máximos anuales, día de mitad del caudal y recesiones; para HBV, además q_b/q simulado
    (componente lento del modelo, que no es lo mismo que el BFI del filtro).
  - et_largo_plazo.csv: ET real simulada media anual en A ∪ B frente a P − q y a los productos.
  - Figuras: curva de duración y ciclo mensual en B; hidrograma del año mediano de B; NSE en
    calibración y validación por experimento.

Uso: python codigo/experimentos/tabla_calibraciones.py [--prueba --soluciones DIR --salida DIR]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
from comun import argumentos, carpetas, escribir_procedencia, observado  # noqa: E402
from balance import resumen as resumen_balance  # noqa: E402
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from firmas import ciclo_mensual, curva_duracion, firmas  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from protocolo import mascaras_experimento, tabla_anual  # noqa: E402
from simular import simulador_para  # noqa: E402

comun.HIPOTESIS.setdefault("calibracion", ("C1_*.md", "Tomás (C)"))
COLORES = {"Observado": TINTA, "M1": SERIE[1], "M2": SERIE[0], "M4a": SERIE[2], "M4b": SERIE[4], "M2N": SERIE[6]}


def leer_soluciones(directorio: Path) -> list[dict]:
    sols = []
    for ruta in sorted(directorio.glob("*.json")):
        d = json.loads(ruta.read_text(encoding="utf-8"))
        d["_archivo"] = ruta.name
        sols.append(d)
    if not sols:
        raise SystemExit(f"No hay soluciones en {directorio}: corra primero las calibraciones.")
    return sols


def tabla_parametros(sols: list[dict], F) -> pd.DataFrame:
    filas = []
    for s in sols:
        fila = {"id": s["id"], "modelo": s["modelo"], "experimento": s["experimento"], "criterio": s["criterio"],
                "semilla": s["semilla"], "simulaciones": s.get("evaluaciones_contadas"),
                "segundos": s.get("segundos"), "convergio": s["de"]["success"], "generaciones": s["de"]["nit"],
                "penalizadas": s.get("evaluaciones_no_definidas_penalizadas"), "archivo": s["_archivo"]}
        fila.update({f"par_{k}": v for k, v in s["parametros"].items()})
        for per, met in s["metricas"].items():
            for k in ("NSE", "KGE", "KGE_r", "KGE_alfa", "KGE_beta", "PBIAS", "NSElog", "MAE", "RMSE"):
                fila[f"{k}_{per}"] = met.get(k)
        df = simulador_para(s["modelo"], F)(s["parametros"])
        bal = resumen_balance(df)
        fila["balance_max_residual_mm"] = max(v["max_abs_dia"] for v in bal["compartimentos"].values())
        fila["balance_cierra"] = bal["cierra"]
        filas.append(fila)
    return pd.DataFrame(filas)


def figura_nse(t: pd.DataFrame, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    d = t.sort_values(["experimento", "modelo", "criterio", "semilla"]).reset_index(drop=True)
    etiquetas = d["id"] + " · s" + d["semilla"].astype(str)
    y = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(d) + 1.4))
    ax.barh(y - 0.2, d["NSE_calibracion"], height=0.38, color=SERIE[0], label="Calibración")
    ax.barh(y + 0.2, d["NSE_validacion"], height=0.38, color=SERIE[1], label="Validación")
    ax.set_yticks(y, etiquetas)
    ax.invert_yaxis()
    ax.set_xlabel("NSE (–)")
    ax.set_xlim(min(0.0, float(np.nanmin(d[["NSE_calibracion", "NSE_validacion"]].to_numpy())) - 0.05), 1.0)
    ax.legend(loc="lower right")
    ax.set_title("NSE en calibración y validación por calibración y semilla")
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figuras_firmas(series: dict, q_obs, fechas, mval, anual: pd.DataFrame, fig_dir: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    mascara = mval & np.isfinite(q_obs)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    for nombre, q in {"Observado": q_obs, **series}.items():
        cdc = curva_duracion(q, mascara)
        a1.plot(100 * cdc.iloc[:, 0], cdc.iloc[:, 1], color=COLORES.get(nombre, TINTA_2), lw=2.0 if nombre == "Observado" else 1.5,
                label=nombre)
        cm = ciclo_mensual(q, fechas, mascara)
        meses = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3]
        a2.plot(range(12), cm.reindex(meses).to_numpy(), color=COLORES.get(nombre, TINTA_2), marker="o", ms=4,
                lw=2.0 if nombre == "Observado" else 1.5, label=nombre)
    a1.set_yscale("log")
    a1.set_xlabel("Probabilidad de excedencia (%)")
    a1.set_ylabel("q (mm/d, escala log)")
    a1.set_title("Curva de duración, bloque B")
    a2.set_xticks(range(12), ["abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic", "ene", "feb", "mar"])
    a2.set_ylabel("q medio (mm/d)")
    a2.set_title("Ciclo mensual, bloque B (año hidrológico)")
    a2.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "cdc_y_ciclo_mensual_B.png")
    plt.close(fig)
    # hidrograma del año hidrológico de B con P más cercana a la mediana
    anB = anual[anual["bloque"] == "B"]
    anio = int((anB["P_mm"] - anB["P_mm"].median()).abs().idxmin())
    sel = (fechas >= pd.Timestamp(f"{anio}-04-01")) & (fechas <= pd.Timestamp(f"{anio + 1}-03-31"))
    fig, ax = plt.subplots(figsize=(11, 3.8))
    for nombre, q in {"Observado": q_obs, **series}.items():
        ax.plot(fechas[sel], q[sel], color=COLORES.get(nombre, TINTA_2), lw=2.0 if nombre == "Observado" else 1.3, label=nombre)
    ax.set_ylabel("q (mm/d)")
    ax.set_title(f"Año hidrológico {anio}/{anio + 1} (P más cercana a la mediana de B)")
    ax.legend(loc="upper left", ncols=len(series) + 1)
    fig.tight_layout()
    fig.savefig(fig_dir / "hidrograma_anio_mediano_B.png")
    plt.close(fig)


def main(argv=None) -> int:
    args = argumentos(__doc__.splitlines()[0]).parse_args(argv)
    hip = comun.exigir_hipotesis(["calibracion"], args.prueba)
    res, fig = carpetas("tabla_final", args.salida, args.prueba)
    F = leer_forzamientos()
    cuenca, m, clasif, prot, eps, q_obs = observado(args.prueba, F)
    sols = leer_soluciones(args.soluciones)
    t = tabla_parametros(sols, F)
    t.to_csv(res / "parametros_metricas.csv", index=False, float_format="%.5g")
    figura_nse(t, fig / "nse_calibracion_validacion.png")

    mcal, mval = mascaras_experimento(m, "V1")
    mascara = mval & np.isfinite(q_obs)
    P = cuenca["P_mm"].to_numpy()
    filas = [{"serie": "Observado", **firmas(q_obs, P, F.fechas, mascara)}]
    series, et = {}, []
    v1 = [s for s in sols if s["experimento"] == "V1" and s["criterio"] == "NSE" and s["semilla"] == comun.SEMILLA]
    periodo = (F.fechas >= pd.Timestamp("1981-04-01")) & (F.fechas <= pd.Timestamp("2020-03-31"))
    anios = periodo.sum() / 365.25
    for s in v1:
        df = simulador_para(s["modelo"], F)(s["parametros"])
        q = df["q"].to_numpy()
        series[s["modelo"]] = q
        fila = {"serie": s["modelo"], **firmas(q, P, F.fechas, mascara)}
        if "q_b" in df:
            fila["q_b_sobre_q_simulado"] = float(df["q_b"].to_numpy()[mascara].sum() / q[mascara].sum())
        filas.append(fila)
        et.append({"modelo": s["modelo"], "ET_simulada_mm_anio": float(df["E"].to_numpy()[periodo].sum() / anios),
                   "P_modelo_mm_anio": float(df["P"].to_numpy()[periodo].sum() / anios),
                   "q_simulado_mm_anio": float(q[periodo].sum() / anios)})
    pd.DataFrame(filas).to_csv(res / "firmas_V1.csv", index=False, float_format="%.5g")
    ruta_blp = comun.RAIZ / "resultados" / "balance_largo_plazo" / "balance_largo_plazo.csv"
    et_t = pd.DataFrame(et)
    if ruta_blp.exists():
        blp = pd.read_csv(ruta_blp)
        for r in blp.itertuples():
            et_t[f"ET[{r.estimacion}]"] = r.ET_mm_anio
    et_t.to_csv(res / "et_largo_plazo.csv", index=False, float_format="%.2f")
    anual = tabla_anual(cuenca, m, clasif, prot)
    if series:
        figuras_firmas(series, q_obs, F.fechas, mval, anual, fig)
    escribir_procedencia(res, hip, [s["_archivo"] for s in sols], args.prueba)
    with pd.option_context("display.width", 220, "display.max_columns", 14):
        print(t[["id", "semilla", "NSE_calibracion", "NSE_validacion", "KGE_calibracion", "KGE_validacion",
                 "PBIAS_validacion", "simulaciones", "segundos", "balance_cierra"]].round(3).to_string(index=False))
        print(et_t.round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
