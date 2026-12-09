"""Métricas de desempeño de la Tarea 3 (§5) con una máscara común de observaciones válidas.

Qué hace
  Calcula NSE, KGE (y sus tres componentes), PBIAS, MAE, RMSE y NSE logarítmico entre el caudal
  observado y el simulado (ambos en mm/d). Lo usan la calibración (codigo/calibrar.py), la
  validación y las comparaciones entre modelos, así que todos ven exactamente las mismas fórmulas.

Convenciones (fijadas aquí para todo el grupo)
  - Máscara común: solo cuentan los días con mascara = True y caudal observado finito
    (q_valido = 1 en la base). Los caudales faltantes NUNCA se rellenan ni se reemplazan por cero.
  - Si el simulado tiene NaN, inf o valores negativos en un día evaluado, se lanza un error:
    eso es un problema del modelo y no debe esconderse dentro de una métrica.
  - NSE    = 1 − Σ(s − o)² / Σ(o − ō)²
  - KGE    = 1 − √[(r − 1)² + (α − 1)² + (β − 1)²], con α = σs/σo y β = μs/μo (Gupta et al., 2009)
  - PBIAS  = 100 · Σ(s − o) / Σo. POSITIVO = el modelo SOBREESTIMA el volumen (convención §5).
  - NSElog = NSE de ln(q + ε). ε es un desplazamiento positivo, explícito y COMÚN a todos los
    modelos y periodos: ε = q̄_obs/100 del periodo de análisis (como en el laboratorio 9). Se
    calcula una sola vez con `epsilon_comun` y se guarda en resultados/protocolo/.
  - Casos no definidos (se devuelve NaN y el motivo, nunca un número inventado):
      n < 2 días válidos ............................... todas
      Σ(o − ō)² = 0 (observado constante) .............. NSE, NSElog, KGE
      Σo = 0 ........................................... PBIAS, β de KGE
      σs = 0 (simulado constante) ...................... r de KGE y, por tanto, KGE

Uso
  from metricas import calcular_todas, epsilon_comun
  m = calcular_todas(q_obs, q_sim, mascara, eps)   # dict con n, NSE, KGE, KGE_r, ... y motivos
"""
from __future__ import annotations

import math

import numpy as np

NOMBRES = ("NSE", "KGE", "KGE_r", "KGE_alfa", "KGE_beta", "PBIAS", "MAE", "RMSE", "NSElog")
TOL_NEGATIVO = 1e-9   # mm/d: un simulado más negativo que esto es un error del modelo, no redondeo


class MetricaNoDefinida(ValueError):
    """La métrica no tiene valor con estos datos (por ejemplo, observado constante)."""


# ------------------------------------------------------------------ preparación de datos
def _a_arreglo(x) -> np.ndarray:
    return np.asarray(x, dtype=float).ravel()


def preparar(obs, sim, mascara=None) -> tuple[np.ndarray, np.ndarray]:
    """Devuelve (o, s) con solo los días evaluables: mascara & observado finito.

    Lanza ValueError si las longitudes no coinciden o si el simulado tiene NaN, inf o valores
    negativos en un día evaluable.
    """
    o, s = _a_arreglo(obs), _a_arreglo(sim)
    if o.shape != s.shape:
        raise ValueError(f"obs y sim tienen longitudes distintas: {o.size} y {s.size}")
    m = np.ones(o.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool).ravel()
    if m.shape != o.shape:
        raise ValueError(f"la máscara tiene {m.size} días y las series {o.size}")
    usar = m & np.isfinite(o)
    s_usar = s[usar]
    if not np.all(np.isfinite(s_usar)):
        raise ValueError("el caudal simulado tiene NaN o inf en días evaluados: revise el modelo")
    if np.any(s_usar < -TOL_NEGATIVO):
        raise ValueError("el caudal simulado es negativo en días evaluados: revise el modelo")
    return o[usar], s_usar


def epsilon_comun(q_obs, mascara=None, factor: float = 0.01) -> float:
    """ε del NSE logarítmico: factor · media del caudal observado válido (por defecto q̄/100)."""
    o = _a_arreglo(q_obs)
    m = np.ones(o.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool).ravel()
    o = o[m & np.isfinite(o)]
    if o.size == 0:
        raise MetricaNoDefinida("no hay caudales válidos para calcular ε")
    eps = factor * float(o.mean())
    if not eps > 0:
        raise MetricaNoDefinida("ε debe ser positivo")
    return eps


# ------------------------------------------------------------------ métricas individuales
def _exigir_n(o: np.ndarray, minimo: int = 2) -> None:
    if o.size < minimo:
        raise MetricaNoDefinida(f"solo hay {o.size} días válidos (mínimo {minimo})")


def _constante(x: np.ndarray) -> bool:
    """Serie constante. Se usa ptp == 0 y NO std == 0: la std de una serie constante puede salir
    1e-16 por redondeo de la media, y entonces r de KGE resulta NaN o basura."""
    return float(np.ptp(x)) == 0.0


