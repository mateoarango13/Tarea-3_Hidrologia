"""Corre las 8 calibraciones de referencia (§5.1) con el protocolo común y guarda soluciones y métricas.

Qué hace
  0. Comprueba que la hipótesis de V1–V4 (hipotesis/C1_*.md) exista y ya no sea una plantilla:
     un commit limpio no basta, porque una plantilla en blanco también lo pasaría.
  1. Comprueba que no haya cambios sin commit en:
       - parametros/protocolo.yaml, rangos.yaml y calibracion.yaml;
       - hipotesis/.
     Así el historial de Git demuestra que rangos, semillas e hipótesis se fijaron ANTES de los
     resultados (§3B.2, §3B.3). Si hay cambios, se detiene. La opción --sin-verificar-git queda
     anotada en cada JSON.
  2. Para cada calibración de parametros/calibracion.yaml (o solo las pedidas con --solo):
       - arma el simulador del modelo con el adaptador hacia codigo/simular.py (persona A);
       - toma la máscara de calibración y la de validación del experimento (codigo/protocolo.py);
       - calibra con evolución diferencial (codigo/calibrar.py);
       - guarda parametros/soluciones/<id>_s<semilla>.json y su fila en registro_corridas.csv.
     V1_M2 se repite con las semillas de robustez.
  3. Escribe resultados/calibracion/metricas_calibraciones.csv: una fila por calibración, semilla
     y periodo, con NSE, KGE (r, α, β), PBIAS, MAE, RMSE, NSE log, parámetros y costo (s).

Contrato con la persona A (por acordar; ver REVISION_AVANCE_T3.md)
  codigo/simular.py debe ofrecer simulador_para(modelo) -> función par -> DataFrame diario.
  El DataFrame cubre el periodo completo de datos/base (1980-01-01 a 2020-04-30, 14 731 días) y
  trae la columna 'q' (mm/d), además de todos los estados y flujos. La función arma por dentro
  los forzamientos y los estados iniciales. NUNCA recibe caudal observado.

Uso
  python codigo/correr_calibraciones.py                      # las 8 de referencia
  python codigo/correr_calibraciones.py --solo V1_M1 V1_M2   # algunas
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibrar import RAIZ, calibrar, guardar_solucion, leer_configuracion, leer_rangos  # noqa: E402
from protocolo import cargar, mascaras_experimento  # noqa: E402

DIR_RES = RAIZ / "resultados" / "calibracion"
VIGILADOS = ["parametros/protocolo.yaml", "parametros/rangos.yaml", "parametros/calibracion.yaml", "hipotesis"]


def hipotesis_pendientes() -> list[str]:
    """Problemas con la hipótesis de V1–V4 (C1), que debe estar escrita antes de calibrar (§3B.2).

    Un commit limpio no basta: una plantilla en blanco también pasaría el control de Git.
    """
    archivos = sorted((RAIZ / "hipotesis").glob("C1_*.md"))
    if not archivos:
        return ["no hay ninguna hipótesis C1_*.md en hipotesis/"]
    return [f"{a.relative_to(RAIZ)} sigue siendo una plantilla (quite «_PLANTILLA» cuando esté llena)"
            for a in archivos if "PLANTILLA" in a.name.upper()]


def verificar_orden_git() -> list[str]:
    """Archivos vigilados con cambios sin commit (lista vacía = todo está en el historial)."""
    salida = subprocess.run(["git", "status", "--porcelain", "--", *VIGILADOS], cwd=RAIZ,
                            capture_output=True, text=True, check=True).stdout
    return [linea[3:] for linea in salida.splitlines() if linea.strip()]


def simulador_por_defecto(modelo: str):
    try:
        from simular import simulador_para  # codigo/simular.py, persona A
    except ImportError as e:
        raise SystemExit("Todavía no existe codigo/simular.py con simulador_para(modelo) (persona A): "
                         "no hay modelos que calibrar.") from e
    return simulador_para(modelo)


def rangos_del_modelo(cfg: dict, modelo: str):
    rangos, restr = leer_rangos(cfg["bloques_parametros"][modelo])
    for p in cfg.get("quitar_en", {}).get(modelo, []):
        rangos.pop(p, None)
        restr = [r for r in restr if p not in r]
    return rangos, restr


def correr_una(cal: dict, simulador, q_obs, m: pd.DataFrame, eps: float, cfg: dict, semilla: int,
               directorio: Path, notas: str = "") -> tuple[dict, list[dict]]:
    """Una calibración + su registro. Devuelve el resultado y las filas de la tabla de métricas."""
    mcal, mval = mascaras_experimento(m, cal["experimento"])
    rangos, restr = rangos_del_modelo(cfg, cal["modelo"])
    res = calibrar(simulador, q_obs, mcal, rangos, criterio=cal["criterio"], semilla=semilla,
                   presupuesto=cfg["presupuesto"], restricciones=restr,
                   mascaras_eval={"validacion": mval}, eps=eps)
    ruta = guardar_solucion(res, cal["id"], cal["modelo"], cal["experimento"], directorio=directorio, notas=notas)
    filas = []
    for periodo, met in res["metricas"].items():
        filas.append({"id": cal["id"], "modelo": cal["modelo"], "experimento": cal["experimento"],
                      "criterio": cal["criterio"], "semilla": semilla, "periodo": periodo,
                      **{k: v for k, v in met.items() if k != "motivos"},
                      "segundos_calibracion": round(res["segundos"], 1), "simulaciones": res["evaluaciones_contadas"],
                      "convergio": res["de"]["success"], "archivo": ruta.name,
                      **{f"par_{k}": v for k, v in res["parametros"].items()}})
    return res, filas


def main(argv=None, fabrica_simulador=simulador_por_defecto) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--solo", nargs="*", help="ids de calibraciones (por defecto, todas)")
    ap.add_argument("--sin-verificar-git", action="store_true",
                    help="no exigir la hipótesis C1 escrita ni el commit previo de parámetros e "
                         "hipótesis (queda anotado en cada JSON)")
    args = ap.parse_args(argv)

    problemas = hipotesis_pendientes()
    if problemas and not args.sin_verificar_git:
        print("La hipótesis de V1–V4 debe estar escrita ANTES de calibrar (§3B.2):")
        for p in problemas:
            print("   ", p)
        print("Escríbala con sus palabras, haga commit y vuelva a correr.")
        return 2
    pendientes = verificar_orden_git()
    if pendientes and not args.sin_verificar_git:
        print("Hay cambios sin commit en archivos que deben quedar fijados ANTES de calibrar:")
        for p in pendientes:
            print("   ", p)
        print("Haga commit de parámetros e hipótesis y vuelva a correr (§3B.2 y §3B.3).")
        return 2
    notas = "SIN verificación de hipótesis ni de orden en git" if args.sin_verificar_git else ""

    cfg = leer_configuracion()
    cuenca, m, clasif, prot, eps = cargar()
    q_obs = cuenca["q_mm"].to_numpy()
    lista = [c for c in cfg["calibraciones"] if not args.solo or c["id"] in args.solo]
    if args.solo and len(lista) != len(args.solo):
        raise SystemExit(f"ids desconocidos: {sorted(set(args.solo) - {c['id'] for c in lista})}")

    filas = []
    for cal in lista:
        semillas = [cfg["semillas"]["principal"]]
        if cal["id"] == "V1_M2":
            semillas += list(cfg["semillas"].get("robustez_V1_M2", []))
        simulador = fabrica_simulador(cal["modelo"])
        for s in semillas:
            print(f"== {cal['id']} · {cal['modelo']} · {cal['experimento']} · {cal['criterio']} · semilla {s}", flush=True)
            res, f = correr_una(cal, simulador, q_obs, m, eps, cfg, s, RAIZ / "parametros" / "soluciones", notas)
            filas += f
            met = res["metricas"]
            print(f"   {cal['criterio']} calibración = {met['calibracion'][cal['criterio']]:.4f} · "
                  f"validación = {met['validacion'][cal['criterio']]:.4f} · {res['segundos']:.0f} s", flush=True)

    DIR_RES.mkdir(parents=True, exist_ok=True)
    ruta = DIR_RES / "metricas_calibraciones.csv"
    nueva = pd.DataFrame(filas)
    if ruta.exists():                     # se agregan corridas; no se borran las anteriores
        nueva = pd.concat([pd.read_csv(ruta), nueva], ignore_index=True)
    nueva.to_csv(ruta, index=False, float_format="%.6g")
    print(f"Métricas en {ruta.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
