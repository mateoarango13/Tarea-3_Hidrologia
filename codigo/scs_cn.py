"""SCS-CN, tormenta de diseño por bloques alternos e hidrograma unitario triangular (§4.2, módulo C).

Ecuaciones (unidades: P y Pe en mm, A en km², Tp y Tb en horas, Q en m³/s)
  S = 25400/CN − 254;  Ia = 0.2·S
  Pe = 0 si P ≤ Ia;  Pe = (P − Ia)² / (P − Ia + S) si P > Ia   (sobre la lluvia ACUMULADA)
  CN(I) = 4.2·CN/(10 − 0.058·CN);  CN(III) = 23·CN/(10 + 0.13·CN)   (Chow et al., 1988)
  Hidrograma triangular: Tb = 2.67·Tp;  Qp = 2·A·Pe/(3.6·Tb)
  IDF del laboratorio 8: i = K·T^m/(d + θ)^η   (d en min, i en mm/h)
  IDF de la Tarea 2 (variante A′, San Juan): i = a(T)/(d + θ)^η, a(T) = cuantil GEV-LMOM

Convenciones (reproducen el laboratorio 8: P 120.9 mm, Pe 57.3 mm, Ia 16.9 mm, Qp 341.1 m³/s,
pico a las 6.5 h, volumen Q/(Pe·A) = 1.000)
  - Bloques alternos: profundidades acumuladas P(d_j) = i(d_j)·d_j con d_j = j·Δt; incrementos
    ordenados de mayor a menor; el mayor va en el bloque floor(p·n) (p = posición relativa del
    pico) y los siguientes alternan a la derecha y a la izquierda; si un lado se acaba, se llena el otro.
  - Pe por bloque = incremento de la Pe acumulada (una tormenta con varios pulsos no se trata
    como pulsos independientes: la abstracción inicial se satisface una sola vez).
  - El hidrograma unitario de duración Δt responde desde el INICIO de cada bloque; sus ordenadas
    son las del triángulo en t = k·Δt. Q(t) = Σ_j Pe_j·u(t − t_j).
  - Las ordenadas del triángulo muestreado se reescalan para que el HU encierre exactamente 1 mm
    sobre la cuenca (factor_volumen_HU, reportado; 0.9999 en el laboratorio 8, ≈ 1.01 si Tp no
    cae en la malla de Δt). Verificación: Σ Q·Δt·3600 / (Pe_total·A·10³) = 1.
"""
from __future__ import annotations

import numpy as np
from scipy import stats


def retencion_S(CN: float) -> float:
    return 25400.0 / CN - 254.0


def cn_condicion(CN: float, condicion: str = "II") -> float:
    """CN para condición antecedente seca (I), normal (II) o húmeda (III)."""
    if condicion == "I":
        return 4.2 * CN / (10.0 - 0.058 * CN)
    if condicion == "II":
        return float(CN)
    if condicion == "III":
        return 23.0 * CN / (10.0 + 0.13 * CN)
    raise ValueError("condición antecedente: 'I', 'II' o 'III'")


def pe_acumulada(P_acum, CN: float, lam: float = 0.2):
    """Precipitación efectiva acumulada (mm) para la lluvia acumulada P_acum (mm)."""
    S = retencion_S(CN)
    Ia = lam * S
    P = np.asarray(P_acum, float)
    exceso = np.maximum(P - Ia, 0.0)                   # Pe = 0 si P ≤ Ia (ecuación SCS-CN)
    return exceso ** 2 / (exceso + S)


def idf_laboratorio(d_min, T, K=1200.0, m=0.2, theta=10.0, eta=0.8):
    """Intensidad (mm/h) de la IDF ilustrativa del laboratorio 8."""
    return K * T ** m / (np.asarray(d_min, float) + theta) ** eta


def idf_tarea2(d_min, T, theta=28.903399856456268, eta=0.7629810503411671, loc=1072.3916642960896,
               escala=398.4409287085668, xi=-0.02908705809830173):
    """IDF A′ de la Tarea 2 (San Juan, GHCNh RQW00011641, 1967–2024). Válida para d 10–1440 min y T 2–100 años.

    a(T) es el cuantil GEV-LMOM con la convención ξ > 0 = cola pesada, por eso scipy usa c = −ξ.
    """
    d = np.asarray(d_min, float)
    if np.any(d < 10) or np.any(d > 1440) or not (2 <= T <= 100):
        raise ValueError("IDF de la Tarea 2 fuera de su rango de validez (d 10–1440 min, T 2–100 años)")
    a = stats.genextreme(c=-xi, loc=loc, scale=escala).ppf(1.0 - 1.0 / T)
    return a / (d + theta) ** eta


