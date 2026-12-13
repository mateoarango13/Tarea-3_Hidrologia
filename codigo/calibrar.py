"""Calibración por evolución diferencial (SciPy) y evaluación con el MISMO simulador (§5, §3A.1).

Contrato con los modelos (personas A y B)
  El calibrador no conoce las ecuaciones de ningún modelo. Recibe un `simulador`: una función
  par -> caudal simulado q (mm/d) del periodo COMPLETO, calentamiento incluido. Puede devolver
  un arreglo o un DataFrame con la columna 'q' (y, si existen, todos los estados y flujos).
  Ejemplo: simulador = lambda par: simular("M2", forzamientos, par, estados0).
  El simulador se arma con los forzamientos y los estados iniciales y NO recibe caudales
  observados (§3A.1; auditoría §3B.3). Por construcción, el observado solo lo ven `calibrar` y
  `evaluar`, y solo para calcular métricas.
  Simulador vectorizado (opcional; lo ofrece codigo/simular.py): si el objeto tiene
  `vectorizado = True` y un método `lote(par)` que recibe arreglos (S,) por parámetro y devuelve
  q de forma (S, T), la evolución diferencial evalúa la población entera en una llamada
  (vectorized=True, que en SciPy implica updating='deferred'). `lote` y la llamada normal usan
  el mismo núcleo de simulación; al final, evaluar() recalcula el criterio con la llamada
  normal y se exige que coincida (verificación «mismo simulador»).

Qué hace
  - calibrar(): corre scipy.optimize.differential_evolution con:
      - semilla;
      - presupuesto (maxiter, popsize);
      - criterio de convergencia (tol, atol);
      - inicialización por hipercubo latino;
      - restricciones lineales del tipo k2 < k1;
      - polish=False: la solución es la de DE, sin pulido local.
    Devuelve los parámetros, el objetivo, la historia de convergencia, las evaluaciones, el
    tiempo y las métricas de calibración y validación calculadas con evaluar(). Además
    comprueba que evaluar() reproduce el objetivo de la calibración (mismo simulador).
  - evaluar(): métricas de §5 (metricas.calcular_todas) en cualquier conjunto de máscaras, con
    el mismo simulador. Lo usan la validación y la prueba de auditoría «métrica de calibración
    recalculada desde el script de validación».
  - guardar_solucion(): escribe parametros/soluciones/<id>.json y agrega una fila a
    parametros/soluciones/registro_corridas.csv. Se registran TODAS las corridas y semillas,
    no solo la mejor (§3B.3).
  - leer_rangos() y leer_configuracion(): leen parametros/rangos.yaml y
    parametros/calibracion.yaml.

Decisiones
  - Si una métrica no está definida para un conjunto de parámetros (por ejemplo, un simulado
    constante en KGE), ese individuo recibe la penalización PENALIZACION y se CUENTA. El
    conteo queda en el resultado: nada se penaliza en silencio.
  - Un simulado con NaN o negativo detiene la calibración con error (metricas.preparar): es un
    error del modelo, no algo que deba esconder el optimizador.
"""
from __future__ import annotations

import csv
import json
import platform
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Mapping, Sequence

import numpy as np
import pandas as pd
import scipy
import yaml
from scipy.optimize import LinearConstraint, differential_evolution

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metricas import MetricaNoDefinida, calcular_todas, objetivo  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ARCH_RANGOS = RAIZ / "parametros" / "rangos.yaml"
ARCH_CONFIG = RAIZ / "parametros" / "calibracion.yaml"
DIR_SOL = RAIZ / "parametros" / "soluciones"
PENALIZACION = 1.0e6     # objetivo asignado cuando la métrica no está definida (se cuenta)
MARGEN = 1.0e-9          # en k2 < k1 se exige k1 − k2 ≥ MARGEN

Simulador = Callable[[dict], "np.ndarray | pd.DataFrame | pd.Series"]


@dataclass
class Presupuesto:
    estrategia: str = "best1bin"
    popsize: int = 15
    maxiter: int = 150
    tol: float = 1e-4
    atol: float = 0.0
    mutacion: tuple[float, float] = (0.5, 1.0)
    recombinacion: float = 0.7
    init: str = "latinhypercube"
    polish: bool = False

    def max_evaluaciones(self, n_parametros: int) -> int:
        """Cota de SciPy: (maxiter + 1) · popsize · n_parámetros evaluaciones."""
        return (self.maxiter + 1) * self.popsize * n_parametros


