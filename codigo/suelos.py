"""Física de suelos (§6.0A): actividad 1 (núcleo) y actividades 2 y 3 (módulo B).

Actividad 1 · perfiles y almacenamiento
  - Perfiles por unidad y capa (HiHydroSoil v2.0 + OpenLandMap, 6 capas de 0 a 200 cm): arena,
    limo, arcilla, θs, θFC, θWP, Ks y clase USDA, con unidades y profundidades.
  - AWC = Σ (θFC − θWP)·Δz por capa (agua disponible) frente a almacenamiento total Σ θs·Δz y
    agua drenable Σ (θs − θFC)·Δz, en 0–1 m (profundidad radicular de referencia) y 0–2 m.
  - Incertidumbre de la definición de capacidad de campo: HiHydroSoil usa θFC a |ψ| = 100 cm
    (pF 2.0); con los MISMOS parámetros de van Genuchten se recalcula a 330 cm (pF 2.5, la del
    laboratorio 11). Y de la fuente: parámetros locales frente a Carsel y Parrish (1988) de la clase.
  - Mapa de unidades con su AWC.
Actividad 2 · curvas θ(ψ) y K(θ) (van Genuchten–Mualem, la misma forma del laboratorio 10)
  Se = [1 + (α|ψ|)ⁿ]⁻ᵐ, m = 1 − 1/n, θ = θr + (θs − θr)·Se, K = Ks·Se^½·[1 − (1 − Se^(1/m))^m]²
  Perfiles: U1 (0–5 cm y 100–200 cm) y U5 (0–5 cm) con parámetros LOCALES, y un perfil
  HIPOTÉTICO contrastante de arcilla (Carsel y Parrish, 1988), porque la cuenca es casi homogénea
  (franco arenosa). Comparación a igual succión y a igual saturación efectiva. Ks viene de la
  función de pedotransferencia documentada de HiHydroSoil (Simons et al., 2020), no de la clase.
Actividad 3 · flujo saturado y acuífero libre (supuestos explícitos, con sensibilidad)
  Darcy entre dos cargas: j = −K·(H2 − H1)/L; Q = j·A_trans; velocidad en los poros v = j/ne.
  Acuífero libre: ΔV = Sy·A·Δh, con Sy ≈ θs − θFC de la capa profunda (100–200 cm) como cota.

Salidas: resultados/suelos/*.csv y figuras/suelos/*.png
Uso: python codigo/suelos.py            (actividad 2 solo con hipotesis/B3_*.md con commit)
     python codigo/suelos.py --prueba --salida DIR
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo_figuras import EJE, SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DIR_RES = RAIZ / "resultados" / "suelos"
DIR_FIG = RAIZ / "figuras" / "suelos"
CAPAS = RAIZ / "datos" / "base" / "suelos_unidades_por_capa.csv"
CARSEL = RAIZ / "datos" / "suelos" / "carsel_parrish_1988_van_genuchten.csv"
UNIDADES = RAIZ / "datos" / "unidades" / "unidades.geojson"


# ------------------------------------------------------------------ van Genuchten–Mualem
def saturacion_efectiva(psi_cm, alpha, n):
    m = 1.0 - 1.0 / n
    return (1.0 + (alpha * np.abs(np.asarray(psi_cm, float))) ** n) ** (-m)


def theta(psi_cm, theta_r, theta_s, alpha, n):
    return theta_r + (theta_s - theta_r) * saturacion_efectiva(psi_cm, alpha, n)


def conductividad(Se, Ks, n):
    m = 1.0 - 1.0 / n
    Se = np.asarray(Se, float)
    return Ks * Se ** 0.5 * (1.0 - (1.0 - Se ** (1.0 / m)) ** m) ** 2


def psi_de_Se(Se, alpha, n):
    m = 1.0 - 1.0 / n
    return (np.asarray(Se, float) ** (-1.0 / m) - 1.0) ** (1.0 / n) / alpha


# ------------------------------------------------------------------ actividad 1
def almacenamiento(capas: pd.DataFrame, z_max_mm: float) -> pd.DataFrame:
    filas = []
    for u, c in capas.groupby("unidad"):
        dz = (np.minimum(c["z_inf_mm"], z_max_mm) - np.minimum(c["z_sup_mm"], z_max_mm)).clip(lower=0).to_numpy()
        th330 = theta(330.0, c["theta_r"], c["theta_s"], c["alpha"], c["N"]).to_numpy()
        filas.append({"unidad": int(u), "profundidad_mm": z_max_mm,
                      "AWC_FC100_mm": float(np.sum((c["theta_FC"] - c["theta_WP"]).to_numpy() * dz)),
                      "AWC_FC330_mm": float(np.sum((th330 - c["theta_WP"].to_numpy()) * dz)),
                      "almacenamiento_total_mm": float(np.sum(c["theta_s"].to_numpy() * dz)),
                      "agua_drenable_mm": float(np.sum((c["theta_s"] - c["theta_FC"]).to_numpy() * dz)),
                      "agua_no_disponible_mm": float(np.sum(c["theta_WP"].to_numpy() * dz)),
                      "Ks_media_geometrica_cm_d": float(np.exp(np.sum(np.log(c["Ks_cm_dia"].to_numpy()) * dz) / dz.sum()))})
    return pd.DataFrame(filas)


def figura_perfiles(capas: pd.DataFrame, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    fig, ejes = plt.subplots(1, 4, figsize=(12, 4.6), sharey=True)
    for i, (u, c) in enumerate(capas.groupby("unidad")):
        z = (c["z_sup_mm"] + c["z_inf_mm"]).to_numpy() / 2 / 10.0
        col = SERIE[i]
        ejes[0].plot(c["arena_pct"], z, marker="o", ms=4, color=col, label=f"U{u}")
        ejes[0].plot(c["arcilla_pct"], z, marker="s", ms=4, color=col, ls="--")
        ejes[1].plot(c["theta_s"], z, marker="o", ms=4, color=col)
        ejes[1].plot(c["theta_FC"], z, marker="s", ms=4, color=col, ls="--")
        ejes[1].plot(c["theta_WP"], z, marker="^", ms=4, color=col, ls=":")
        ejes[2].plot(c["AWC_capa_mm"] / c["dz_mm"] * 1000, z, marker="o", ms=4, color=col)
        ejes[3].plot(c["Ks_cm_dia"], z, marker="o", ms=4, color=col)
    ejes[0].invert_yaxis()
    ejes[0].set_ylabel("Profundidad (cm, punto medio de la capa)")
    ejes[0].set_xlabel("Arena (—) y arcilla (- -) (%)")
    ejes[1].set_xlabel("θs (—), θFC (- -), θWP (···) (m³/m³)")
    ejes[2].set_xlabel("AWC por metro de suelo (mm/m)")
    ejes[3].set_xlabel("Ks (cm/d)")
    ejes[3].set_xscale("log")
    ejes[0].legend(loc="lower left")
    fig.suptitle("Perfiles de HiHydroSoil v2.0 + OpenLandMap por unidad de elevación (0–200 cm)",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_mapa(awc: pd.DataFrame, ruta: Path) -> None:
    """Unidades coloreadas por banda de elevación (rampa de un solo tono, clara → oscura con la altura).
    El AWC va en la leyenda y no en el color: varía apenas 8 % entre unidades y una rampa de color
    exageraría esa diferencia."""
    import geopandas as gpd
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    aplicar_estilo()
    g = gpd.read_file(UNIDADES).merge(awc, on="unidad").sort_values("unidad").to_crs(32719)   # UTM 19S
    rampa = ["#cfe2fb", "#8dbcf3", "#4a95e6", "#1f6cc4", "#0b3d78"]
    fig, ax = plt.subplots(figsize=(5.2, 6.8))
    for r, col in zip(g.itertuples(), rampa):
        gpd.GeoSeries([r.geometry], crs=g.crs).plot(ax=ax, color=col, edgecolor="white", linewidth=0.3)
    gpd.GeoSeries([g.union_all()], crs=g.crs).boundary.plot(ax=ax, color=TINTA, linewidth=0.8)
    manijas = [Patch(facecolor=col, edgecolor="none",
                     label=f"{r.nombre.replace('_', ' ')} m · {r.area_km2:.0f} km²\n"
                           f"AWC {r.AWC_FC100_mm:.0f} mm (θFC a 100 cm) · {r.AWC_FC330_mm:.0f} mm (a 330 cm)")
               for r, col in zip(g.itertuples(), rampa)]
    ax.legend(handles=manijas, loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=7.5, frameon=False,
              title="Unidad de elevación (AWC de 0 a 1 m)", title_fontsize=8, labelspacing=1.1, handleheight=1.6)
    ax.set_axis_off()
    ax.set_title("Unidades de elevación y agua disponible (AWC) del suelo, 0–1 m")
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ actividad 2
def perfiles_seleccionados(capas: pd.DataFrame, cp: pd.DataFrame) -> pd.DataFrame:
    def local(u, capa, etiqueta):
        c = capas[(capas["unidad"] == u) & (capas["capa"] == capa)].iloc[0]
        return {"perfil": etiqueta, "fuente": "HiHydroSoil v2.0 (local)", "theta_r": c["theta_r"], "theta_s": c["theta_s"],
                "alpha_1_cm": c["alpha"], "n": c["N"], "Ks_cm_d": c["Ks_cm_dia"], "clase": c["clase_usda"]}

    def clase(nombre, etiqueta):
        c = cp[cp["clase_textural_usda"] == nombre].iloc[0]
        return {"perfil": etiqueta, "fuente": "Carsel y Parrish (1988)", "theta_r": c["theta_r"], "theta_s": c["theta_s"],
                "alpha_1_cm": c["alpha_1_cm"], "n": c["n"], "Ks_cm_d": c["Ks_cm_dia"], "clase": nombre}

    return pd.DataFrame([local(1, "0-5cm", "U1 0–5 cm"), local(1, "100-200cm", "U1 100–200 cm"),
                         local(5, "0-5cm", "U5 0–5 cm"), clase("Sandy loam", "Franco arenoso (clase, referencia)"),
                         clase("Clay", "Arcilla HIPOTÉTICA contrastante")])


def comparaciones_vg(perf: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    a_succion, a_Se = [], []
    for r in perf.itertuples():
        for psi in (10.0, 100.0, 330.0, 15000.0):
            Se = float(saturacion_efectiva(psi, r.alpha_1_cm, r.n))
            a_succion.append({"perfil": r.perfil, "psi_cm": psi, "theta": float(theta(psi, r.theta_r, r.theta_s, r.alpha_1_cm, r.n)),
                              "Se": Se, "K_cm_d": float(conductividad(Se, r.Ks_cm_d, r.n))})
        for Se in (0.3, 0.5, 0.8):
            a_Se.append({"perfil": r.perfil, "Se": Se, "theta": r.theta_r + (r.theta_s - r.theta_r) * Se,
                         "psi_cm": float(psi_de_Se(Se, r.alpha_1_cm, r.n)), "K_cm_d": float(conductividad(Se, r.Ks_cm_d, r.n))})
    return pd.DataFrame(a_succion), pd.DataFrame(a_Se)


def figura_curvas(perf: pd.DataFrame, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    psi = np.logspace(0, 5, 300)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.5))
    for i, r in enumerate(perf.itertuples()):
        col, ls = SERIE[i], ("--" if "Carsel" in r.fuente else "-")
        th = theta(psi, r.theta_r, r.theta_s, r.alpha_1_cm, r.n)
        Se = saturacion_efectiva(psi, r.alpha_1_cm, r.n)
        a1.plot(th, psi, color=col, ls=ls, label=r.perfil)
        a2.plot(th, conductividad(Se, r.Ks_cm_d, r.n), color=col, ls=ls, label=r.perfil)
    for v, txt in ((100, "pF 2.0"), (330, "pF 2.5"), (15000, "pF 4.2")):
        a1.axhline(v, color=EJE, lw=0.8)
        a1.annotate(txt, (0.99, v), xycoords=a1.get_yaxis_transform(), xytext=(0, 2), textcoords="offset points",
                    ha="right", va="bottom", fontsize=7, color=TINTA_2)
    a1.set_yscale("log")
    a1.set_xlabel("θ (m³/m³)")
    a1.set_ylabel("Succión |ψ| (cm)")
    a1.set_title("Retención θ(ψ)")
    a2.set_yscale("log")
    a2.set_ylim(1e-8, 1e3)
    a2.set_xlabel("θ (m³/m³)")
    a2.set_ylabel("K (cm/d)")
    a2.set_title("Conductividad K(θ), van Genuchten–Mualem")
    a2.legend(loc="lower right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


# ------------------------------------------------------------------ actividad 3
def darcy(capas: pd.DataFrame) -> pd.DataFrame:
    """Ejemplo con supuestos explícitos y sensibilidad (una variable a la vez)."""
    prof = capas[capas["capa"] == "100-200cm"]
    K_base = float(np.exp(np.log(prof["Ks_cm_dia"]).mean())) / 100.0          # m/d, media geométrica de las unidades
    Sy_base = float((prof["theta_s"] - prof["theta_FC"]).mean())               # cota del rendimiento específico
    base = {"K_m_d": K_base, "H1_m": 10.0, "H2_m": 8.0, "L_m": 500.0, "espesor_saturado_m": 20.0, "ancho_m": 1000.0,
            "ne": Sy_base, "Sy": Sy_base, "area_km2": 518.9, "dh_m": 1.0}
    variantes = [("base", {})] + [(f"K × {f:g}", {"K_m_d": K_base * f}) for f in (0.1, 10.0)] + \
                [(f"Sy = {v:g}", {"Sy": v}) for v in (0.05, 0.2)] + [("gradiente × 2", {"H2_m": 6.0})]
    filas = []
    for nombre, cambio in variantes:
        p = {**base, **cambio}
        gradiente = (p["H1_m"] - p["H2_m"]) / p["L_m"]
        j = p["K_m_d"] * gradiente                              # m/d, flujo de Darcy (de H1 hacia H2)
        Q = j * p["espesor_saturado_m"] * p["ancho_m"]          # m³/d por la sección transversal
        dV = p["Sy"] * p["area_km2"] * 1e6 * p["dh_m"]          # m³ por Δh en el área A
        filas.append({"caso": nombre, **p, "gradiente": gradiente, "j_darcy_m_d": j, "v_poros_m_d": j / p["ne"],
                      "Q_m3_d": Q, "Q_l_s": Q * 1000 / 86400, "dV_acuifero_m3": dV,
                      "dV_lamina_sobre_A_mm": p["Sy"] * p["dh_m"] * 1000,
                      "dV_lamina_sobre_cuenca_mm": dV / (4839.047e6) * 1000})
    return pd.DataFrame(filas)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Física de suelos (§6.0A), actividades 1, 2 y 3")
    ap.add_argument("--prueba", action="store_true", help="corre la actividad 2 sin hipótesis, con salida aparte")
    ap.add_argument("--salida", type=Path, default=None, help="carpeta de salida (exigida con --prueba)")
    args = ap.parse_args(argv)
    global DIR_RES, DIR_FIG
    if args.prueba:
        if args.salida is None:
            raise SystemExit("--prueba exige --salida (fuera de resultados/ y figuras/)")
        DIR_RES, DIR_FIG = args.salida / "resultados" / "suelos", args.salida / "figuras" / "suelos"
    # La actividad 2 contrasta una hipótesis sobre dos texturas (§6.0A) con las curvas: va después
    # del commit de hipotesis/B3_*.md. Las actividades 1 y 3 son descripción de datos y un cálculo
    # con supuestos explícitos.
    sys.path.insert(0, str(RAIZ / "codigo" / "experimentos"))
    from comun import exigir_hipotesis
    try:
        hip = exigir_hipotesis(["actividades_suelos"], args.prueba)
        hacer_2 = True
    except SystemExit:
        print("Actividad 2 (curvas θ(ψ) y K(θ)) omitida hasta el commit de hipotesis/B3_*.md; se corren 1 y 3.")
        hip, hacer_2 = [], False
    DIR_RES.mkdir(parents=True, exist_ok=True)
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    capas = pd.read_csv(CAPAS)
    cp = pd.read_csv(CARSEL)
    capas.to_csv(DIR_RES / "perfiles_por_capa.csv", index=False, float_format="%.4f")
    awc = pd.concat([almacenamiento(capas, 1000.0), almacenamiento(capas, 2000.0)], ignore_index=True)
    awc.to_csv(DIR_RES / "almacenamiento_por_unidad.csv", index=False, float_format="%.2f")
    figura_perfiles(capas, DIR_FIG / "perfiles_suelo.png")
    figura_mapa(awc[awc["profundidad_mm"] == 1000.0], DIR_FIG / "mapa_awc_unidades.png")
    if hacer_2:
        perf = perfiles_seleccionados(capas, cp)
        perf.to_csv(DIR_RES / "perfiles_van_genuchten.csv", index=False, float_format="%.4f")
        s, e = comparaciones_vg(perf)
        s.to_csv(DIR_RES / "comparacion_igual_succion.csv", index=False, float_format="%.6g")
        e.to_csv(DIR_RES / "comparacion_igual_Se.csv", index=False, float_format="%.6g")
        figura_curvas(perf, DIR_FIG / "curvas_retencion_conductividad.png")
        (DIR_RES / "procedencia_actividad2.txt").write_text(f"hipótesis: {hip}\nprueba: {args.prueba}\n", encoding="utf-8")
    d = darcy(capas)
    d.to_csv(DIR_RES / "darcy_acuifero_libre.csv", index=False, float_format="%.6g")
    with pd.option_context("display.width", 200, "display.max_columns", 12):
        print(awc.round(1).to_string(index=False))
        if hacer_2:
            print(s[s["psi_cm"].isin([100.0, 330.0])].round(4).to_string(index=False))
        print(d[["caso", "K_m_d", "Sy", "gradiente", "j_darcy_m_d", "v_poros_m_d", "Q_l_s", "dV_lamina_sobre_A_mm",
                 "dV_lamina_sobre_cuenca_mm"]].round(5).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
