"""Utilidades comunes de los experimentos de §4 y §6 (sensibilidad, equifinalidad, Nash, comparaciones,
análisis profundo, firmas simuladas, tormentas SCS-CN y tabla final).

Reglas que imponen todos los scripts
  1. Hipótesis primero (§3B.2): cada experimento declara su archivo de hipotesis/. El script se
     detiene si el archivo no existe, si sigue siendo plantilla (*PLANTILLA*) o si tiene cambios
     sin commit. Así el historial de Git muestra que la predicción es anterior al resultado.
  2. Mismo simulador (§3B.3): los modelos se arman con simular.simulador_para, el mismo que usa la
     calibración (con los ciclos de calentamiento del protocolo).
  3. Modo --prueba: reemplaza el caudal observado por uno SINTÉTICO y escribe en otra carpeta.
     Sirve para comprobar que el script corre de punta a punta sin producir resultados reales
     (no se mira el observado ni se adelanta ningún experimento).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "codigo"))
from lectura import leer_forzamientos  # noqa: E402
from protocolo import cargar  # noqa: E402
from simular import simulador_para  # noqa: E402

DIR_SOL = RAIZ / "parametros" / "soluciones"
SEMILLA = 2026

# Hipótesis de cada experimento (archivo en hipotesis/) y quién la escribe
HIPOTESIS = {
    "sensibilidad": ("C2_*.md", "Tomás (C)"),
    "equifinalidad": ("C2_*.md", "Tomás (C)"),
    "nash": ("A1_*.md", "Mateo (A)"),
    "comparacion_M1_M2": ("A2_*.md", "Mateo (A)"),
    "tormentas_scs": ("A3_*.md", "Mateo (A)"),
    "analisis_profundo_M2": ("A4_*.md", "Mateo (A)"),
    "comparacion_M2_M4": ("B1_*.md", "Bryan (B)"),
    "analisis_profundo_M4b": ("B2_*.md", "Bryan (B)"),
    "actividades_suelos": ("B3_*.md", "Bryan (B)"),
}


def argumentos(descripcion: str) -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=descripcion)
    ap.add_argument("--prueba", action="store_true",
                    help="caudal observado SINTÉTICO y salida aparte (no produce resultados reales)")
    ap.add_argument("--soluciones", type=Path, default=DIR_SOL, help="carpeta de soluciones calibradas")
    ap.add_argument("--salida", type=Path, default=None, help="carpeta de salida (por defecto resultados/ y figuras/)")
    return ap


def exigir_hipotesis(experimentos: list[str], prueba: bool) -> list[str]:
    """Rutas de las hipótesis; se detiene si falta alguna, si es plantilla o si no tiene commit."""
    if prueba:
        return []
    problemas, rutas = [], []
    for e in experimentos:
        patron, quien = HIPOTESIS[e]
        archivos = sorted((RAIZ / "hipotesis").glob(patron))
        if not archivos:
            problemas.append(f"falta hipotesis/{patron} ({e}; la escribe {quien})")
            continue
        for a in archivos:
            rel = str(a.relative_to(RAIZ))
            if "PLANTILLA" in a.name.upper():
                problemas.append(f"{rel} sigue siendo plantilla: llénela y quite «_PLANTILLA» del nombre ({quien})")
            estado = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=RAIZ,
                                    capture_output=True, text=True).stdout.strip()
            if estado:
                problemas.append(f"{rel} tiene cambios sin commit: haga commit ANTES de correr el experimento")
            rutas.append(rel)
    if problemas:
        print("No se corre el experimento: la hipótesis debe quedar registrada antes (§3B.2).")
        for p in problemas:
            print("   ", p)
        raise SystemExit(2)
    return rutas


def carpetas(nombre: str, salida: Path | None, prueba: bool) -> tuple[Path, Path]:
    if salida is None and prueba:
        raise SystemExit("En modo --prueba indique --salida (una carpeta fuera de resultados/).")
    if salida is None:
        res, fig = RAIZ / "resultados" / nombre, RAIZ / "figuras" / nombre
    else:
        res, fig = salida / "resultados" / nombre, salida / "figuras" / nombre
    res.mkdir(parents=True, exist_ok=True)
    fig.mkdir(parents=True, exist_ok=True)
    return res, fig


def cargar_solucion(id_cal: str, directorio: Path = DIR_SOL, semilla: int = SEMILLA) -> dict:
    ruta = directorio / f"{id_cal}_s{semilla}.json"
    if not ruta.exists():
        raise SystemExit(f"No existe {ruta}: primero corra la calibración {id_cal} (codigo/correr_calibraciones.py).")
    d = json.loads(ruta.read_text(encoding="utf-8"))
    d["_archivo"] = ruta.name
    return d


def observado(prueba: bool, F=None):
    """(cuenca, máscaras, clasificación, protocolo, eps, q_obs). En --prueba, q_obs es sintético."""
    cuenca, m, clasif, prot, eps = cargar()
    q = cuenca["q_mm"].to_numpy(dtype=float).copy()
    if prueba:
        F = F or leer_forzamientos()
        par = {"FC": 300.0, "beta": 2.5, "LP": 0.6, "PERC": 1.5, "k1": 0.25, "k2": 0.03, "TT": 0.5, "CFMAX": 3.5}
        sint = simulador_para("M2", F, ciclos_calentamiento=0)(par)["q"].to_numpy()
        rng = np.random.default_rng(SEMILLA)
        q = np.where(np.isfinite(q), sint * np.exp(rng.normal(0, 0.15, sint.size)), np.nan)
    return cuenca, m, clasif, prot, eps, q


def escribir_procedencia(carpeta: Path, hipotesis: list[str], soluciones: list[str], prueba: bool, extra: dict | None = None,
                         fusionar: bool = False):
    """Escribe procedencia.json. Con fusionar=True conserva lo que dejó otra parte del mismo script.

    Hace falta cuando un script se corre por partes que escriben en la misma carpeta (por ejemplo,
    el análisis profundo de M2 y el de M4b): las listas se unen sin repetir y el resto se actualiza.
    """
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    info = {"commit": commit, "hipotesis": hipotesis, "soluciones": soluciones, "modo_prueba_caudal_sintetico": prueba,
            "fecha": pd.Timestamp.now().isoformat(timespec="seconds"), **(extra or {})}
    ruta = carpeta / "procedencia.json"
    if fusionar and ruta.exists():
        previa = json.loads(ruta.read_text(encoding="utf-8"))
        if previa.get("modo_prueba_caudal_sintetico") == prueba:
            for clave, valor in previa.items():
                if isinstance(valor, list) and isinstance(info.get(clave), list):
                    info[clave] = list(dict.fromkeys(valor + info[clave]))
                elif clave not in info:
                    info[clave] = valor
    ruta.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def guardar_fusionando(tabla: pd.DataFrame, ruta: Path, columna: str, orden: list[str], **kw) -> pd.DataFrame:
    """Guarda `tabla` reemplazando solo sus filas en `ruta` y conservando las de otras partes.

    `columna` identifica la parte (modelo o comparación) y `orden`, el orden en que se escriben.
    Sin esto, correr el script por partes borraba los resultados de la parte anterior.
    """
    if ruta.exists():
        previa = pd.read_csv(ruta)
        previa = previa[~previa[columna].isin(tabla[columna].unique())]
        tabla = pd.concat([previa, tabla], ignore_index=True)
    rango = {v: i for i, v in enumerate(orden)}
    tabla = tabla.sort_values(columna, key=lambda s: s.map(rango).fillna(len(orden)), kind="stable")
    tabla.to_csv(ruta, index=False, **kw)
    return tabla


def q_exc(q: np.ndarray, p: float) -> float:
    """Caudal excedido el p % del tiempo (Q5 alto, Q95 bajo), sin NaN."""
    x = np.asarray(q, float)
    x = x[np.isfinite(x)]
    return float(np.percentile(x, 100.0 - p))
