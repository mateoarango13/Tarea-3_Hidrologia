"""Corre la Tarea 3 de punta a punta, en orden, respetando las hipótesis registradas (§3B.2).

Cada paso es un script independiente. Si un experimento todavía no tiene su hipótesis con commit,
el script se detiene con código 2 y aquí se informa como PENDIENTE; los demás pasos siguen. Las
calibraciones solo se corren si falta alguna solución (para no repetirlas), salvo --recalibrar.

Uso (desde la raíz del repositorio):
  python codigo/correr_todo.py                    # todo lo que se pueda correr
  python codigo/correr_todo.py --solo pruebas datos suelos
  python codigo/correr_todo.py --lista            # muestra los pasos
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PY = sys.executable
SOLUCIONES = ["V1_M1", "V1_M2", "V1_M4a", "V1_M4b", "V2_M2", "V3_M2", "V4_M2", "V1_M2_KGE"]

# (nombre, comando, qué hace, hipótesis que exige)
PASOS = [
    ("pruebas", ["-m", "pytest", "-q", "codigo/pruebas"], "pruebas físicas y de laboratorio (§3A.4)", "—"),
    ("protocolo", ["codigo/protocolo.py"], "años hidrológicos, bloques y máscaras (§5.1)", "—"),
    ("datos", ["codigo/balance_largo_plazo.py"], "balance de largo plazo y Budyko (§2)", "—"),
    ("firmas_obs", ["codigo/firmas.py"], "firmas del caudal observado (§6.1)", "—"),
    ("suelos", ["codigo/suelos.py"], "actividades 1 y 3 de §6.0A; la 2 exige B3", "B3 (solo actividad 2)"),
    ("calibraciones", ["codigo/correr_calibraciones.py"], "8 calibraciones + 2 semillas extra (§5.1)", "C1"),
    ("calentamiento", ["codigo/calentamiento.py"], "suficiencia del calentamiento con las soluciones (§5.1)", "—"),
    ("auditoria", ["auditoria/correr_auditoria.py"], "nueve riesgos de la auditoría (§3B.3)", "—"),
    ("tabla", ["codigo/experimentos/tabla_calibraciones.py"], "parámetros, métricas, firmas simuladas (§5, §6.1)", "C1"),
    ("sensibilidad", ["codigo/experimentos/sensibilidad.py"], "sensibilidad de M2 y M1 (§6.2)", "C2"),
    # 50 000 conjuntos: con los 5000 de parametros/calibracion.yaml hubo 0 aceptables y §6.3 pide ampliar
    # la muestra (commits 392d07e → 234c15a). Así correr_todo reproduce lo que está en resultados/.
    ("equifinalidad", ["codigo/experimentos/equifinalidad.py", "--n", "50000"], "hipercubo latino y envolventes (§6.3)", "C2"),
    # Complementos de la equifinalidad, agregados después de ver la muestra (0 aceptables con δ = 0.05):
    # el mismo hipercubo filtrado con δ = 0.20 (subcarpeta delta_0.20) y los perfiles del NSE alrededor del óptimo.
    ("equi_delta020", ["codigo/experimentos/equifinalidad.py", "--n", "50000", "--delta", "0.20"],
     "análisis complementario con δ = 0.20, elegido después de ver la muestra (§6.3)", "C2"),
    ("perfiles", ["codigo/experimentos/perfiles_equifinalidad.py"],
     "diagnóstico: perfiles del NSE, estados internos de los aceptables y figura de puntos con dos umbrales (§6.3)", "C2"),
    ("nash", ["codigo/experimentos/transito_nash.py"], "M2 con y sin tránsito de Nash (§4.1)", "A1"),
    ("M1_M2", ["codigo/experimentos/comparaciones.py", "--parte", "M1_M2"], "comparación M1–M2 (§6.4)", "A2"),
    ("tormentas", ["codigo/experimentos/tormentas_scs.py"], "tormentas SCS-CN (§4.2, módulo C)", "A3"),
    ("profundo_M2", ["codigo/experimentos/analisis_profundo.py", "--modelo", "M2"], "análisis profundo de M2 (§6.0)", "A4"),
    ("M2_M4", ["codigo/experimentos/comparaciones.py", "--parte", "M2_M4"], "comparación M2–M4a–M4b (§6.4)", "B1"),
    ("profundo_M4b", ["codigo/experimentos/analisis_profundo.py", "--modelo", "M4b"], "análisis profundo de M4b (§6.0)", "B2"),
    ("nieve", ["codigo/experimentos/nieve_vs_camels.py"], "diagnóstico: SWE simulado frente a CAMELS-CL (§6.0)", "—"),
    ("act_suelos", ["codigo/experimentos/actividades_suelos.py"], "actividades 4 y 6 de §6.0A", "B3"),
]


def faltan_soluciones() -> list[str]:
    d = RAIZ / "parametros" / "soluciones"
    return [s for s in SOLUCIONES if not (d / f"{s}_s2026.json").exists()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--solo", nargs="*", choices=[p[0] for p in PASOS], help="correr solo estos pasos")
    ap.add_argument("--recalibrar", action="store_true", help="correr las calibraciones aunque ya existan soluciones")
    ap.add_argument("--lista", action="store_true", help="mostrar los pasos y salir")
    args = ap.parse_args(argv)
    if args.lista:
        for n, c, q, h in PASOS:
            print(f"{n:14s} hipótesis {h:22s} {q}")
        return 0
    estado = []
    for nombre, cmd, que, hip in PASOS:
        if args.solo and nombre not in args.solo:
            continue
        if nombre == "calibraciones" and not args.recalibrar and not faltan_soluciones():
            estado.append((nombre, "YA HECHO", "existen las 8 soluciones; use --recalibrar para repetirlas"))
            continue
        print(f"\n=== {nombre}: {que}", flush=True)
        t0 = time.time()
        r = subprocess.run([PY, *cmd], cwd=RAIZ)
        dt = f"{time.time() - t0:.0f} s"
        if r.returncode == 0:
            estado.append((nombre, "OK", dt))
        elif r.returncode == 2:
            estado.append((nombre, "PENDIENTE", f"falta la hipótesis {hip} con commit (o un commit previo)"))
        else:
            estado.append((nombre, "ERROR", f"código {r.returncode}; revise la salida de arriba"))
    print("\nResumen")
    for n, e, d in estado:
        print(f"  {n:14s} {e:10s} {d}")
    return 1 if any(e == "ERROR" for _, e, _ in estado) else 0


if __name__ == "__main__":
    sys.exit(main())
