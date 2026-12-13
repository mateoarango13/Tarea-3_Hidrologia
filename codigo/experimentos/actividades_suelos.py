"""Actividad 4 de §6.0A (núcleo) y diagnósticos de la actividad 6 (módulo B) con HBV (M2).

Hipótesis previa: hipotesis/B3_*.md (Bryan). Configuración: parametros/parametrizaciones_hbv.yaml.

Actividad 4: dos parametrizaciones del suelo (P1 y P2) con idéntica lluvia, ETp y SM/FC inicial
(sin ciclos de calentamiento, para que la humedad relativa inicial sea la misma). Para separar los
efectos de FC y de PERC se corren además P1 con solo FC de P2 y P1 con solo PERC de P2:
  efecto FC   = (P1 con FC de P2) − P1
  efecto PERC = (P1 con PERC de P2) − P1
  interacción = (P2 − P1) − efecto FC − efecto PERC
Se examinan SM, R, D (percolación), U, L, ET y q (medias anuales en A ∪ B y series de una ventana).
No usa caudal observado ni calibra nada nuevo (§6.0A).

Actividad 6 (diagnósticos para contrastar las hipótesis del módulo B):
  - exceso de infiltración: días con entrada líquida diaria por unidad mayor que Ks superficial
    (0–5 cm) local y que el Ks de la arcilla hipotética. A escala diaria esto NO identifica el
    mecanismo: las intensidades subdiarias pueden superar Ks aunque el total diario no lo haga;
  - exceso por saturación: días con X > 0 en P1 y en P2;
  - descarga sin lluvia: en rachas secas, cuánto del q simulado viene de L (q_b) y cuánta fusión
    hay, junto al q observado de esas rachas.

Uso: python codigo/experimentos/actividades_suelos.py [--prueba --salida DIR]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (DIR_SOL, RAIZ, argumentos, carpetas, escribir_procedencia, exigir_hipotesis,  # noqa: E402
                   observado)
from estilo_figuras import SERIE, TINTA, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from simular import simulador_para  # noqa: E402
from suelos import CAPAS, CARSEL  # noqa: E402

PERIODO = ("1981-04-01", "2020-03-31")          # A ∪ B, sin el calentamiento
FLUJOS = ["E", "R", "X", "D", "q_r", "q_b", "q"]


def parametros_base(cfg: dict, soluciones: Path) -> tuple[dict, str]:
    ruta = soluciones / f"{cfg['base']}_s2026.json"
    if ruta.exists():
        import json
        par = json.loads(ruta.read_text(encoding="utf-8"))["parametros"]
        return {k: v for k, v in par.items() if k not in ("FC", "PERC")}, ruta.name
    return dict(cfg["respaldo"]), "respaldo (no existe la solución V1_M2)"


def corridas(cfg: dict, base: dict) -> dict:
    p1, p2 = cfg["parametrizaciones"]["P1"], cfg["parametrizaciones"]["P2"]
    return {"P1": {**base, "FC": p1["FC"], "PERC": p1["PERC"]},
            "P2": {**base, "FC": p2["FC"], "PERC": p2["PERC"]},
            "P1 con FC de P2": {**base, "FC": p2["FC"], "PERC": p1["PERC"]},
            "P1 con PERC de P2": {**base, "FC": p1["FC"], "PERC": p2["PERC"]}}


def resumen(dfs: dict, LP: float) -> pd.DataFrame:
    filas = []
    for nombre, df in dfs.items():
        d = df.loc[PERIODO[0]:PERIODO[1]]
        anios = len(d) / 365.25
        fila = {"corrida": nombre, "FC_mm": float(d["FC"].iloc[0])}
        fila.update({f"{f}_mm_anio": float(d[f].sum() / anios) for f in FLUJOS})
        fila.update({"q_b_sobre_q": float(d["q_b"].sum() / d["q"].sum()), "SM_medio_mm": float(d["SM"].mean()),
                     "SM_rel_medio": float((d["SM"] / d["FC"]).mean()),
                     "dias_SM_rel_mayor_LP_pct": float(100 * ((d["SM"] / d["FC"]) > LP).mean()),
                     "dias_con_X_pct": float(100 * (d["X"] > 0).mean()),
                     "U_medio_mm": float(d["U"].mean()), "L_medio_mm": float(d["L"].mean())})
        filas.append(fila)
    t = pd.DataFrame(filas).set_index("corrida")
    efectos = {"efecto FC": t.loc["P1 con FC de P2"] - t.loc["P1"], "efecto PERC": t.loc["P1 con PERC de P2"] - t.loc["P1"],
               "P2 − P1": t.loc["P2"] - t.loc["P1"]}
    efectos["interacción"] = efectos["P2 − P1"] - efectos["efecto FC"] - efectos["efecto PERC"]
    return pd.concat([t, pd.DataFrame(efectos).T])


def ventana(cfg: dict, F) -> tuple[pd.Timestamp, pd.Timestamp]:
    if cfg["ventana_figura"] != "auto":
        return pd.Timestamp(cfg["ventana_figura"][0]), pd.Timestamp(cfg["ventana_figura"][1])
    P = pd.Series(F.P, index=F.fechas)
    ah = P.index.year - (P.index.month < 4)
    tot = P.groupby(ah).sum()
    tot = tot[(tot.index >= 2000) & (tot.index <= 2018)]          # años hidrológicos completos de B con siguiente
    a = int(tot.idxmax())
    return pd.Timestamp(f"{a}-04-01"), pd.Timestamp(f"{a + 2}-03-31")


def figura_series(dfs: dict, d0, d1, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    paneles = [("SM", "SM (mm)"), ("SM_rel", "SM / FC (–)"), ("R", "R recarga (mm/d)"), ("D", "D percolación (mm/d)"),
               ("U", "U (mm)"), ("L", "L (mm)"), ("E", "ET real (mm/d)"), ("q", "q simulado (mm/d)")]
    fig, ejes = plt.subplots(len(paneles), 1, figsize=(12.5, 14), sharex=True)
    estilos = ["-", "-", "--", ":"]
    for (nombre, df), col, ls in zip(dfs.items(), SERIE, estilos):
        d = df.loc[d0:d1].assign(SM_rel=lambda x: x["SM"] / x["FC"])
        for ax, (c, _) in zip(ejes, paneles):
            ax.plot(d.index, d[c], color=col, lw=1.1, ls=ls, label=nombre)
    for ax, (_, et) in zip(ejes, paneles):
        ax.set_ylabel(et, fontsize=8)
    ejes[0].legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=7.5)
    fig.suptitle(f"Actividad 4: dos parametrizaciones de HBV con la misma forzante y SM/FC inicial ({d0.date()} a {d1.date()})",
                 fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def figura_barras(t: pd.DataFrame, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    corr = ["P1", "P2", "P1 con FC de P2", "P1 con PERC de P2"]
    fl = ["E", "R", "D", "q_r", "q_b", "q"]
    x = np.arange(len(fl))
    ancho = 0.2
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for i, (c, col) in enumerate(zip(corr, SERIE)):
        ax.bar(x + (i - 1.5) * ancho, [t.loc[c, f"{f}_mm_anio"] for f in fl], width=ancho * 0.92, color=col, label=c)
    ax.set_xticks(x, ["ET real", "R recarga", "D percolación", "q_r rápido", "q_b lento", "q total"])
    ax.set_ylabel("Media anual en A ∪ B (mm/año)")
    ax.legend(loc="upper left", bbox_to_anchor=(1.005, 1.0), fontsize=8)
    ax.set_title("Medias anuales por corrida: los efectos de FC y de PERC por separado")
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def actividad6(F, dfs: dict, q_obs: np.ndarray, racha_min: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    capas = pd.read_csv(CAPAS)
    ks_sup = capas[capas["capa"] == "0-5cm"].set_index("unidad")["Ks_cm_dia"] * 10.0           # mm/d
    ks_arcilla = float(pd.read_csv(CARSEL).set_index("clase_textural_usda").loc["Clay", "Ks_cm_dia"]) * 10.0
    df1 = dfs["P1"]
    sel = (df1.index >= PERIODO[0]) & (df1.index <= PERIODO[1])
    filas = []
    for i in range(1, F.n_unidades + 1):
        col = f"entrada_liquida_U{i}"
        x = df1[col].to_numpy()[sel] if col in df1 else F.P_u[sel, i - 1]
        filas.append({"unidad": i, "entrada_liquida_max_mm_d": float(x.max()), "p99_9_mm_d": float(np.percentile(x, 99.9)),
                      "Ks_superficial_local_mm_d": float(ks_sup.loc[i]), "dias_sobre_Ks_local": int((x > ks_sup.loc[i]).sum()),
                      "Ks_arcilla_hipotetica_mm_d": ks_arcilla, "dias_sobre_Ks_arcilla": int((x > ks_arcilla).sum())})
    exceso = pd.DataFrame(filas)
    for nombre in ("P1", "P2"):
        d = dfs[nombre].loc[PERIODO[0]:PERIODO[1]]
        exceso[f"dias_con_X_{nombre}_cuenca"] = int((d["X"] > 0).sum())
    P = pd.Series(F.P, index=F.fechas)
    seco = ((P < 1.0) & (P.index >= PERIODO[0]) & (P.index <= PERIODO[1])).to_numpy()
    rachas, ini = [], None
    for i, s in enumerate(np.r_[seco, False]):
        if s and ini is None:
            ini = i
        elif not s and ini is not None:
            if i - ini >= racha_min:
                rachas.append((ini, i - 1))
            ini = None
    filas = []
    for a, b in rachas:
        for nombre in ("P1", "P2"):
            d = dfs[nombre].iloc[a:b + 1]
            qo = q_obs[a:b + 1]
            filas.append({"desde": d.index[0].date(), "hasta": d.index[-1].date(), "dias": b - a + 1, "corrida": nombre,
                          "q_sim_medio_mm_d": float(d["q"].mean()), "fraccion_q_b": float(d["q_b"].sum() / max(d["q"].sum(), 1e-12)),
                          "fusion_media_mm_d": float(d["fusion"].mean()), "L_inicio_mm": float(d["L"].iloc[0]),
                          "L_fin_mm": float(d["L"].iloc[-1]),
                          "q_obs_medio_mm_d": float(np.nanmean(qo)) if np.isfinite(qo).any() else np.nan,
                          "dias_con_q_obs": int(np.isfinite(qo).sum())})
    return exceso, pd.DataFrame(filas)


def main(argv=None) -> int:
    args = argumentos(__doc__.splitlines()[0]).parse_args(argv)
    hip = exigir_hipotesis(["actividades_suelos"], args.prueba)
    res, fig = carpetas("actividades_suelos", args.salida, args.prueba)
    with open(RAIZ / "parametros" / "parametrizaciones_hbv.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    F = leer_forzamientos()
    base, origen = parametros_base(cfg, args.soluciones if args.soluciones else DIR_SOL)
    sim = simulador_para("M2", F, estados0={"SM_rel": cfg["SM_rel_inicial"]}, ciclos_calentamiento=0)
    dfs = {nombre: sim(par) for nombre, par in corridas(cfg, base).items()}
    t = resumen(dfs, base["LP"])
    t.to_csv(res / "parametrizaciones_resumen.csv", float_format="%.4f")
    d0, d1 = ventana(cfg, F)
    figura_series(dfs, d0, d1, fig / "parametrizaciones_series.png")
    figura_barras(t, fig / "parametrizaciones_medias_anuales.png")
    *_, q_obs = observado(args.prueba, F)
    exceso, rachas = actividad6(F, dfs, q_obs, cfg["racha_seca_min_d"])
    exceso.to_csv(res / "exceso_infiltracion_saturacion.csv", index=False, float_format="%.3f")
    rachas.to_csv(res / "descarga_en_rachas_secas.csv", index=False, float_format="%.4f")
    escribir_procedencia(res, hip, [origen], args.prueba,
                         {"parametros_comunes": base, "parametrizaciones": cfg["parametrizaciones"],
                          "SM_rel_inicial": cfg["SM_rel_inicial"], "ventana_figura": [str(d0.date()), str(d1.date())]})
    cols = ["FC_mm", "E_mm_anio", "R_mm_anio", "X_mm_anio", "D_mm_anio", "q_r_mm_anio", "q_b_mm_anio", "q_mm_anio",
            "q_b_sobre_q", "SM_rel_medio"]
    with pd.option_context("display.width", 220):
        print(t[cols].round(2).to_string())
        print(exceso.round(1).to_string(index=False))
        print(rachas.groupby("corrida")[["dias", "q_sim_medio_mm_d", "fraccion_q_b", "fusion_media_mm_d", "q_obs_medio_mm_d"]]
              .mean().round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
