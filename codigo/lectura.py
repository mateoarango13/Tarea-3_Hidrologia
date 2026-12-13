"""Lectura de la base de datos para los modelos (§2 y §3A.1).

Qué hace
  - leer_forzamientos(): P, T media y ETo diarias de la cuenca y de las 5 unidades de elevación
    (datos/base/), con los pesos de área A_i/A y la AWC de cada unidad.
    NO lee el caudal: los modelos no pueden verlo (§3A.1; auditoría §3B.3).
  - leer_caudal(): q observado (mm/d), con NaN donde q_valido = 0. Nunca se rellena.

Entradas
  datos/base/cuenca_diario.csv, unidades_diario.csv, suelos_unidades.csv y
  datos/unidades/unidades_areas.csv (ver datos/METADATOS.md).

Decisiones
  - P oficial: CR2MET v2.5 (columna P_mm). T: media diaria (Tmax + Tmin)/2 de CR2MET v2.5.
    ETp: ETo FAO-56 de la Tarea 2 (decisión D5).
  - Pesos A_i/A: áreas de las unidades normalizadas para que sumen 1. Las áreas suman
    4843.4 km² frente a 4839.0 km² de CAMELS-CL; la diferencia (0.09 %) viene del polígono.
  - AWC de cada unidad: 0–1 m de HiHydroSoil (profundidad radicular de referencia 1 m; ver
    codigo/suelos.py). M4b la usa en FC_i = λ·AWC_i.
  - Si falta un dato de forzamiento, el script se detiene con error: no se inventan datos.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "datos" / "base"
ARCH_CUENCA = BASE / "cuenca_diario.csv"
ARCH_UNIDADES = BASE / "unidades_diario.csv"
ARCH_SUELOS = BASE / "suelos_unidades.csv"
ARCH_AREAS = RAIZ / "datos" / "unidades" / "unidades_areas.csv"
AREA_CUENCA_KM2 = 4839.047          # CAMELS-CL; q = 86.4·Q/A


@dataclass(frozen=True)
class Forzamientos:
    """Forzamientos diarios. Arreglos de numpy de solo lectura; T = número de días."""
    fechas: pd.DatetimeIndex
    P: np.ndarray          # (T,) mm/d, cuenca
    T: np.ndarray          # (T,) °C, cuenca
    ETp: np.ndarray        # (T,) mm/d, cuenca
    P_u: np.ndarray        # (T, U) mm/d, por unidad
    T_u: np.ndarray        # (T, U) °C
    ETp_u: np.ndarray      # (T, U) mm/d
    w_u: np.ndarray        # (U,) A_i/A, suma 1
    AWC_u: np.ndarray      # (U,) mm, 0–1 m
    nombres_u: tuple

    @property
    def n_dias(self) -> int:
        return len(self.fechas)

    @property
    def n_unidades(self) -> int:
        return len(self.w_u)


def _solo_lectura(x: np.ndarray) -> np.ndarray:
    x = np.ascontiguousarray(x, dtype=float)
    x.setflags(write=False)
    return x


def leer_forzamientos(cuenca: pd.DataFrame | None = None, unidades: pd.DataFrame | None = None) -> Forzamientos:
    """Arma los forzamientos. Acepta tablas ya leídas (las pruebas de auditoría las alteran)."""
    if cuenca is None:
        cuenca = pd.read_csv(ARCH_CUENCA, parse_dates=["fecha"])
    if unidades is None:
        unidades = pd.read_csv(ARCH_UNIDADES, parse_dates=["fecha"])
    cuenca = cuenca.sort_values("fecha").reset_index(drop=True)
    fechas = pd.DatetimeIndex(cuenca["fecha"])
    if not (fechas.to_series().diff().dropna() == pd.Timedelta("1D")).all():
        raise ValueError("las fechas de cuenca_diario.csv no son continuas")

    areas = pd.read_csv(ARCH_AREAS).sort_values("unidad")
    suelos = pd.read_csv(ARCH_SUELOS).sort_values("unidad")
    ids = areas["unidad"].to_list()
    if suelos["unidad"].to_list() != ids:
        raise ValueError("las unidades de suelos y de áreas no coinciden")
    w = areas["area_km2"].to_numpy(float)
    w = w / w.sum()

    ancho = {}
    for var in ("P_mm", "Tmed_C", "ETo_mm"):
        tabla = unidades.pivot(index="fecha", columns="unidad", values=var).reindex(fechas)
        if list(tabla.columns) != ids:
            raise ValueError(f"unidades_diario.csv: columnas de unidad inesperadas en {var}")
        ancho[var] = tabla.to_numpy(float)

    serie = {"P": cuenca["P_mm"].to_numpy(float), "T": cuenca["Tmed_C"].to_numpy(float),
             "ETp": cuenca["ETp_mm"].to_numpy(float)}
    for nombre, x in [*serie.items(), *ancho.items()]:
        if not np.isfinite(x).all():
            raise ValueError(f"faltan datos de forzamiento en {nombre}: no se rellenan")
    if (serie["P"] < 0).any() or (serie["ETp"] < 0).any() or (ancho["P_mm"] < 0).any() or (ancho["ETo_mm"] < 0).any():
        raise ValueError("hay P o ETp negativas en los forzamientos")

    return Forzamientos(
        fechas=fechas, P=_solo_lectura(serie["P"]), T=_solo_lectura(serie["T"]), ETp=_solo_lectura(serie["ETp"]),
        P_u=_solo_lectura(ancho["P_mm"]), T_u=_solo_lectura(ancho["Tmed_C"]), ETp_u=_solo_lectura(ancho["ETo_mm"]),
        w_u=_solo_lectura(w), AWC_u=_solo_lectura(suelos["AWC_0_1m_mm"].to_numpy(float)),
        nombres_u=tuple(areas["nombre"].astype(str)))


def leer_caudal(cuenca: pd.DataFrame | None = None) -> pd.Series:
    """q observado en mm/d con NaN donde no hay dato (q_valido = 0). No se rellena."""
    if cuenca is None:
        cuenca = pd.read_csv(ARCH_CUENCA, parse_dates=["fecha"])
    cuenca = cuenca.sort_values("fecha")
    q = cuenca["q_mm"].where(cuenca["q_valido"] == 1)
    return pd.Series(q.to_numpy(float), index=pd.DatetimeIndex(cuenca["fecha"]), name="q_obs_mm")


def forzamientos_sinteticos(P, ETp, T=None, n_unidades: int = 5, AWC=None) -> Forzamientos:
    """Forzamientos con unidades idénticas (pruebas de §3A.4). T alta = sin nieve."""
    P = np.asarray(P, float)
    ETp = np.asarray(ETp, float)
    T = np.full_like(P, 20.0) if T is None else np.asarray(T, float)
    rep = lambda x: np.repeat(x[:, None], n_unidades, axis=1)  # noqa: E731
    AWC = np.full(n_unidades, 250.0) if AWC is None else np.asarray(AWC, float)
    return Forzamientos(
        fechas=pd.date_range("2000-01-01", periods=len(P), freq="D"), P=P, T=T, ETp=ETp,
        P_u=rep(P), T_u=rep(T), ETp_u=rep(ETp), w_u=np.full(n_unidades, 1.0 / n_unidades),
        AWC_u=AWC, nombres_u=tuple(f"U{i + 1}" for i in range(n_unidades)))
