"""Tormentas de diseño por bloques alternos, SCS-CN e hidrograma triangular (§4.2, módulo C).

Hipótesis previa: hipotesis/A3_*.md (Mateo). Configuración: parametros/tormentas_scs.yaml.

Para cada tormenta (tres contrastantes) y cada condición antecedente (I, II, III):
  P total, Pe, Pe/P, CN usado, Ia, Qp, tiempo al pico y verificación de volumen
  Σ Q·Δt / (Pe·A) ≈ 1. Tp = Δt/2 + 0.6·tc (NRCS) si la cuenca da tc; si no, el Tp de la
  configuración. Además, sensibilidad de Qp al tc (fórmulas de la Tarea 2) en condición II.
No usa caudales observados ni requiere calibración (§4.2).

Uso: python codigo/experimentos/tormentas_scs.py [--prueba --salida DIR]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import RAIZ, argumentos, carpetas, escribir_procedencia, exigir_hipotesis  # noqa: E402
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from scs_cn import bloques_alternos, cn_condicion, idf_laboratorio, idf_tarea2, tormenta  # noqa: E402

IDF = {"tarea2": idf_tarea2, "laboratorio": idf_laboratorio}
COLOR_COND = {"I": SERIE[1], "II": SERIE[3], "III": SERIE[0]}


def tp_horas(cfg: dict, dt_h: float, tc_min: float | None = None) -> float:
    tc = tc_min if tc_min is not None else cfg.get("tc_min")
    if tc is None:
        return float(cfg["Tp_h"])
    return dt_h / 2.0 + 0.6 * tc / 60.0


def figura(resultados: dict, nombre_t: str, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    r2 = resultados["II"]
    dt = r2["t_h"][1] - r2["t_h"][0]
    n = len(r2["P_mm"])
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True, gridspec_kw={"height_ratios": [1, 1.6]})
    t_b = np.arange(n) * dt
    a1.bar(t_b, r2["P_mm"] / dt, width=dt, align="edge", color=TINTA_2, label="P (bloques alternos)")
    a1.bar(t_b, r2["Pe_mm"] / dt, width=dt, align="edge", color=SERIE[0], label="Pe, condición II")
    a1.set_ylabel("Intensidad (mm/h)")
    a1.legend(loc="upper right")
    for cond, r in resultados.items():
        a2.plot(r["t_h"], r["caudal_m3s"], color=COLOR_COND[cond], lw=1.8,
                label=f"CN({cond}) = {r['CN']:.1f}: Pe = {r['Pe_total_mm']:.1f} mm, Qp = {r['Qp_m3s']:.2f} m³/s")
    a2.set_xlabel("Tiempo desde el inicio de la tormenta (h)")
    a2.set_ylabel("Q (m³/s)")
    a2.legend(loc="upper right")
    fig.suptitle(nombre_t, fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    args = argumentos(__doc__.splitlines()[0]).parse_args(argv)
    hip = exigir_hipotesis(["tormentas_scs"], args.prueba)
    res, fig = carpetas("tormentas_scs", args.salida, args.prueba)
    with open(RAIZ / "parametros" / "tormentas_scs.yaml", encoding="utf-8") as f:
        todo = yaml.safe_load(f)
    cfg = todo[todo["usar"]]
    idf = IDF[cfg["idf"]]
    dt_h = cfg["dt_min"] / 60.0
    Tp = tp_horas(cfg, dt_h)
    filas = []
    for tm in cfg["tormentas"]:
        bloques = bloques_alternos(idf, tm["T"], tm["duracion_h"], dt_h, tm["posicion"])
        resultados = {}
        for cond in todo["condiciones_antecedentes"]:
            CN = cn_condicion(cfg["CN_II"], cond)
            r = tormenta(bloques, CN, cfg["area_km2"], Tp, dt_h, todo["lambda_Ia"])
            resultados[cond] = r
            filas.append({"tormenta": tm["id"], "T_anios": tm["T"], "duracion_h": tm["duracion_h"],
                          "posicion_pico": tm["posicion"], "condicion": cond, "CN": r["CN"], "S_mm": r["S_mm"],
                          "Ia_mm": r["Ia_mm"], "P_total_mm": r["P_total_mm"], "Pe_total_mm": r["Pe_total_mm"],
                          "Pe_sobre_P": r["Pe_sobre_P"], "Tp_h": r["Tp_h"], "Tb_h": r["Tb_h"], "Qp_m3s": r["Qp_m3s"],
                          "t_pico_h": r["t_pico_h"], "volumen_Q_m3": r["volumen_Q_m3"], "volumen_Pe_m3": r["volumen_Pe_m3"],
                          "razon_volumen": r["razon_volumen"]})
            pd.DataFrame({"t_h": r["t_h"], "Q_m3s": r["caudal_m3s"]}).to_csv(
                res / f"hidrograma_{tm['id']}_{cond}.csv", index=False, float_format="%.5f")
        figura(resultados, f"{cfg['nombre']}: tormenta {tm['id']} (T = {tm['T']} años, {tm['duracion_h']} h, "
                           f"pico al {int(100 * tm['posicion'])} %, Δt = {cfg['dt_min']} min)", fig / f"tormenta_{tm['id']}.png")
    tabla = pd.DataFrame(filas)
    tabla.to_csv(res / "tormentas_scs.csv", index=False, float_format="%.5g")
    sens = []
    tm = cfg["tormentas"][0]
    bloques = bloques_alternos(idf, tm["T"], tm["duracion_h"], dt_h, tm["posicion"])
    for tc in cfg.get("tc_alternativos_min", []):
        r = tormenta(bloques, cfg["CN_II"], cfg["area_km2"], tp_horas(cfg, dt_h, tc), dt_h, todo["lambda_Ia"])
        sens.append({"tormenta": tm["id"], "tc_min": tc, "Tp_h": r["Tp_h"], "Qp_m3s": r["Qp_m3s"], "t_pico_h": r["t_pico_h"]})
    pd.DataFrame(sens).to_csv(res / "sensibilidad_Qp_tc.csv", index=False, float_format="%.4f")
    escribir_procedencia(res, hip, [], args.prueba, {"configuracion": todo["usar"], "Tp_h": Tp})
    print(tabla[["tormenta", "condicion", "CN", "Ia_mm", "P_total_mm", "Pe_total_mm", "Pe_sobre_P", "Qp_m3s",
                 "t_pico_h", "razon_volumen"]].round(3).to_string(index=False))
    print(pd.DataFrame(sens).round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
