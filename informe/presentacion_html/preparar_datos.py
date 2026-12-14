"""Datos de la presentación interactiva (informe/presentacion_html/datos.json).

Lee solo resultados ya calculados y las soluciones V1 calibradas; vuelve a simular M1, M2, M4a y M4b
con el mismo simulador de la calibración para tener las series diarias de caudal. No calibra nada.
Uso: python informe/presentacion_html/preparar_datos.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "codigo"))
sys.path.insert(0, str(RAIZ / "codigo" / "experimentos"))
from comun import cargar_solucion, observado  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from simular import simulador_para  # noqa: E402

RES = RAIZ / "resultados"
SALIDA = Path(__file__).resolve().parent / "datos.json"


def r(x, d=2):
    return [None if (v is None or not np.isfinite(v)) else round(float(v), d) for v in x]


def limpio(o):
    """Cambia NaN e infinitos por None, en cualquier nivel."""
    if isinstance(o, dict):
        return {k: limpio(v) for k, v in o.items()}
    if isinstance(o, list):
        return [limpio(v) for v in o]
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def main() -> int:
    F = leer_forzamientos()
    _, m, _, _, _, q_obs = observado(False, F)
    fechas = pd.DatetimeIndex(F.fechas)
    desde = fechas >= "1981-04-01"
    hasta = fechas < "2020-04-01"
    sel = desde & hasta
    d = {"inicio": str(fechas[sel][0].date()), "n": int(sel.sum())}
    q = np.asarray(q_obs, float)
    d["obs"] = r(q[sel])
    d["P"] = r(np.asarray(F.P)[sel], 1)
    for mod in ("M1", "M2", "M4a", "M4b"):
        sol = cargar_solucion(f"V1_{mod}")
        df = simulador_para(mod, F)(sol["parametros"])
        d[mod] = r(df["q"].to_numpy()[sel])
    # Estados de M2 (series del análisis profundo)
    s = pd.read_csv(RES / "analisis_profundo" / "series_M2.csv.gz", parse_dates=["fecha"]).set_index("fecha")
    s = s.loc[str(fechas[sel][0].date()):str(fechas[sel][-1].date())]
    assert len(s) == d["n"], (len(s), d["n"])
    d["M2_estados"] = {k: r(s[k].to_numpy(), 1) for k in ("SWE", "SM", "U", "L", "SWE_U5")}
    d["M2_flujos"] = {k: r(s[k].to_numpy(), 2) for k in ("fusion", "E", "q_r", "q_b")}
    d["M2_FC"] = round(float(s["FC"].iloc[0]), 1)
    # Tablas
    mc = pd.read_csv(RES / "calibracion" / "metricas_calibraciones.csv")
    d["metricas"] = mc[["id", "modelo", "experimento", "criterio", "semilla", "periodo", "NSE", "KGE", "PBIAS", "NSElog"]].round(3).to_dict("records")
    d["sensibilidad"] = pd.read_csv(RES / "sensibilidad" / "sensibilidad.csv").round(4).to_dict("records")
    d["ciclo_M2_sens"] = pd.read_csv(RES / "sensibilidad" / "ciclo_mensual_q_M2.csv").round(3).to_dict("list")
    d["humedad_antecedente"] = pd.read_csv(RES / "sensibilidad" / "humedad_antecedente.csv").round(2).to_dict("records")
    d["firmas"] = pd.read_csv(RES / "tabla_final" / "firmas_V1.csv").round(3).to_dict("records")
    d["tormentas"] = pd.read_csv(RES / "tormentas_scs" / "tormentas_scs.csv").round(3).to_dict("records")
    hid = {}
    for f in sorted((RES / "tormentas_scs").glob("hidrograma_*.csv")):
        h = pd.read_csv(f)
        hid[f.stem.replace("hidrograma_", "")] = {"t": r(h["t_h"], 3), "Q": r(h["Q_m3s"], 2)}
    d["hidrogramas_scs"] = hid
    d["nash"] = pd.read_csv(RES / "nash" / "comparacion_con_sin_nash.csv").round(4).to_dict("records")
    d["aporte_M4b"] = pd.read_csv(RES / "comparaciones" / "aporte_unidades_M4b.csv").round(4).to_dict("records")
    d["parametrizaciones"] = pd.read_csv(RES / "actividades_suelos" / "parametrizaciones_resumen.csv").rename(columns={"Unnamed: 0": "caso"}).round(3).to_dict("records")
    d["aceptables_delta"] = pd.read_csv(RES / "equifinalidad" / "aceptables_segun_delta.csv").round(5).to_dict("records")
    d["balance_anual"] = pd.read_csv(RES / "balance_largo_plazo" / "balance_anual.csv")[["anio_hidrologico", "P_mm", "q_anual_mm", "fraccion_q_valida", "bloque", "clase"]].round(3).to_dict("records")
    d["et_largo_plazo"] = pd.read_csv(RES / "tabla_final" / "et_largo_plazo.csv").round(1).to_dict("records")
    SALIDA.write_text(json.dumps(limpio(d), ensure_ascii=False, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(f"{SALIDA.relative_to(RAIZ)}: {SALIDA.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
