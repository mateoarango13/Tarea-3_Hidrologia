"""Paso diario de los modelos: M1 (§3.1), nieve grado-día (decisión D2) y HBV (§3.2).

Qué hace
  Cada función avanza UN día. Recibe los estados al final del día anterior, los forzamientos del
  día y los parámetros. Devuelve los estados nuevos y un diccionario con TODOS los flujos
  internos del día. Ninguna recibe caudal observado (§3A.1).
  Ninguna calcula el residual de masa: con las mismas variables que definen el estado sería cero
  por construcción. El balance se verifica aparte, con las series guardadas (codigo/balance.py).

Convenciones
  - Láminas en mm y flujos en mm/d (paso Δt = 1 día). T en °C.
  - Las funciones aceptan números o arreglos de numpy del mismo tamaño (o que se puedan
    combinar). Así el mismo código corre un conjunto de parámetros o una población entera de la
    evolución diferencial: no hay un simulador para calibrar y otro para validar (§3B.3).
    Por eso se usa np.minimum donde el enunciado escribe min: es la misma operación, elemento a
    elemento.
  - Supuestos del enunciado (§3A.2): entradas no negativas, Sc > 0, FC > 0, LP > 0 y
    0 ≤ k, k1, k2 ≤ 1. Con ellos, cada flujo es no negativo SIN recortes adicionales.

Inventario de operaciones max/min (auditoría §3B.3, «recortes silenciosos»)
  Todas son parte de las ecuaciones del enunciado o de la rutina grado-día; ninguna tapa un
  error de masa (el balance independiente de codigo/balance.py lo comprueba):
  - paso_m1: min(W, …) y min(1, W/Sc): ecuaciones de §3.1.
  - paso_nieve: max(T − TT, 0) es la fusión potencial (no hay fusión bajo el umbral);
    min(fusión potencial, SWE*) impide fundir nieve que no existe.
  - paso_hbv: max(0, W − FC) y min(W, FC) definen el excedente por saturación;
    min(W, ETp·min(1, W/(LP·FC))) y min(PERC, U*) son ecuaciones de §3.2.
"""
from __future__ import annotations

from typing import Mapping

import numpy as np


def paso_m1(S, P, ETp, par: Mapping):
    """M1, reservorio lineal (§3.1), en el orden exacto del enunciado (§3A.2).

    W = S(t−1) + P(t)
    E = min[W, ETp·min(1, W/Sc)]
    q = k(W − E)
    S(t) = W − E − q
    """
    k, Sc = par["k"], par["Sc"]
    W = S + P                                          # agua disponible
    E = np.minimum(W, ETp * np.minimum(1.0, W / Sc))   # extracción atmosférica
    q = k * (W - E)                                    # descarga diaria
    S_nuevo = W - E - q                                # estado al final del día
    return S_nuevo, {"W": W, "E": E, "q": q}


def paso_nieve(SWE, P, T, par: Mapping):
    """Rutina de nieve grado-día (decisión D2), aplicada ANTES del suelo.

    Fase: si T < TT, toda la P del día es nieve; si no, es lluvia (umbral único).
    SWE* = SWE(t−1) + nevada
    fusión = min[CFMAX·max(T − TT, 0), SWE*]
    SWE(t) = SWE* − fusión
    entrada líquida al suelo = lluvia + fusión

    Simplificaciones declaradas: sin retención de agua líquida ni recongelamiento en el manto,
    sin corrección de nevadas (SFCF) y sin glaciares (el hielo no está representado).
    """
    TT, CFMAX = par["TT"], par["CFMAX"]
    nevada = np.where(T < TT, P, 0.0)
    lluvia = P - nevada
    SWE_star = SWE + nevada
    fusion = np.minimum(CFMAX * np.maximum(T - TT, 0.0), SWE_star)
    SWE_nuevo = SWE_star - fusion
    return SWE_nuevo, {"nevada": nevada, "lluvia": lluvia, "fusion": fusion,
                       "entrada_liquida": lluvia + fusion}


def paso_hbv(SM, U, L, P, ETp, par: Mapping):
    """HBV simplificado (§3.2), en el orden exacto del enunciado.

    P es el agua líquida que llega al suelo (lluvia + fusión, si hay rutina de nieve).
    Estados sin prima: final del día anterior.

    R = P(SM/FC)^β
    W = SM + P − R
    X = max(0, W − FC),   W = min(W, FC)
    E = min[W, ETp·min(1, W/(LP·FC))]
    SM′ = W − E
    U* = U + R + X
    D = min(PERC, U*)
    q_r = k1(U* − D),   U′ = U* − D − q_r
    L* = L + D,   q_b = k2·L*
    L′ = L* − q_b,   q = q_r + q_b
    """
    FC, beta, LP = par["FC"], par["beta"], par["LP"]
    PERC, k1, k2 = par["PERC"], par["k1"], par["k2"]
    R = P * (SM / FC) ** beta                          # recarga hacia la respuesta
    W = SM + P - R                                     # agua en el suelo antes de la ET
    X = np.maximum(0.0, W - FC)                        # excedente por saturación
    W = np.minimum(W, FC)
    E = np.minimum(W, ETp * np.minimum(1.0, W / (LP * FC)))   # ET real del suelo
    SM_nuevo = W - E
    U_star = U + R + X                                 # reservorio superior antes de descargar
    D = np.minimum(PERC, U_star)                       # percolación al reservorio inferior
    q_r = k1 * (U_star - D)                            # descarga rápida
    U_nuevo = U_star - D - q_r
    L_star = L + D
    q_b = k2 * L_star                                  # descarga lenta (flujo base)
    L_nuevo = L_star - q_b
    q = q_r + q_b
    return SM_nuevo, U_nuevo, L_nuevo, {"R": R, "X": X, "E": E, "D": D, "q_r": q_r, "q_b": q_b, "q": q}