def nse(o: np.ndarray, s: np.ndarray) -> float:
    _exigir_n(o)
    if _constante(o):
        raise MetricaNoDefinida("observado constante: Σ(o − ō)² = 0")
    den = float(np.sum((o - o.mean()) ** 2))
    return 1.0 - float(np.sum((s - o) ** 2)) / den


def nse_log(o: np.ndarray, s: np.ndarray, eps: float) -> float:
    if not eps > 0:
        raise ValueError("ε del NSE logarítmico debe ser positivo y explícito")
    return nse(np.log(o + eps), np.log(s + eps))


def kge(o: np.ndarray, s: np.ndarray) -> tuple[float, float, float, float]:
    """KGE de Gupta et al. (2009). Devuelve (KGE, r, α, β)."""
    _exigir_n(o)
    if _constante(o):
        raise MetricaNoDefinida("observado constante: σo = 0")
    if _constante(s):
        raise MetricaNoDefinida("simulado constante: r no definido")
    mo, ms = float(o.mean()), float(s.mean())
    if mo == 0.0:
        raise MetricaNoDefinida("media observada nula: β no definido")
    so, ss = float(o.std()), float(s.std())
    r = float(np.corrcoef(o, s)[0, 1])
    if not np.isfinite(r):
        raise MetricaNoDefinida("r no finito")
    alfa, beta = ss / so, ms / mo
    return 1.0 - math.sqrt((r - 1) ** 2 + (alfa - 1) ** 2 + (beta - 1) ** 2), r, alfa, beta


def pbias(o: np.ndarray, s: np.ndarray) -> float:
    """Sesgo porcentual. POSITIVO = sobreestimación del volumen (convención del enunciado)."""
    _exigir_n(o, 1)
    tot = float(o.sum())
    if tot == 0.0:
        raise MetricaNoDefinida("Σo = 0")
    return 100.0 * float(np.sum(s - o)) / tot


def mae(o: np.ndarray, s: np.ndarray) -> float:
    _exigir_n(o, 1)
    return float(np.mean(np.abs(s - o)))


def rmse(o: np.ndarray, s: np.ndarray) -> float:
    _exigir_n(o, 1)
    return float(np.sqrt(np.mean((s - o) ** 2)))


# ------------------------------------------------------------------ todas juntas
def calcular_todas(obs, sim, mascara=None, eps: float | None = None) -> dict:
    """Todas las métricas en los mismos días. Las no definidas valen NaN y su motivo queda en 'motivos'.

    eps: ε común del NSE logarítmico. Si es None, NSElog queda NaN (no se inventa un ε).
    """
    o, s = preparar(obs, sim, mascara)
    out: dict = {"n": int(o.size), "eps": eps, "motivos": {}}

    def guardar(nombre, funcion):
        try:
            out[nombre] = funcion()
        except MetricaNoDefinida as e:
            out[nombre] = float("nan")
            out["motivos"][nombre] = str(e)

    guardar("NSE", lambda: nse(o, s))
    try:
        k, r, a, b = kge(o, s)
        out.update(KGE=k, KGE_r=r, KGE_alfa=a, KGE_beta=b)
    except MetricaNoDefinida as e:
        out.update(KGE=float("nan"), KGE_r=float("nan"), KGE_alfa=float("nan"), KGE_beta=float("nan"))
        out["motivos"]["KGE"] = str(e)
    guardar("PBIAS", lambda: pbias(o, s))
    guardar("MAE", lambda: mae(o, s))
    guardar("RMSE", lambda: rmse(o, s))
    if eps is None:
        out["NSElog"] = float("nan")
        out["motivos"]["NSElog"] = "no se entregó ε común"
    else:
        guardar("NSElog", lambda: nse_log(o, s, eps))
    return out


def objetivo(obs, sim, mascara, criterio: str = "NSE") -> float:
    """Función objetivo a MINIMIZAR en la calibración: 1 − NSE o 1 − KGE.

    Si la métrica no está definida se lanza MetricaNoDefinida. Aquí no se penaliza en silencio:
    calibrar.py la atrapa, asigna una penalización explícita y CUENTA cuántas veces ocurrió
    (queda en el JSON de la solución). Con caudal observado válido solo pasa si el simulado es
    constante.
    """
    o, s = preparar(obs, sim, mascara)
    if criterio == "NSE":
        valor = 1.0 - nse(o, s)
    elif criterio == "KGE":
        valor = 1.0 - kge(o, s)[0]
    else:
        raise ValueError(f"criterio desconocido: {criterio} (use 'NSE' o 'KGE')")
    if not np.isfinite(valor):                   # nunca se devuelve un NaN al optimizador
        raise MetricaNoDefinida(f"objetivo no finito ({valor})")
    return valor