# ------------------------------------------------------------------ lectura de parámetros
def leer_configuracion(ruta: Path = ARCH_CONFIG) -> dict:
    with open(ruta, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    de = cfg["evolucion_diferencial"]
    cfg["presupuesto"] = Presupuesto(
        estrategia=de["estrategia"], popsize=int(de["popsize"]), maxiter=int(de["maxiter"]),
        tol=float(de["tol"]), atol=float(de["atol"]), mutacion=tuple(de["mutacion"]),
        recombinacion=float(de["recombinacion"]), init=de["init"], polish=bool(de["polish"]))
    return cfg


def leer_rangos(bloques: Sequence[str], ruta: Path = ARCH_RANGOS) -> tuple[dict, list]:
    """Une los rangos y restricciones de los bloques pedidos, por ejemplo ['M2', 'nieve']."""
    with open(ruta, encoding="utf-8") as f:
        todo = yaml.safe_load(f)
    rangos: dict[str, tuple[float, float]] = {}
    restricciones: list[tuple[str, str]] = []
    for b in bloques:
        if b not in todo:
            raise KeyError(f"'{b}' no está en {ruta.name}")
        for nombre, (lo, hi) in todo[b]["parametros"].items():
            if nombre in rangos:
                raise ValueError(f"el parámetro {nombre} aparece en dos bloques")
            if not float(lo) < float(hi):
                raise ValueError(f"rango vacío para {nombre}: [{lo}, {hi}]")
            rangos[nombre] = (float(lo), float(hi))
        restricciones += [tuple(r) for r in todo[b].get("restricciones", [])]
    return rangos, restricciones


# ------------------------------------------------------------------ utilidades
def caudal(salida) -> np.ndarray:
    """Extrae q (mm/d) de lo que devuelva el simulador."""
    if isinstance(salida, pd.DataFrame):
        if "q" not in salida.columns:
            raise ValueError("el DataFrame del simulador no tiene la columna 'q'")
        return salida["q"].to_numpy(dtype=float)
    return np.asarray(salida, dtype=float).ravel()


def restricciones_lineales(nombres: Sequence[str], restricciones: Sequence[tuple[str, str]]):
    """Cada par (menor, mayor) se vuelve la fila mayor − menor ≥ MARGEN de un LinearConstraint."""
    if not restricciones:
        return ()
    filas = []
    for menor, mayor in restricciones:
        if menor not in nombres or mayor not in nombres:
            raise KeyError(f"restricción {menor} < {mayor} con parámetros que no se calibran")
        fila = np.zeros(len(nombres))
        fila[nombres.index(mayor)], fila[nombres.index(menor)] = 1.0, -1.0
        filas.append(fila)
    return (LinearConstraint(np.vstack(filas), lb=MARGEN, ub=np.inf),)


def cumple_restricciones(par: Mapping[str, float], restricciones) -> bool:
    return all(par[mayor] - par[menor] >= MARGEN * (1 - 1e-6) for menor, mayor in restricciones)


def _estado_git() -> dict:
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True,
                                text=True, check=True).stdout.strip()
        # Las soluciones que va escribiendo la propia corrida no cuentan como «cambios sin commit».
        sucio = subprocess.run(["git", "status", "--porcelain", "--", "codigo", "parametros", "datos",
                                ":(exclude)parametros/soluciones"],
                               cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
        return {"commit": commit, "cambios_sin_commit_en_codigo_parametros_datos": bool(sucio)}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "cambios_sin_commit_en_codigo_parametros_datos": None}


