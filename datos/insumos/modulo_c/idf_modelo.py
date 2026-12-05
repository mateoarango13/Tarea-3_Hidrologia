"""Interfaz única de la curva IDF del punto 2 (versión final).

Los scripts de diseño (problemas A y B, bonos) obtienen intensidades SOLO a
través de este módulo. Lee los resultados de 07_idf.py; no ajusta nada al
importarse.

Modelo (variante A' de diseño): i(d, T) = a(T) / (d + θ)^η, con a(T) el cuantil
GEV-LMOM de la muestra conjunta normalizada (San Juan, GHCNh RQW00011641,
1967-2024, 56 años, máximos con corrección de Weiss). Forma subhoraria
calibrada con las razones regionales de NOAA Atlas 14 vol. 3. Ver 07_idf.py.

Unidades: duración en minutos, intensidad en mm/h, T en años.
Rango de validez: d de 10 a 1440 min (5-10 min por escalado de Atlas 14, con
advertencia), T de 2 a 100 años (hasta 200 con advertencia; N = 56).

Monte Carlo: la réplica j corresponde a la misma muestra bootstrap de años para
cualquier d y T. Sortee un índice j y úselo para todas las duraciones. No use
productos/punto2/incertidumbre/replicas_gev_lmom.csv.gz (independientes por
duración).
"""
from functools import lru_cache
from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats

PROVISIONAL = False
FUENTE = ("IDF propia San Juan (GHCNh RQW00011641, 1967-2024), Koutsoyiannis A', GEV-LMOM conjunta; "
          "ley subhoraria NOAA Atlas 14 vol. 3")

_RAIZ = Path(__file__).resolve().parents[2]
_IDF = _RAIZ / "productos" / "punto2" / "idf"
_ATLAS = _RAIZ / "datos" / "punto2" / "atlas14_ams_intensity_mm_h.csv"
_R_ATLAS = {5: 0.240, 10: 0.328}
_A14_COL = {5: "5min", 10: "10min", 15: "15min", 30: "30min", 60: "60min", 120: "2h", 180: "3h",
            360: "6h", 720: "12h", 1440: "24h"}