def bloques_alternos(idf, T: float, duracion_h: float, dt_h: float, posicion: float = 0.5) -> np.ndarray:
    """Lámina de cada bloque (mm) de una tormenta de duración `duracion_h` y paso `dt_h`."""
    n = int(round(duracion_h / dt_h))
    if n < 1 or abs(n * dt_h - duracion_h) > 1e-9:
        raise ValueError("la duración debe ser múltiplo de Δt")
    d_min = np.arange(1, n + 1) * dt_h * 60.0
    P_acum = idf(d_min, T) * d_min / 60.0
    incrementos = np.diff(np.concatenate([[0.0], P_acum]))
    orden = np.sort(incrementos)[::-1]
    i0 = min(int(np.floor(posicion * n)), n - 1)
    indices = [i0]
    k = 1
    while len(indices) < n:
        for j in (i0 + k, i0 - k):                     # primero a la derecha, luego a la izquierda
            if 0 <= j < n and len(indices) < n:
                indices.append(j)
        k += 1
    bloques = np.zeros(n)
    bloques[indices] = orden
    return bloques


def hu_triangular(A_km2: float, Tp_h: float, dt_h: float) -> tuple[np.ndarray, dict]:
    """Ordenadas (m³/s por mm de Pe) del hidrograma unitario triangular en t = k·Δt."""
    Tb = 2.67 * Tp_h
    Qp = 2.0 * A_km2 / (3.6 * Tb)
    t = np.arange(0.0, Tb + dt_h, dt_h)
    subida = Qp * t / Tp_h
    bajada = Qp * (Tb - t) / (Tb - Tp_h)
    u = np.where(t <= Tp_h, subida, np.clip(bajada, 0.0, None))     # 0 fuera de la base del triángulo
    # Si Tp o Tb no caen en la malla de Δt, el triángulo muestreado no encierra exactamente 1 mm.
    # Se reescalan las ordenadas para conservar el volumen (como la normalización de los pesos de
    # Nash) y el factor queda reportado; en el laboratorio 8 vale 0.9999.
    factor = (A_km2 * 1e3) / (u.sum() * dt_h * 3600.0)
    return u * factor, {"Tp_h": Tp_h, "Tb_h": Tb, "Qp_por_mm": Qp, "factor_volumen_HU": float(factor)}


def tormenta(bloques_mm: np.ndarray, CN: float, A_km2: float, Tp_h: float, dt_h: float, lam: float = 0.2) -> dict:
    """Pe por bloque, hidrograma por convolución y verificación de volumen."""
    P_acum = np.cumsum(bloques_mm)
    Pe_acum = pe_acumulada(P_acum, CN, lam)
    Pe = np.diff(np.concatenate([[0.0], Pe_acum]))
    u, info = hu_triangular(A_km2, Tp_h, dt_h)
    Q = np.convolve(Pe, u)                             # Q(t_k) = Σ_j Pe_j·u_{k−j}
    t = np.arange(len(Q)) * dt_h
    volumen_Q = float(Q.sum() * dt_h * 3600.0)
    volumen_Pe = float(Pe_acum[-1] * A_km2 * 1e3)
    S = retencion_S(CN)
    return {"t_h": t, "caudal_m3s": Q, "P_mm": bloques_mm, "Pe_mm": Pe, "P_total_mm": float(P_acum[-1]),
            "Pe_total_mm": float(Pe_acum[-1]), "Pe_sobre_P": float(Pe_acum[-1] / P_acum[-1]) if P_acum[-1] > 0 else np.nan,
            "CN": float(CN), "S_mm": S, "Ia_mm": lam * S, "Qp_m3s": float(Q.max()), "t_pico_h": float(t[np.argmax(Q)]),
            "volumen_Q_m3": volumen_Q, "volumen_Pe_m3": volumen_Pe,
            "razon_volumen": volumen_Q / volumen_Pe if volumen_Pe > 0 else np.nan, **info}


def pulso_unico(P_mm: float, CN: float, A_km2: float, Tp_h: float) -> dict:
    """Laboratorio 7: un solo pulso. Qp = 2·A·Pe/(3.6·Tb), volumen = Pe·A."""
    Pe = float(pe_acumulada(P_mm, CN))
    Tb = 2.67 * Tp_h
    return {"Pe_mm": Pe, "Qp_m3s": 2.0 * A_km2 * Pe / (3.6 * Tb), "volumen_m3": Pe * A_km2 * 1e3, "Tb_h": Tb}