def _a_json(x):
    if isinstance(x, dict):
        return {str(k): _a_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_a_json(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


# ------------------------------------------------------------------ evaluación
def evaluar(simulador: Simulador, par: Mapping[str, float], q_obs, mascaras: Mapping[str, np.ndarray],
            eps: float | None = None, devolver_simulacion: bool = False):
    """Métricas de §5 en cada máscara, con UNA corrida del simulador."""
    salida = simulador(dict(par))
    q = caudal(salida)
    obs = np.asarray(q_obs, dtype=float)
    if q.shape != obs.shape:
        raise ValueError(f"el simulador devolvió {q.size} días y el observado tiene {obs.size}")
    met = {nombre: calcular_todas(obs, q, m, eps) for nombre, m in mascaras.items()}
    return (met, salida) if devolver_simulacion else met


# ------------------------------------------------------------------ calibración
def calibrar(simulador: Simulador, q_obs, mascara_cal, rangos: Mapping[str, tuple[float, float]],
             criterio: str = "NSE", semilla: int = 2026, presupuesto: Presupuesto | None = None,
             restricciones: Sequence[tuple[str, str]] = (), fijos: Mapping[str, float] | None = None,
             mascaras_eval: Mapping[str, np.ndarray] | None = None, eps: float | None = None,
             mostrar: bool = False) -> dict:
    """Calibra los parámetros de `rangos` minimizando 1 − criterio en `mascara_cal`.

    mascaras_eval: máscaras donde se reportan métricas al final (por ejemplo {'cal': ..., 'val': ...}).
    Se evalúan con evaluar(), es decir, con el mismo simulador y en una corrida independiente.
    """
    presupuesto = presupuesto or Presupuesto()
    nombres = list(rangos)
    limites = [tuple(map(float, rangos[n])) for n in nombres]
    obs = np.asarray(q_obs, dtype=float)
    mcal = np.asarray(mascara_cal, dtype=bool)
    if mcal.shape != obs.shape:
        raise ValueError("la máscara de calibración y el observado tienen longitudes distintas")
    if not (mcal & np.isfinite(obs)).any():
        raise ValueError("la máscara de calibración no tiene días con caudal observado")
    fijos = dict(fijos or {})
    solapados = set(fijos) & set(nombres)
    if solapados:
        raise ValueError(f"parámetros a la vez fijos y calibrables: {sorted(solapados)}")

    contador = {"evaluaciones": 0, "no_definidas": 0}
    historia: list[float] = []

    def armar(x) -> dict:
        par = dict(zip(nombres, (float(v) for v in x)))
        par.update(fijos)
        return par

    def objetivo_contado(q) -> float:
        try:
            return objetivo(obs, q, mcal, criterio)
        except MetricaNoDefinida:
            contador["no_definidas"] += 1
            return PENALIZACION

    def f(x) -> float:
        contador["evaluaciones"] += 1
        return objetivo_contado(caudal(simulador(armar(x))))

    def f_lote(X) -> np.ndarray:
        """X: (n_parámetros, S), como lo entrega SciPy con vectorized=True. Devuelve (S,)."""
        X = np.asarray(X, dtype=float).reshape(len(nombres), -1)
        par = {n: X[i] for i, n in enumerate(nombres)}
        par.update(fijos)
        Q = np.asarray(simulador.lote(par), dtype=float)
        if Q.shape != (X.shape[1], obs.size):
            raise ValueError(f"lote() devolvió {Q.shape}; se esperaba {(X.shape[1], obs.size)}")
        contador["evaluaciones"] += Q.shape[0]
        return np.array([objetivo_contado(q) for q in Q])

    vectorizado = bool(getattr(simulador, "vectorizado", False)) and callable(getattr(simulador, "lote", None))

    def avance(intermediate_result):
        historia.append(float(intermediate_result.fun))
        if mostrar:
            print(f"  generación {len(historia):4d}: 1 − {criterio} = {intermediate_result.fun:.6f}", flush=True)

    opciones = dict(strategy=presupuesto.estrategia, maxiter=presupuesto.maxiter,
                    popsize=presupuesto.popsize, tol=presupuesto.tol, atol=presupuesto.atol,
                    mutation=presupuesto.mutacion, recombination=presupuesto.recombinacion, seed=semilla,
                    init=presupuesto.init, polish=presupuesto.polish,
                    constraints=restricciones_lineales(nombres, restricciones), callback=avance)
    actualizacion = "deferred" if vectorizado else "immediate"
    t0 = time.perf_counter()
    if vectorizado:
        r = differential_evolution(f_lote, limites, vectorized=True, updating=actualizacion, **opciones)
    else:
        r = differential_evolution(f, limites, updating=actualizacion, **opciones)
    segundos = time.perf_counter() - t0

    par_opt = armar(r.x)
    mascaras = {"calibracion": mcal, **dict(mascaras_eval or {})}
    met = evaluar(simulador, par_opt, obs, mascaras, eps)
    recalculado = met["calibracion"]["NSE" if criterio == "NSE" else "KGE"]
    # Tolerancia 1e-12: el camino por lotes y la corrida individual pueden diferir en el último
    # dígito de punto flotante (≈1e-15 mm/d, por las instrucciones vectoriales del procesador).
    mismo = bool(np.isclose(recalculado, 1.0 - float(r.fun), rtol=0.0, atol=1e-12))

    return {
        "parametros": par_opt,
        "parametros_calibrados": nombres,
        "fijos": fijos,
        "rangos": {n: list(rangos[n]) for n in nombres},
        "restricciones": [f"{a} < {b}" for a, b in restricciones],
        "cumple_restricciones": cumple_restricciones(par_opt, restricciones),
        "criterio": criterio,
        "objetivo_1_menos_criterio": float(r.fun),
        "semilla": semilla,
        "presupuesto": asdict(presupuesto),
        "max_evaluaciones_teorico": presupuesto.max_evaluaciones(len(nombres)),
        # Ojo: con vectorized=True, r.nfev de SciPy cuenta LLAMADAS (lotes), no simulaciones;
        # el número de simulaciones es evaluaciones_contadas.
        "de": {"nit": int(r.nit), "nfev": int(r.nfev), "success": bool(r.success), "message": str(r.message),
               "constr_violation": float(getattr(r, "constr_violation", 0.0) or 0.0)},
        "evaluacion_vectorizada": vectorizado,
        "actualizacion_de": actualizacion,
        "evaluaciones_contadas": contador["evaluaciones"],
        "evaluaciones_no_definidas_penalizadas": contador["no_definidas"],
        "historia_mejor_objetivo": historia,
        "segundos": segundos,
        "segundos_por_simulacion": segundos / max(contador["evaluaciones"], 1),
        "metricas": met,
        "verificacion_mismo_simulador": {"criterio_recalculado": recalculado,
                                         "criterio_desde_de": 1.0 - float(r.fun), "coinciden": mismo},
    }


# ------------------------------------------------------------------ registro
def guardar_solucion(resultado: dict, id_calibracion: str, modelo: str, experimento: str,
                     directorio: Path = DIR_SOL, notas: str = "") -> Path:
    """JSON completo de la corrida + una fila en registro_corridas.csv (todas las semillas)."""
    directorio.mkdir(parents=True, exist_ok=True)
    meta = {
        "id": id_calibracion, "modelo": modelo, "experimento": experimento,
        "fecha_hora": datetime.now().isoformat(timespec="seconds"), "notas": notas,
        "git": _estado_git(),
        "versiones": {"python": platform.python_version(), "numpy": np.__version__,
                      "scipy": scipy.__version__, "pandas": pd.__version__},
    }
    sufijo = f"_s{resultado['semilla']}"
    ruta = directorio / f"{id_calibracion}{sufijo}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(_a_json({**meta, **resultado}), f, ensure_ascii=False, indent=2)

    reg = directorio / "registro_corridas.csv"
    met = resultado["metricas"]
    fila = {
        "fecha_hora": meta["fecha_hora"], "id": id_calibracion, "modelo": modelo, "experimento": experimento,
        "criterio": resultado["criterio"], "semilla": resultado["semilla"],
        "n_parametros": len(resultado["parametros_calibrados"]),
        "simulaciones": resultado["evaluaciones_contadas"],     # con vectorized=True, nfev de SciPy cuenta lotes
        "nit": resultado["de"]["nit"], "convergio": resultado["de"]["success"],
        "objetivo": resultado["objetivo_1_menos_criterio"],
        **{f"{m}_{per}": met.get(per, {}).get(m) for per in ("calibracion", "validacion")
           for m in ("NSE", "KGE", "PBIAS", "NSElog")},
        "segundos": round(resultado["segundos"], 2), "commit": meta["git"]["commit"],
        "codigo_sin_commit": meta["git"]["cambios_sin_commit_en_codigo_parametros_datos"],
        "archivo": ruta.name, "parametros": json.dumps(_a_json(resultado["parametros"])),
    }
    nuevo = not reg.exists()
    with open(reg, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fila))
        if nuevo:
            w.writeheader()
        w.writerow(fila)
    return ruta