@lru_cache(maxsize=1)
def _parametros() -> dict:
    archivo = _IDF / "idf_parametros.json"
    if not archivo.exists():
        raise FileNotFoundError(f"No existe {archivo}: correr codigo/punto2/07_idf.py")
    return json.loads(archivo.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _replicas() -> pd.DataFrame:
    archivo = _IDF / "replicas_idf.csv.gz"
    if not archivo.exists():
        raise FileNotFoundError(f"No existe {archivo}: correr codigo/punto2/07_idf.py")
    return pd.read_csv(archivo).sort_values("replica").reset_index(drop=True)


def _g(d):
    """Factor de escalado de 10 min a d (5-10 min) con las razones de Atlas 14."""
    d = np.asarray(d, float)
    r = np.exp(np.interp(np.log(np.minimum(d, 10)), np.log([5, 10]), np.log([_R_ATLAS[5], _R_ATLAS[10]])))
    return np.where(d < 10, (r / _R_ATLAS[10]) * (10 / np.minimum(d, 10)), 1.0)


def _validar(d, T):
    d, T = np.asarray(d, float), np.asarray(T, float)
    if np.any(d < 5) or np.any(d > 1440):
        raise ValueError("d fuera de 5-1440 min (ver rango_validez())")
    if np.any(T < 1.01) or np.any(T > 1000):
        raise ValueError("T fuera de 1.01-1000 años")
    if np.any(d < 10):
        warnings.warn("d < 10 min: fuera del rango de la expresión analítica; escalado con razones de Atlas 14", stacklevel=3)
    if np.any(T < 2) or np.any(T > 100):
        warnings.warn("T fuera de 2-100 años: extrapolación (T > 2N = 112 depende de la forma de la cola)", stacklevel=3)
    return d, T


def _distribucion(p: dict, distribucion: str):
    if distribucion == "GEV":
        return stats.genextreme(-p["gev_xi"], loc=p["gev_loc"], scale=p["gev_escala"])
    if distribucion == "Gumbel":
        g = p["gumbel_conjunta"]
        return stats.gumbel_r(loc=g["loc"], scale=g["escala"])
    raise ValueError("distribucion debe ser 'GEV', 'Gumbel' o 'LP3'")


def _a(T, p: dict, distribucion: str = "GEV"):
    T = np.asarray(T, float)
    if distribucion == "LP3":
        q = p["lp3_conjunta"]
        return 10 ** stats.pearson3(q["asimetria_log"], loc=q["loc"], scale=q["escala"]).ppf(1 - 1 / T)
    return _distribucion(p, distribucion).ppf(1 - 1 / T)


def _i(d, T, p, distribucion="GEV"):
    return _a(T, p, distribucion) / (np.maximum(d, 10.0) + p["theta"]) ** p["eta"] * _g(d)


def _atlas14(d, T):
    t = pd.read_csv(_ATLAS)
    t = t[(t.estimado == "mediana") & t.duracion.isin(_A14_COL.values())]
    t.index = t.duracion.map({v: k for k, v in _A14_COL.items()})
    t = t.drop(columns=["duracion", "estimado"]).sort_index()
    Ts = np.array([int(c[1:]) for c in t.columns], float)
    y = lambda x: -np.log(-np.log(1 - 1 / np.asarray(x, float)))
    log_i = [np.interp(np.log(d), np.log(t.index.to_numpy(float)), np.log(t[c].to_numpy(float))) for c in t.columns]
    return float(np.exp(np.interp(y(T), y(Ts), log_i)))


@lru_cache(maxsize=1)
def _gev_por_duracion() -> pd.DataFrame:
    archivo = _RAIZ / "productos" / "punto2" / "ajustes" / "parametros.csv"
    if not archivo.exists():
        raise FileNotFoundError(f"No existe {archivo}: correr codigo/punto2/05_ajuste_distribuciones.py")
    p = pd.read_csv(archivo)
    p = p[(p.distribucion == "GEV") & (p.metodo == "LMOM")].copy()
    p["d_min"] = 60 * p.duracion_h
    return p.sort_values("d_min").set_index("d_min")


def _i_gev_por_duracion(d, T):
    """Cuantiles GEV-LMOM de cada duración (1-24 h), interpolados en log-log en d."""
    if np.any(np.asarray(d) < 60):
        raise ValueError("variante gev_por_duracion solo válida en 60-1440 min")
    p = _gev_por_duracion()
    q = stats.genextreme(-p.xi.to_numpy()[:, None], loc=p["loc"].to_numpy()[:, None],
                         scale=p.escala.to_numpy()[:, None]).ppf(1 - 1 / np.atleast_1d(np.asarray(T, float))[None, :])
    dd = p.index.to_numpy(float)
    out = np.array([np.exp(np.interp(np.log(x), np.log(dd), np.log(q[:, 0 if q.shape[1] == 1 else k])))
                    for k, x in enumerate(np.atleast_1d(np.asarray(d, float)))])
    return out if np.ndim(d) else float(out[0])


def intensidad(d_min, T, distribucion: str = "GEV", variante: str = "A_prima"):
    """Intensidad de diseño (mm/h) para la duración d_min (min) y el periodo de retorno T (años).

    variante: "A_prima" (diseño), "A" (θ libre, solo 1-24 h), "hibrida" (A' en
    60 min × razones de Atlas 14 para d < 60), "atlas14" (oficial) o
    "gev_por_duracion" (cuantiles GEV de cada duración interpolados; solo
    60-1440 min; sensibilidad del tanque, donde A' subestima ~12-16 % en 6-12 h).
    distribucion (solo A'): "GEV" (diseño), "Gumbel" o "LP3" (sensibilidad).
    """
    d, T = _validar(d_min, T)
    P = _parametros()
    if variante == "A_prima":
        v = _i(d, T, P["A_prima"], distribucion)
    elif variante == "A":
        v = _i(d, T, P["A"])
    elif variante == "hibrida":
        r = {int(k): x for k, x in P["razones_atlas14_profundidad"].items()}
        k = np.array(sorted(r)); rv = np.array([r[x] for x in k])
        razon = np.exp(np.interp(np.log(d), np.log(k), np.log(rv))) * 60 / d
        v = np.where(d < 60, _i(60.0, T, P["A_prima"]) * razon, _i(d, T, P["A_prima"]))
    elif variante == "atlas14":
        v = np.vectorize(_atlas14)(d, T)
    elif variante == "gev_por_duracion":
        v = np.vectorize(lambda x, t: _i_gev_por_duracion(float(x), float(t)))(d, T)
    else:
        raise ValueError("variante desconocida")
    return float(v) if np.ndim(v) == 0 else v


def intensidad_replicas(d_min, T) -> np.ndarray:
    """Réplicas bootstrap (B) de la intensidad A'-GEV; misma muestra de años para cualquier d y T."""
    d, T = _validar(d_min, T)
    r = _replicas()
    a = stats.genextreme(-r.gev_xi.to_numpy(), loc=r.gev_loc.to_numpy(), scale=r.gev_escala.to_numpy()).ppf(1 - 1 / T)
    return a / (max(float(d), 10.0) + r.theta.to_numpy()) ** r.eta.to_numpy() * float(_g(d))


def intensidad_ic(d_min, T, nivel: float = 0.95) -> tuple:
    """Intervalo de confianza bootstrap de la intensidad (por defecto 95 %)."""
    q = intensidad_replicas(d_min, T)
    return float(np.percentile(q, 50 * (1 - nivel))), float(np.percentile(q, 50 * (1 + nivel)))


def prob_excedencia(i_mm_h, d_min, replica=None, distribucion: str = "GEV"):
    """Probabilidad anual de que la intensidad de duración d_min supere i_mm_h.

    replica=None: modelo puntual. replica=j: parámetros de la réplica j (para el
    Monte Carlo). replica="todas": vector con las B réplicas.
    Analítica y sin saturación: 0 por encima del límite superior de la GEV (si
    ξ < 0) y 1 por debajo del soporte.
    """
    d = float(d_min)
    if d < 5 or d > 1440:
        raise ValueError("d fuera de 5-1440 min")
    i10 = np.asarray(i_mm_h, float) / float(_g(d))  # equivalente a 10 min si d < 10
    dd = max(d, 10.0)
    if replica is None:
        p = _parametros()["A_prima"]
        y = i10 * (dd + p["theta"]) ** p["eta"]
        if distribucion == "LP3":
            q = p["lp3_conjunta"]
            F = stats.pearson3(q["asimetria_log"], loc=q["loc"], scale=q["escala"]).cdf(np.log10(y))
        else:
            F = _distribucion(p, distribucion).cdf(y)
    else:
        if distribucion != "GEV":
            raise ValueError("las réplicas solo existen para la GEV")
        r = _replicas() if replica == "todas" else _replicas().iloc[[int(replica)]]
        y = i10 * (dd + r.theta.to_numpy()) ** r.eta.to_numpy()
        F = stats.genextreme(-r.gev_xi.to_numpy(), loc=r.gev_loc.to_numpy(), scale=r.gev_escala.to_numpy()).cdf(y)
        F = F if replica == "todas" else F[0]
    p_exc = 1.0 - np.asarray(F, float)
    return float(p_exc) if np.ndim(p_exc) == 0 else p_exc


def n_replicas() -> int:
    return len(_replicas())


def rango_validez() -> dict:
    P = _parametros()
    return {"d_min": (10, 1440), "d_min_extendido": (5, 10), "T_anios": (2, 100), "T_extrapolado_hasta": 200,
            "N_anios": P["rango_validez"]["N_anios"], "nivel_ic": 0.95, "B": n_replicas(), "variante": "A_prima",
            "fuente": FUENTE,
            "nota": "5-10 min por escalado Atlas 14; en 6-12 h y T = 100 subestima ~12-16 % la GEV por duración"}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    warnings.simplefilter("ignore")
    i = intensidad(15, 25)
    print(f"i(15 min, T=25) = {i:.2f} mm/h (referencia 127.8)")
    assert abs(i - 127.8) < 0.1
    p = prob_excedencia(i, 15)
    print(f"prob_excedencia(i(15,25), 15) = {p:.6f} (esperado 0.04)")
    assert abs(p - 0.04) / 0.04 < 1e-6
    D = np.geomspace(5, 1440, 60); Ts = [2, 5, 10, 25, 50, 100, 200]
    M = np.array([[intensidad(d, T) for d in D] for T in Ts])
    assert np.all(np.diff(M, axis=0) > 0), "curvas cruzadas"
    assert np.all(np.diff(M * D, axis=1) > 0), "i·d no crece con d"
    print("Curvas sin cruces e i·d creciente en 5-1440 min, T = 2-200: OK")
    lo, hi = intensidad_ic(60, 100)
    print(f"IC 95 % i(60, 100) = [{lo:.1f}, {hi:.1f}] contiene {intensidad(60, 100):.1f}")
    assert lo < intensidad(60, 100) < hi
    pr = prob_excedencia(intensidad(30, 50), 30, replica="todas")
    print(f"Réplicas: {n_replicas()}; p de i(30,50) por réplica: mediana {np.median(pr):.4f}")
    for v in ["A", "hibrida", "atlas14"]:
        print(f"  variante {v}: i(15, 25) = {intensidad(15, 25, variante=v):.1f}")
    g360 = intensidad(360, 100, variante="gev_por_duracion")
    print(f"  variante gev_por_duracion: i(360, 100) = {g360:.1f} (GEV 6 h: 34.9) vs A' {intensidad(360, 100):.1f}")
    assert abs(g360 - 34.9) < 0.1
    for dist in ["Gumbel", "LP3"]:
        print(f"  distribución {dist}: i(60, 100) = {intensidad(60, 100, distribucion=dist):.1f}")
    print(rango_validez())
