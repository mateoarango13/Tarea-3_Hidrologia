"""Balance hídrico de largo plazo de la cuenca (§2) y comparación con la Tarea 2.

Qué hace
  1. P y q medias anuales, coeficiente de escorrentía C = q/P y ET residual P − q, en los años
     hidrológicos (abril–marzo) de los bloques A y B con q completo (≥ 95 % de días válidos;
     los faltantes NO se rellenan: q anual = media de los días válidos × días del año).
  2. Lo mismo con CR2MET v2.0 (la P de la Tarea 2) para mostrar cuánto depende P − q del producto.
  3. Comparación con la ETo FAO-56 (demanda), con la ET real de los productos de la Tarea 2
     (ERA5-Land, GLEAM v4.3a, TerraClimate, MOD16A2GF) y con la curva de Budyko–Fu
     ET/P = 1 + φ − (1 + φ^ω)^(1/ω), φ = ETo/P (ω ajustados en la Tarea 2 y ω que cierra
     el balance con P v2.5).
  4. Intercambios externos que P − q no separa: derechos consuntivos superficiales
     (CAMELS-CL, cota superior del uso, no consumo medido) y glaciares (7.2 % del área).

Salidas
  resultados/balance_largo_plazo/{balance_largo_plazo.csv, balance_anual.csv, notas.txt}
  figuras/balance_largo_plazo/{budyko_fu.png, balance_anual.png}

La comparación con la ET real simulada por cada modelo se agrega después de calibrar
(codigo/experimentos/tabla_final.py), porque depende de las soluciones.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from protocolo import UMBRAL_Q_ANUAL, cargar, tabla_anual  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DIR_RES = RAIZ / "resultados" / "balance_largo_plazo"
DIR_FIG = RAIZ / "figuras" / "balance_largo_plazo"
T2 = RAIZ / "datos" / "insumos" / "tarea2_balance"
ATRIB = RAIZ / "datos" / "insumos" / "cuenca" / "catchment_attributes.csv"
DERECHOS = RAIZ / "datos" / "insumos" / "camels_cl" / "cons_sf_wr_year.csv"
AREA_KM2 = 4839.047


def fu(phi, omega):
    """Curva de Budyko–Fu: ET/P en función del índice de aridez φ = ETo/P."""
    phi = np.asarray(phi, float)
    return 1.0 + phi - (1.0 + phi ** omega) ** (1.0 / omega)


def omega_fu(phi: float, et_sobre_p: float) -> float:
    """ω que hace pasar la curva de Fu por (φ, ET/P). Requiere 0 < ET/P < min(1, φ)."""
    return float(brentq(lambda w: fu(phi, w) - et_sobre_p, 1.0 + 1e-9, 50.0))


def _atributo(nombre: str) -> float:
    a = pd.read_csv(ATRIB, header=None, names=["atributo", "valor", "descripcion"])
    return float(a.loc[a["atributo"] == nombre, "valor"].iloc[0])


def calcular():
    cuenca, m, clasif, prot, eps = cargar()
    t = tabla_anual(cuenca, m, clasif, prot)
    anual = t[t["bloque"].isin(["A", "B"])].copy()
    completos = anual["q_anual_mm"].notna()
    usados = anual[completos]
    P25, P20 = usados["P_mm"].mean(), usados["P_v20_mm"].mean()
    q, ETo = usados["q_anual_mm"].mean(), usados["ETo_mm"].mean()

    prod = pd.read_csv(T2 / "productos_et_resumen.csv")
    ajuste = pd.read_csv(T2 / "budyko_ajuste.csv")
    w_t2_balance = float(ajuste.loc[ajuste["estimacion_ET"] == "Balance P − Q", "omega_Fu"].iloc[0])
    w_t2_productos = float(ajuste.loc[ajuste["estimacion_ET"] == "Media de productos", "omega_Fu"].iloc[0])

    filas = []
    for nombre, P, ET, fuente in [
        ("P − q con CR2MET v2.5 (oficial T3)", P25, P25 - q, "datos/base"),
        ("P − q con CR2MET v2.0 (P de la Tarea 2)", P20, P20 - q, "datos/base"),
        *[(f"{r.producto} (ET real, Tarea 2)", P25, r.ET_media_mm_anio, f"T2, {r.periodo}")
          for r in prod.itertuples() if not r.producto.startswith("Balance")],
    ]:
        phi = ETo / P
        filas.append({"estimacion": nombre, "fuente": fuente, "P_mm_anio": P, "q_mm_anio": q,
                      "ET_mm_anio": ET, "ETo_mm_anio": ETo, "C_q_sobre_P": q / P, "ET_sobre_P": ET / P,
                      "phi_ETo_sobre_P": phi, "ET_sobre_ETo": ET / ETo,
                      "omega_Fu_que_cierra": omega_fu(phi, ET / P) if 0 < ET / P < min(1.0, phi) else np.nan,
                      "ET_sobre_P_Fu_omega_T2_balance": float(fu(phi, w_t2_balance)),
                      "ET_sobre_P_Fu_omega_T2_productos": float(fu(phi, w_t2_productos))})
    resumen = pd.DataFrame(filas)

    der = pd.read_csv(DERECHOS)
    der["anio"] = pd.to_datetime(der["date"]).dt.year
    der = der[(der["anio"] >= 1981) & (der["anio"] <= 2019)]
    derechos_ls = float(der["5710001"].mean())
    derechos_mm = derechos_ls / 1000.0 * 86400 * 365.25 / (AREA_KM2 * 1e6) * 1000.0
    extras = {
        "anios_bloques_A_B": int(len(anual)), "anios_con_q_completo": int(completos.sum()),
        "anios_excluidos_por_q_incompleto": [int(a) for a in anual.index[~completos]],
        "umbral_dias_validos": UMBRAL_Q_ANUAL,
        "P_v25_mm": P25, "P_v20_mm": P20, "q_mm": q, "ETo_mm": ETo,
        "derechos_consuntivos_superficiales_l_s_media_1981_2019": derechos_ls,
        "derechos_consuntivos_mm_anio_si_se_usaran_todo_el_anio": derechos_mm,
        "IAI_Q_camels_pct": _atributo("IAI_Q"), "dam_index_camels": _atributo("dam_index"),
        "fraccion_glaciar_camels_pct": _atributo("lc_glacier"),
        "BFI_camels_1979_2010": _atributo("baseflow_index_1979_2010"),
        "frac_nieve_cr2met_camels": _atributo("frac_snow_cr2met_1979_2010"),
        "omega_T2_balance": w_t2_balance, "omega_T2_productos": w_t2_productos,
    }
    return resumen, anual, extras


def figura_budyko(resumen: pd.DataFrame, extras: dict, ruta: Path) -> None:
    """Dos paneles: espacio de Budyko completo y acercamiento a los puntos de la cuenca."""
    import matplotlib.pyplot as plt
    aplicar_estilo()
    fig, (ax, az) = plt.subplots(1, 2, figsize=(10.0, 4.6), gridspec_kw={"width_ratios": [1.0, 1.15]})
    curvas = [(extras["omega_T2_balance"], "Fu, ω de la Tarea 2 (P v2.0 − Q)", SERIE[0]),
              (extras["omega_T2_productos"], "Fu, ω de la Tarea 2 (media de productos)", SERIE[1]),
              (float(resumen["omega_Fu_que_cierra"].iloc[0]), "Fu, ω que cierra P v2.5 − q", SERIE[2])]
    marcas = ["o", "s", "^", "v", "D", "P"]
    for eje, (x0, x1), (y0, y1) in [(ax, (0.0, 2.0), (0.0, 1.05)), (az, (0.75, 1.20), (0.0, 0.45))]:
        x = np.linspace(max(x0, 0.02), x1, 400)
        eje.plot(x, np.minimum(x, 1.0), color=EJE, lw=1.2, ls="--", label="Límites de energía y de agua")
        for w, etiqueta, color in curvas:
            eje.plot(x, fu(x, w), color=color, lw=2.0, label=f"{etiqueta}: ω = {w:.2f}")
        for i, r in enumerate(resumen.itertuples()):
            propio = i < 2
            eje.plot(r.phi_ETo_sobre_P, r.ET_sobre_P, marker=marcas[i % len(marcas)], ms=8, ls="none",
                     color=TINTA if propio else TINTA_2, mfc=TINTA if propio else "white",
                     mec=TINTA if propio else TINTA_2, mew=1.4, label=r.estimacion)
        eje.set_xlim(x0, x1)
        eje.set_ylim(y0, y1)
        eje.set_xlabel("Índice de aridez φ = ETo / P  (–)")
    ax.set_ylabel("ET / P  (–)")
    ax.set_title("Espacio de Budyko")
    az.set_title("Acercamiento: Maipo en El Manzano")
    for r in resumen.iloc[:2].itertuples():
        az.annotate(f"P − q = {r.ET_mm_anio:.0f} mm/año", (r.phi_ETo_sobre_P, r.ET_sobre_P),
                    xytext=(-10, 8), textcoords="offset points", fontsize=7.5, color=TINTA, ha="right")
    manejadores, etiquetas = az.get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="lower center", ncols=3, fontsize=7.3, bbox_to_anchor=(0.5, -0.16))
    fig.suptitle("Balance de largo plazo frente a la curva de Budyko–Fu (años hidrológicos 1981–2019 con q completo)",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_anual(anual: pd.DataFrame, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    fig, ax = plt.subplots(figsize=(9.0, 3.8))
    anios = anual.index.to_numpy()
    ax.bar(anios - 0.2, anual["P_mm"], width=0.4, color=SERIE[0], label="P (CR2MET v2.5)")
    ax.bar(anios + 0.2, anual["q_anual_mm"], width=0.4, color=SERIE[1], label="q observado (años con q completo)")
    ax.plot(anios, anual["P_menos_q_mm"], color=TINTA, marker="o", ms=4, lw=1.4, label="P − q")
    ax.axhline(0, color=EJE, lw=0.8)
    ax.set_ylim(top=1.18 * float(anual["P_mm"].max()))
    ax.set_xlabel("Año hidrológico (abril–marzo; se rotula con el año de inicio)")
    ax.set_ylabel("Lámina anual (mm)")
    ax.set_title("Precipitación, caudal y ET residual por año hidrológico")
    ax.legend(loc="upper left", ncols=3)
    fig.savefig(ruta)
    plt.close(fig)


def main() -> int:
    DIR_RES.mkdir(parents=True, exist_ok=True)
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    resumen, anual, extras = calcular()
    resumen.to_csv(DIR_RES / "balance_largo_plazo.csv", index=False, float_format="%.4f")
    anual.to_csv(DIR_RES / "balance_anual.csv", float_format="%.3f")
    with open(DIR_RES / "notas.txt", "w", encoding="utf-8") as f:
        for k, v in extras.items():
            f.write(f"{k}: {v}\n")
    figura_budyko(resumen, extras, DIR_FIG / "budyko_fu.png")
    figura_anual(anual, DIR_FIG / "balance_anual.png")
    print(resumen[["estimacion", "P_mm_anio", "q_mm_anio", "ET_mm_anio", "C_q_sobre_P", "phi_ETo_sobre_P",
                   "omega_Fu_que_cierra"]].round(3).to_string(index=False))
    for k, v in extras.items():
        print(f"  {k}: {v if not isinstance(v, float) else round(v, 3)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
