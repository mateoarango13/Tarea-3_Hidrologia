"""Diagnóstico: equivalente en agua de la nieve (SWE) simulado frente al SWE de CAMELS-CL.

No es un experimento nuevo de §3B.2. Solo compara estados ya simulados (las series que guarda
analisis_profundo.py con la solución V1 de M2 y de M4b) con una estimación independiente: el SWE
de CAMELS-CL (reanálisis de Cortés), que cubre del 1-abr-1984 al 31-mar-2015. Sirve para la
discusión de §6.0: distinguir lo simulado de la evidencia observacional.

Qué calcula, por modelo
  - Correlación diaria entre el SWE de cuenca simulado y el de CAMELS-CL.
  - Máximo y mínimo de cada año hidrológico (abril–marzo), simulado y de CAMELS-CL. El mínimo
    simulado mayor que cero indica nieve que pasa de un año al siguiente.
  - SWE de la unidad U5 (> 4000 m) al 31 de marzo de cada año y su máximo.
  - Cambio del SWE de cuenca en el bloque B (31-mar-2000 → 31-mar-2020), en lámina sobre la cuenca.

Requiere haber corrido antes: python codigo/experimentos/analisis_profundo.py --modelo M2 M4b
Uso: python codigo/experimentos/nieve_vs_camels.py
Salidas: resultados/nieve/swe_vs_camels_anual.csv y resultados/nieve/swe_vs_camels_resumen.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
SERIES = RAIZ / "resultados" / "analisis_profundo"
CAMELS = RAIZ / "datos" / "insumos" / "camels_cl" / "swe_day.csv"
SALIDA = RAIZ / "resultados" / "nieve"
MODELOS = ("M2", "M4b")


def anio_hidrologico(fechas: pd.DatetimeIndex) -> np.ndarray:
    """Año hidrológico que empieza el 1 de abril (el mismo de protocolo.py)."""
    return np.where(fechas.month >= 4, fechas.year, fechas.year - 1)


def main() -> None:
    obs = pd.read_csv(CAMELS, parse_dates=["date"], index_col="date")["5710001"].rename("CAMELS")
    SALIDA.mkdir(parents=True, exist_ok=True)
    anual, resumen = [], []
    for m in MODELOS:
        ruta = SERIES / f"series_{m}.csv.gz"
        if not ruta.exists():
            raise SystemExit(f"Falta {ruta.relative_to(RAIZ)}: corra antes analisis_profundo.py --modelo {m}")
        s = pd.read_csv(ruta, parse_dates=[0], index_col=0)
        j = pd.concat([s["SWE"].rename("sim"), obs], axis=1).dropna()
        hy = anio_hidrologico(j.index)
        g = j.groupby(hy)
        u5 = s["SWE_U5"]
        fin_marzo = {int(a): u5.get(pd.Timestamp(f"{a + 1}-03-31"), np.nan) for a in g.groups}
        t = pd.DataFrame({"modelo": m, "anio_hidrologico": list(g.groups),
                          "SWE_max_sim_mm": g["sim"].max().to_numpy(), "SWE_max_CAMELS_mm": g["CAMELS"].max().to_numpy(),
                          "SWE_min_sim_mm": g["sim"].min().to_numpy(), "SWE_min_CAMELS_mm": g["CAMELS"].min().to_numpy(),
                          "SWE_U5_31mar_sim_mm": [fin_marzo[int(a)] for a in g.groups]})
        anual.append(t)
        ini, fin = pd.Timestamp("2000-03-31"), pd.Timestamp("2020-03-31")
        resumen.append({"modelo": m, "periodo_comun": f"{j.index.min().date()} a {j.index.max().date()}", "dias": len(j),
                        "r_diario": j["sim"].corr(j["CAMELS"]),
                        "mediana_max_anual_sim_mm": t["SWE_max_sim_mm"].median(),
                        "mediana_max_anual_CAMELS_mm": t["SWE_max_CAMELS_mm"].median(),
                        "mediana_min_anual_sim_mm": t["SWE_min_sim_mm"].median(),
                        "mediana_min_anual_CAMELS_mm": t["SWE_min_CAMELS_mm"].median(),
                        "SWE_U5_max_mm": u5.max(), "fecha_SWE_U5_max": u5.idxmax().date(),
                        "dSWE_cuenca_bloque_B_mm": s["SWE"].get(fin, np.nan) - s["SWE"].get(ini, np.nan)})
    pd.concat(anual, ignore_index=True).to_csv(SALIDA / "swe_vs_camels_anual.csv", index=False, float_format="%.1f")
    r = pd.DataFrame(resumen)
    r.to_csv(SALIDA / "swe_vs_camels_resumen.csv", index=False, float_format="%.3f")
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
