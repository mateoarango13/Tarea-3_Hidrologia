"""Hidrograma unitario instantáneo de Nash aplicado a la descarga rápida de HBV (§4.1).

Qué hace
  - pesos_nash(n, k): pesos INTEGRADOS de un paso Δt = 1 día (no muestras puntuales):
        w_j = ∫_{jΔt}^{(j+1)Δt} h(t) dt,   h(t) = (t/k)^(n−1)·e^(−t/k) / (k·Γ(n)).
    La integral de h es la función gamma incompleta regularizada, así que
        w_j = Γ_reg(n, (j+1)Δt/k) − Γ_reg(n, jΔt/k).
    La cola se trunca cuando la masa acumulada llega a 1 − tol (tolerancia explícita) y los
    pesos se normalizan para que sumen 1. Se devuelve la masa truncada.
  - transitar(q_r, w): q_r,out(t) = Σ_j w_j·q_r(t − j). Solo se transita q_r; el flujo base
    q_b no se modifica (§4.1).
  - almacen_transito(q_r, q_r_out): agua en tránsito al final de cada día. Entra en el balance
    de masa del modelo con Nash (§3.6).
"""
from __future__ import annotations

import numpy as np
from scipy.signal import lfilter
from scipy.special import gammainc

TOL_COLA = 1.0e-6     # masa máxima que se descarta al truncar la cola


def tiempo_al_pico(n: float, k: float) -> float:
    """t_p = (n − 1)·k, en días."""
    return (n - 1.0) * k


def tiempo_medio(n: float, k: float) -> float:
    """Tiempo medio (centroide) del hidrograma: n·k, en días."""
    return n * k


def pesos_nash(n: float, k: float, dt: float = 1.0, tol: float = TOL_COLA, max_pasos: int = 3650):
    """Pesos integrados, truncados y normalizados. Devuelve (w, info)."""
    if not (n > 0 and k > 0):
        raise ValueError("n y k deben ser positivos")
    bordes = np.arange(max_pasos + 1) * dt
    F = gammainc(n, bordes / k)                 # Γ_reg(n, t/k) = ∫_0^t h
    w = np.diff(F)
    acumulado = F[1:]
    if acumulado[-1] < 1.0 - tol:
        raise ValueError(f"con n = {n} y k = {k} la cola no cabe en {max_pasos} pasos")
    m = int(np.searchsorted(acumulado, 1.0 - tol) + 1)
    w = w[:m]
    masa = float(w.sum())
    return w / masa, {"n_pesos": m, "masa_truncada": 1.0 - masa, "tol": tol,
                      "tiempo_al_pico_d": tiempo_al_pico(n, k), "tiempo_medio_d": tiempo_medio(n, k)}


def transitar(q_r, w):
    """Convolución causal de q_r con los pesos (antes del primer día no hay caudal: 0).

    q_r puede ser (T,) o (T, S): se transita cada columna por separado.
    """
    return lfilter(np.asarray(w, float), [1.0], np.asarray(q_r, float), axis=0)


def almacen_transito(q_r, q_r_out):
    """Agua en tránsito al final de cada día: Σ entradas − Σ salidas hasta ese día."""
    return np.cumsum(np.asarray(q_r, float) - np.asarray(q_r_out, float), axis=0)
