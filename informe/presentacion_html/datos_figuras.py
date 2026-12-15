"""Agrega a datos.json los datos de las gráficas que en la versión compacta reemplazan figuras PNG.

Solo lee resultados ya calculados (no simula ni calibra):
- M4b por unidad (bloque B): SWE y SM/FC de cada unidad, promedios de 5 días (series_M4b.csv.gz).
- Curvas de van Genuchten–Mualem: parámetros de cada perfil (perfiles_van_genuchten.csv).
- Equifinalidad: submuestra fija de la LHS (todos los conjuntos con NSE_A ≥ 0.519 y 4000 al azar del resto),
  más el óptimo V1 de M2 (parametros/soluciones/V1_M2_s2026.json).
Uso: python informe/presentacion_html/datos_figuras.py   (después de preparar_datos.py)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
RES = RAIZ / "resultados"
PARAM = ["FC", "beta", "LP", "PERC", "k1", "k2", "TT", "CFMAX"]


def lista(x, d):
    return [None if not np.isfinite(v) else round(float(v), d) for v in x]


def main() -> int:
    ruta = AQUI / "datos.json"
    D = json.loads(ruta.read_text(encoding="utf-8"))

    s = pd.read_csv(RES / "analisis_profundo" / "series_M4b.csv.gz", parse_dates=["fecha"]).set_index("fecha")
    s = s.loc["2000-04-01":"2020-03-31"]
    g = s.resample("5D")
    m = g.mean()
    D["M4b_unidades"] = {
        "inicio": str(m.index[0].date()), "paso_d": 5,
        "SWE": [lista(m[f"SWE_U{i}"], 0) for i in range(1, 6)],
        "SMrel": [lista(m[f"SM_U{i}"] / m[f"FC_U{i}"], 3) for i in range(1, 6)],
    }

    vg = pd.read_csv(RES / "suelos" / "perfiles_van_genuchten.csv")
    D["van_genuchten"] = vg.round(4).to_dict("records")

    lhs = pd.read_csv(RES / "equifinalidad" / "muestra_lhs_metricas.csv")
    altos = lhs[lhs["NSE_A"] >= 0.519]
    resto = lhs[lhs["NSE_A"] < 0.519].sample(4000, random_state=2026)
    sub = pd.concat([resto, altos])
    D["lhs"] = {
        "n_validos": int(len(lhs)), "n_mostrados": int(len(sub)),
        "param": PARAM,
        "X": [lista(sub[p], 4) for p in PARAM],
        "NSE_A": lista(sub["NSE_A"], 4),
    }
    sol = json.loads((RAIZ / "parametros" / "soluciones" / "V1_M2_s2026.json").read_text(encoding="utf-8"))
    D["optimo_M2"] = {p: round(float(sol["parametros"][p]), 4) for p in PARAM}
    D["optimo_M2"]["NSE_A"] = 0.8192

    ruta.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(f"{ruta.relative_to(RAIZ)}: {ruta.stat().st_size / 1e6:.2f} MB · LHS mostrados {len(sub)} (altos {len(altos)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
