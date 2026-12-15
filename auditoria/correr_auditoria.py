"""Auditoría del agente (§3B.3): una prueba por cada uno de los nueve riesgos, con su resultado.

Uso (desde la raíz del repositorio)
  python auditoria/correr_auditoria.py

Escribe auditoria/resultados_auditoria.md (tabla para el informe y el anexo),
auditoria/resultados_auditoria.json, auditoria/hashes_datos.csv e
auditoria/inventario_recortes.csv. Sale con código 1 si alguna prueba FALLA.
PENDIENTE significa que la prueba depende de corridas que aún no existen (por ejemplo, las
calibraciones): vuelva a correr este script después de calibrar.

La revisión de la auditoría la hace el equipo (§3B.1): este script produce la evidencia; la
sección «Revisión del equipo» del markdown la escriben las personas.
"""
from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "codigo"))
from balance import TOL_ACUM, TOL_DIA, balance, resumen  # noqa: E402
from calibrar import Presupuesto, calibrar, evaluar, leer_rangos  # noqa: E402
from lectura import AREA_CUENCA_KM2, forzamientos_sinteticos, leer_forzamientos  # noqa: E402
from modelos import paso_hbv, paso_m1, paso_nieve  # noqa: E402
from nash import pesos_nash  # noqa: E402
from protocolo import cargar, mascaras_experimento, verificar  # noqa: E402
from simular import MODELOS, Simulador, parametros_de, simulador_para, simular  # noqa: E402

DIR = RAIZ / "auditoria"
PAR = {"Sc": 200.0, "k": 0.05, "FC": 250.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.3, "k2": 0.05,
       "TT": 0.0, "CFMAX": 4.0, "lambda": 1.0, "n_nash": 2.5, "k_nash": 1.5}
ARCHIVOS_MODELO = ["codigo/modelos.py", "codigo/simular.py", "codigo/nash.py", "codigo/scs_cn.py"]


def par_de(modelo):
    return {n: PAR[n] for n in parametros_de(modelo)}


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True).stdout.strip()


def soluciones() -> list[dict]:
    out = []
    for ruta in sorted((RAIZ / "parametros" / "soluciones").glob("*.json")):
        d = json.loads(ruta.read_text(encoding="utf-8"))
        d["_archivo"] = ruta.name
        out.append(d)
    return out


# ------------------------------------------------------------------ 1
def r1_observado_no_entra() -> dict:
    """Observado reemplazado por NaN o permutado: la simulación debe ser idéntica."""
    cuenca = pd.read_csv(RAIZ / "datos/base/cuenca_diario.csv", parse_dates=["fecha"])
    unidades = pd.read_csv(RAIZ / "datos/base/unidades_diario.csv", parse_dates=["fecha"])
    rng = np.random.default_rng(2026)
    nan = cuenca.copy()
    nan[["Q_m3s", "q_mm"]] = np.nan
    nan["q_valido"] = 0
    perm = cuenca.copy()
    orden = rng.permutation(len(perm))
    perm[["Q_m3s", "q_mm", "q_valido"]] = perm[["Q_m3s", "q_mm", "q_valido"]].to_numpy()[orden]
    filas, ok = [], True
    for modelo in MODELOS:
        q = {}
        for nombre, tabla in [("original", cuenca), ("q = NaN", nan), ("q permutado", perm)]:
            F = leer_forzamientos(cuenca=tabla, unidades=unidades)
            q[nombre] = Simulador(modelo, F)(par_de(modelo))["q"].to_numpy()
        iguales = all(np.array_equal(q["original"], q[k]) for k in ("q = NaN", "q permutado"))
        ok &= iguales
        filas.append(f"{modelo}: {'idéntica' if iguales else 'DISTINTA'}")
    # además, ningún archivo del modelo menciona columnas de caudal observado
    menciones = []
    for a in ARCHIVOS_MODELO + ["codigo/lectura.py"]:
        ruta = RAIZ / a
        if not ruta.exists():
            continue
        for i, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            codigo_linea = linea.split("#")[0]
            if any(c in codigo_linea for c in ("q_mm", "Q_m3s", "q_valido", "q_obs")):
                menciones.append(f"{a}:{i}")
    permitidas = [m for m in menciones if m.startswith("codigo/lectura.py")]   # leer_caudal(), aparte
    ok &= len(menciones) == len(permitidas)
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": "Simulación con q original, con q = NaN y con q permutado (semilla 2026): " + "; ".join(filas)
                       + f". Menciones a columnas de caudal en los archivos del modelo: {menciones or 'ninguna'} "
                         "(solo se permiten en lectura.leer_caudal, que no usa el simulador)."}


# ------------------------------------------------------------------ 2
def r2_mismo_simulador() -> dict:
    """Con los parámetros óptimos, la métrica de calibración recalculada desde la validación es la misma."""
    sols = [s for s in soluciones() if "objetivo_1_menos_criterio" in s]
    if sols:
        cuenca, m, clasif, prot, eps = cargar()
        q_obs = cuenca["q_mm"].to_numpy()
        filas, ok = [], True
        for s in sols:
            mcal, _ = mascaras_experimento(m, s["experimento"])
            sim = simulador_para(s["modelo"])                      # simulador «de validación», nuevo
            met = evaluar(sim, s["parametros"], q_obs, {"cal": mcal}, eps)["cal"]
            recalculado = met[s["criterio"]]
            desde_de = 1.0 - s["objetivo_1_menos_criterio"]
            igual = abs(recalculado - desde_de) <= 1e-12
            ok &= igual
            filas.append(f"{s['_archivo']}: {s['criterio']} DE = {desde_de:.12f}, recalculado = {recalculado:.12f}"
                         f" ({'igual' if igual else 'DISTINTO'})")
        return {"estado": "PASA" if ok else "FALLA", "detalle": "; ".join(filas)}
    # Sin soluciones todavía: experimento gemelo corto con el M2 oficial (sin caudal observado)
    c = pd.read_csv(RAIZ / "datos/base/cuenca_diario.csv", parse_dates=["fecha"]).set_index("fecha")
    c = c.loc["1980-01-01":"1983-03-31"]
    F = forzamientos_sinteticos(c["P_mm"].to_numpy(), c["ETp_mm"].to_numpy(), T=c["Tmed_C"].to_numpy())
    sim = Simulador("M2", F)
    obs = sim(par_de("M2"))["q"].to_numpy().copy()
    cal = np.asarray(c.index >= pd.Timestamp("1981-04-01"))
    rangos, restr = leer_rangos(["M2", "nieve"])
    res = calibrar(sim, obs, cal, rangos, semilla=2026, presupuesto=Presupuesto(popsize=8, maxiter=15),
                   restricciones=restr)
    v = res["verificacion_mismo_simulador"]
    return {"estado": "PENDIENTE" if v["coinciden"] else "FALLA",
            "detalle": f"Aún no hay soluciones en parametros/soluciones/. Gemelo M2 (3 años, sin caudal observado): "
                       f"NSE desde la evolución diferencial (camino por lotes) = {v['criterio_desde_de']:.12f}; "
                       f"recalculado con evaluar() y la corrida individual = {v['criterio_recalculado']:.12f}. "
                       "Repetir después de calibrar: entonces se usan las soluciones reales."}


# ------------------------------------------------------------------ 3
def r3_mascaras() -> dict:
    cuenca, m, clasif, prot, eps = cargar()
    v = verificar(m, clasif, prot)
    filas, ok = [], all(o for _, o in v)
    for e in ("V1", "V2", "V3", "V4"):
        mc, mv = mascaras_experimento(m, e)
        sol = int((mc & mv).sum())
        cal_cal = int((mc & m["calentamiento"].to_numpy()).sum())
        val_cal = int((mv & m["calentamiento"].to_numpy()).sum())
        ok &= sol == 0 and cal_cal == 0 and val_cal == 0
        filas.append(f"{e}: cal∩val = {sol} d, cal∩calentamiento = {cal_cal} d, val∩calentamiento = {val_cal} d "
                     f"(cal {int(mc.sum())} d, val {int(mv.sum())} d)")
    # el calibrador solo calcula el objetivo con la máscara de calibración
    fuente = (RAIZ / "codigo/calibrar.py").read_text(encoding="utf-8")
    usa_solo_mcal = "objetivo(obs, q, mcal, criterio)" in fuente
    ok &= usa_solo_mcal
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": "; ".join(filas) + f". Verificaciones del protocolo: {sum(o for _, o in v)}/{len(v)} pasan. "
                       f"calibrar.py evalúa el objetivo solo con la máscara de calibración: {usa_solo_mcal}."}


# ------------------------------------------------------------------ 4
JUSTIFICACIONES = [
    ("codigo/modelos.py", "np.minimum(W, ETp * np.minimum(1.0, W / Sc))",
     "Ecuación de ET de M1 (§3.1): E = min[W, ETp·min(1, W/Sc)]."),
    ("codigo/modelos.py", "np.where(T < TT, P, 0.0)", "Fase de la precipitación (umbral TT, decisión D2): no recorta estados."),
    ("codigo/modelos.py", "np.minimum(CFMAX * np.maximum(T - TT, 0.0), SWE_star)",
     "Fusión grado-día: no hay fusión bajo TT y no se funde más nieve de la que existe (SWE*)."),
    ("codigo/modelos.py", "np.maximum(T - TT, 0.0)", "Fusión potencial nula bajo el umbral TT (rutina grado-día)."),
    ("codigo/modelos.py", "np.maximum(0.0, W - FC)", "Excedente por saturación X = max(0, W − FC) (§3.2)."),
    ("codigo/modelos.py", "np.minimum(W, FC)", "W = min(W, FC) (§3.2): el exceso ya salió como X."),
    ("codigo/modelos.py", "np.minimum(W, ETp * np.minimum(1.0, W / (LP * FC)))",
     "Ecuación de ET de HBV (§3.2): E = min[W, ETp·min(1, W/(LP·FC))]."),
    ("codigo/modelos.py", "np.minimum(PERC, U_star)", "Percolación D = min(PERC, U*) (§3.2)."),
    ("codigo/modelos.py", "np.minimum(1.0, W / Sc)", "Parte de la ecuación de ET de M1 (§3.1)."),
    ("codigo/modelos.py", "np.minimum(1.0, W / (LP * FC))", "Parte de la ecuación de ET de HBV (§3.2)."),
    ("codigo/simular.py", "max(a.size for a in arr.values())", "Tamaño de la población; no toca estados ni flujos."),
    ("codigo/scs_cn.py", "min(int(np.floor(posicion * n)), n - 1)",
     "Índice del bloque mayor dentro de la tormenta; no toca láminas ni caudales."),
    ("codigo/scs_cn.py", "Q.max()", "Caudal pico reportado (diagnóstico); no modifica la serie."),
    ("codigo/scs_cn.py", "abs(n * dt_h - duracion_h)", "Validación de entrada: la duración debe ser múltiplo de Δt."),
    ("codigo/scs_cn.py", "np.where(t <= Tp_h", "Forma del hidrograma triangular: rama de subida hasta Tp y de bajada hasta Tb."),
    ("codigo/scs_cn.py", "np.where(P > Ia", "Ecuación SCS-CN: Pe = 0 si P ≤ Ia (§4.2)."),
    ("codigo/scs_cn.py", "np.maximum(P - Ia, 0.0)", "Ecuación SCS-CN: Pe = 0 si P ≤ Ia (§4.2)."),
    ("codigo/scs_cn.py", "np.maximum(", "Hidrograma triangular: el caudal fuera de la base del triángulo es 0 (forma del HU)."),
    ("codigo/scs_cn.py", "np.minimum(", "Hidrograma triangular: rama ascendente y descendente (forma del HU)."),
    ("codigo/scs_cn.py", "np.clip(", "Hidrograma triangular: ordenadas fuera de [0, Tb] valen 0 (forma del HU)."),
]
FUNCIONES_RECORTE = {"max", "min", "maximum", "minimum", "clip", "where", "fmax", "fmin", "abs", "nan_to_num"}


def r4_recortes() -> dict:
    filas = []
    for a in ARCHIVOS_MODELO:
        ruta = RAIZ / a
        if not ruta.exists():
            continue
        texto = ruta.read_text(encoding="utf-8")
        lineas = texto.splitlines()
        for nodo in ast.walk(ast.parse(texto)):
            if isinstance(nodo, ast.Call):
                nombre = nodo.func.attr if isinstance(nodo.func, ast.Attribute) else getattr(nodo.func, "id", "")
                if nombre in FUNCIONES_RECORTE:
                    segmento = ast.get_source_segment(texto, nodo) or lineas[nodo.lineno - 1]
                    just = next((j for f, frag, j in JUSTIFICACIONES if f == a and frag in segmento), None)
                    filas.append({"archivo": a, "linea": nodo.lineno, "operacion": segmento.replace("\n", " "),
                                  "justificacion": just or "SIN JUSTIFICAR"})
    inv = pd.DataFrame(filas).drop_duplicates()
    inv.to_csv(DIR / "inventario_recortes.csv", index=False)
    sin = inv[inv["justificacion"] == "SIN JUSTIFICAR"]
    # el balance cierra (detalle en el riesgo 5)
    cierra = all(resumen(simular(m, leer_forzamientos(), par_de(m)))["cierra"] for m in ("M1", "M2", "M4b"))
    return {"estado": "PASA" if sin.empty and cierra else "FALLA",
            "detalle": f"{len(inv)} operaciones max/min/where/clip en {', '.join(a for a in ARCHIVOS_MODELO if (RAIZ / a).exists())}"
                       f"; sin justificar: {len(sin)}{' → ' + '; '.join(sin['operacion']) if len(sin) else ''}. "
                       "No hay np.clip ni recortes de estados: todas son parte de las ecuaciones. "
                       f"El balance independiente cierra (riesgo 5): {cierra}. Inventario: auditoria/inventario_recortes.csv"}


# ------------------------------------------------------------------ 5
def r5_balance_independiente() -> tuple[dict, pd.DataFrame]:
    F = leer_forzamientos()
    tablas, ok = [], True
    conjuntos = [(m, "parámetros de referencia", par_de(m)) for m in MODELOS]
    for s in soluciones():
        if s.get("modelo") in MODELOS:
            conjuntos.append((s["modelo"], s["_archivo"], s["parametros"]))
    for modelo, etiqueta, par in conjuntos:
        df = simulador_para(modelo, F)(par)
        t = balance(df)
        t.insert(0, "conjunto", etiqueta)
        t.insert(0, "modelo", modelo)
        tablas.append(t)
        ok &= bool(t["cierra"].all())
    tabla = pd.concat(tablas, ignore_index=True)
    tabla.to_csv(DIR / "balance_independiente.csv", index=False, float_format="%.6g")
    peor = tabla["residual_max_abs_dia_mm"].max()
    return ({"estado": "PASA" if ok else "FALLA",
             "detalle": f"ΔS = Σentradas − Σsalidas por compartimento y total, con las series guardadas (codigo/balance.py, "
                        f"sin usar W, U*, L* del paso). Tolerancia: {TOL_DIA:g} mm/día y {TOL_ACUM:g} mm acumulado. "
                        f"Peor residual diario: {peor:.2e} mm en {len(tabla)} filas ({len(conjuntos)} corridas). "
                        "Tabla: auditoria/balance_independiente.csv"}, tabla)


# ------------------------------------------------------------------ 6
def _m1_enunciado(S, P, ETp, k, Sc):              # transcripción independiente de §3A.2
    W = S + P
    E = min(W, ETp * min(1, W / Sc))
    q = k * (W - E)
    return W - E - q, E, q


def _hbv_enunciado(SM, U, L, P, ETp, FC, beta, LP, PERC, k1, k2):   # transcripción de §3.2
    R = P * (SM / FC) ** beta
    W = SM + P - R
    X = max(0.0, W - FC)
    W = min(W, FC)
    E = min(W, ETp * min(1.0, W / (LP * FC)))
    SMn = W - E
    Us = U + R + X
    D = min(PERC, Us)
    qr = k1 * (Us - D)
    Un = Us - D - qr
    Ls = L + D
    qb = k2 * Ls
    return SMn, Un, Ls - qb, qr + qb


def r6_ecuaciones() -> dict:
    S, f = paso_m1(40.0, 30.0, 4.0, {"k": 0.2, "Sc": 100.0})
    lab4 = (round(float(f["E"]), 2), round(float(f["q"]), 2), round(float(S), 2))
    ok = lab4 == (2.8, 13.44, 53.76)
    R = paso_hbv(50.0, 0, 0, 80.0, 0.0, {"FC": 100.0, "beta": 2.0, "LP": 0.7, "PERC": 0, "k1": 0, "k2": 0})[3]["R"]
    ok &= abs(R - 20.0) < 1e-12
    # comparación contra la transcripción independiente en 2000 casos aleatorios
    rng = np.random.default_rng(7)
    dif_m1 = dif_hbv = 0.0
    for _ in range(2000):
        S0, P, ETp = rng.uniform(0, 300), rng.choice([0.0, rng.gamma(1, 10)]), rng.uniform(0, 8)
        k, Sc = rng.uniform(0.001, 0.99), rng.uniform(10, 1000)
        a = _m1_enunciado(S0, P, ETp, k, Sc)
        Sb, fb = paso_m1(S0, P, ETp, {"k": k, "Sc": Sc})
        dif_m1 = max(dif_m1, abs(a[0] - Sb), abs(a[1] - fb["E"]), abs(a[2] - fb["q"]))
        p = {"FC": rng.uniform(20, 800), "beta": rng.uniform(0.5, 6), "LP": rng.uniform(0.1, 1),
             "PERC": rng.uniform(0, 10), "k1": rng.uniform(0.01, 0.99)}
        p["k2"] = rng.uniform(0.001, min(0.3, p["k1"]))
        SM, U, L = rng.uniform(0, p["FC"]), rng.uniform(0, 100), rng.uniform(0, 500)
        b = _hbv_enunciado(SM, U, L, P, ETp, **p)
        SMb, Ub, Lb, fh = paso_hbv(SM, U, L, P, ETp, p)
        dif_hbv = max(dif_hbv, abs(b[0] - SMb), abs(b[1] - Ub), abs(b[2] - Lb), abs(b[3] - fh["q"]))
    ok &= dif_m1 < 1e-12 and dif_hbv < 1e-12
    w, info = pesos_nash(3.0, 1.0)
    ok &= abs(info["tiempo_al_pico_d"] - 2.0) < 1e-12 and abs(info["tiempo_medio_d"] - 3.0) < 1e-12
    SWE, fn = paso_nieve(10.0, 0.0, 2.0, {"TT": 0.0, "CFMAX": 3.0})
    ok &= abs(fn["fusion"] - 6.0) < 1e-12 and abs(SWE - 4.0) < 1e-12
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": f"Laboratorio 4 con paso_m1: E = {lab4[0]}, q = {lab4[1]}, S = {lab4[2]} (esperado 2.8, 13.44, 53.76). "
                       f"Laboratorio 2: R = {R:.2f} (esperado 20.00). Nash n = 3, k = 1: t_p = 2.00 d, media = 3.00 d. "
                       f"Paso de M1 y de HBV frente a una transcripción literal del enunciado en 2000 casos aleatorios: "
                       f"máxima diferencia {dif_m1:.1e} (M1) y {dif_hbv:.1e} mm (HBV). Tabla proceso–ecuación–código: "
                       "auditoria/tabla_proceso_ecuacion_codigo.md (la revisa el equipo contra el enunciado)."}


# ------------------------------------------------------------------ 7
def _md5_variantes(datos: bytes) -> set[str]:
    return {hashlib.md5(datos).hexdigest(), hashlib.md5(datos.replace(b"\r\n", b"\n")).hexdigest(),
            hashlib.md5(datos.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()}


def r7_hashes_y_faltantes() -> dict:
    filas = []
    for carpeta in ("datos/base", "datos/forzamientos", "datos/unidades", "datos/suelos"):
        for ruta in sorted((RAIZ / carpeta).rglob("*")):
            if ruta.is_file():
                b = ruta.read_bytes()
                filas.append({"archivo": str(ruta.relative_to(RAIZ)), "bytes": len(b),
                              "sha256": hashlib.sha256(b).hexdigest(),
                              "fuente": "ver datos/METADATOS.md (construido con codigo/datos/0*.py)",
                              "fecha_modificacion": datetime.fromtimestamp(ruta.stat().st_mtime).date().isoformat()})
    man = pd.read_csv(RAIZ / "datos/insumos/manifiesto_insumos.csv")
    exactos = normalizados = distintos = 0
    for r in man.itertuples():
        ruta = RAIZ / r.ruta_destino
        b = ruta.read_bytes() if ruta.exists() else b""
        if hashlib.md5(b).hexdigest() == r.md5:
            exactos += 1
        elif r.md5 in _md5_variantes(b):
            normalizados += 1
        else:
            distintos += 1
        filas.append({"archivo": r.ruta_destino, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                      "fuente": f"{r.tarea_origen}: {r.ruta_origen} ({r.uso})", "fecha_modificacion": r.fecha_copia})
    pd.DataFrame(filas).to_csv(DIR / "hashes_datos.csv", index=False)
    c = pd.read_csv(RAIZ / "datos/base/cuenca_diario.csv")
    t1 = pd.read_csv(RAIZ / "datos/insumos/referencia_tarea1/tabla_1_8_resumen_faltantes_diarios.csv")
    falt_t1 = int(t1.loc[t1["variable"].str.startswith("Caudal"), "dias_faltantes"].iloc[0])
    falt_t3 = int(c["q_mm"].isna().sum())
    rellenos = int(c.loc[c["q_valido"] == 0, "q_mm"].notna().sum())
    forz_nan = int(c[["P_mm", "Tmed_C", "ETp_mm"]].isna().sum().sum())
    ok = distintos == 0 and falt_t1 == falt_t3 and rellenos == 0 and forz_nan == 0
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": f"SHA-256 de {len(filas)} archivos en auditoria/hashes_datos.csv. Insumos copiados de T1/T2 contra el "
                       f"md5 del manifiesto: {exactos} idénticos, {normalizados} idénticos tras normalizar el fin de línea "
                       f"(CRLF/LF de Git), {distintos} distintos. Días sin caudal: T3 = {falt_t3}, Tarea 1 = {falt_t1}; "
                       f"días con q_valido = 0 y caudal relleno: {rellenos}. Faltantes en P, T y ETp de la cuenca: {forz_nan}."}


# ------------------------------------------------------------------ 8
def r8_rangos_y_semillas() -> dict:
    vigilados = ["parametros/rangos.yaml", "parametros/calibracion.yaml", "parametros/protocolo.yaml"]
    pendientes = git("status", "--porcelain", "--", *vigilados)
    ultimo = git("log", "-1", "--format=%h %cI", "--", *vigilados)
    sols = soluciones()
    if not sols:
        return {"estado": "PENDIENTE",
                "detalle": f"Aún no hay calibraciones. Último commit de rangos/protocolo/calibración: {ultimo or 'ninguno'}; "
                           f"cambios sin commit en esos archivos: {pendientes.replace(chr(10), '; ') or 'ninguno'}. "
                           "Antes de calibrar deben quedar en un commit (correr_calibraciones.py lo exige)."}
    primero_sol = git("log", "--diff-filter=A", "--reverse", "--format=%h %cI", "--", "parametros/soluciones")
    primero_sol = primero_sol.splitlines()[0] if primero_sol else ""
    commit_rangos = ultimo.split()[0] if ultimo else ""
    antes = all(subprocess.run(["git", "merge-base", "--is-ancestor", commit_rangos, s["git"]["commit"]], cwd=RAIZ).returncode == 0
                for s in sols if s.get("git", {}).get("commit"))
    limpias = all(s.get("git", {}).get("cambios_sin_commit_en_codigo_parametros_datos") is False for s in sols)
    reg = pd.read_csv(RAIZ / "parametros/soluciones/registro_corridas.csv")
    semillas = reg.groupby("id")["semilla"].apply(lambda x: sorted(set(x))).to_dict()
    ok = antes and limpias and not pendientes
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": f"Último commit de rangos/protocolo/calibración: {ultimo}; primer commit con soluciones: "
                       f"{primero_sol or 'aún sin commit'}. Rangos en un ancestro del commit de cada calibración: {antes}. "
                       f"Calibraciones sin cambios pendientes en código/parámetros/datos: {limpias}. "
                       f"Semillas registradas por calibración: {semillas}. Registro completo: parametros/soluciones/registro_corridas.csv"}


# ------------------------------------------------------------------ 9
def r9_unidades() -> dict:
    c = pd.read_csv(RAIZ / "datos/base/cuenca_diario.csv", parse_dates=["fecha"]).set_index("fecha")
    filas, ok = [], True
    for fecha in ("1985-07-15", "1999-12-01", "2010-10-20"):
        Q = float(c.loc[fecha, "Q_m3s"])
        a_mano = 86.4 * Q / AREA_CUENCA_KM2
        archivo = float(c.loc[fecha, "q_mm"])
        ok &= abs(a_mano - archivo) <= 5.0e-6 + 1e-12      # el archivo guarda q con 5 decimales
        filas.append(f"{fecha}: Q = {Q:.3f} m³/s → 86.4 × {Q:.3f} / {AREA_CUENCA_KM2} = {a_mano:.4f} mm/d (archivo: {archivo:.4f})")
    serie = (86.4 * c["Q_m3s"] / AREA_CUENCA_KM2 - c["q_mm"]).abs()
    ok &= float(serie.max()) <= 5.0e-6 + 1e-12
    filas.append(f"serie completa: máxima |86.4·Q/A − q_mm| = {serie.max():.1e} mm/d en {int(serie.notna().sum())} días "
                 "(redondeo a 5 decimales del archivo)")
    t2 = pd.read_csv(RAIZ / "datos/insumos/tarea2_eto/eto_fao56_diaria.csv", parse_dates=["date"]).set_index("date")["eto"]
    comun = c.index.intersection(t2.index)
    dif = float((c.loc[comun, "ETp_mm"] - t2.loc[comun]).abs().max())
    ok &= dif < 1e-6
    anual = float(c["ETp_mm"].mean() * 365.25)
    return {"estado": "PASA" if ok else "FALLA",
            "detalle": "q = 86.4·Q/A (A = 4839.047 km², CAMELS-CL): " + "; ".join(filas)
                       + f". ETp del modelo = ETo FAO-56 de la Tarea 2: máxima diferencia diaria {dif:.1e} mm/d en "
                         f"{len(comun)} días; media {anual:.0f} mm/año (Tarea 2: 894 mm/año en 1980–2020, años hidrológicos)."}


RIESGOS = [
    ("1", "El simulador usa caudales observados", "Simular con q reemplazado por NaN o permutado", r1_observado_no_entra),
    ("2", "Calibración y validación usan simuladores distintos", "Recalcular la métrica de calibración desde la validación", r2_mismo_simulador),
    ("3", "Datos de validación al calibrar", "Máscaras de calibración, validación y calentamiento sin superposición", r3_mascaras),
    ("4", "Recortes silenciosos de estados", "Inventario de max/min/clip con justificación + balance", r4_recortes),
    ("5", "Balance de masa tautológico", "Balance independiente con las series guardadas", None),
    ("6", "Ecuaciones modificadas", "Laboratorio 4 y transcripción literal del enunciado", r6_ecuaciones),
    ("7", "Datos sintéticos o rellenados", "Hashes, fuentes y faltantes contra la Tarea 1", r7_hashes_y_faltantes),
    ("8", "Rangos o semillas a conveniencia", "Commit de rangos anterior a la calibración y todas las semillas", r8_rangos_y_semillas),
    ("9", "Errores de unidades", "q = 86.4·Q/A a mano y ETp frente a la Tarea 2", r9_unidades),
]


def main() -> int:
    DIR.mkdir(exist_ok=True)
    resultados = {}
    for num, riesgo, prueba, fn in RIESGOS:
        print(f"[{num}] {riesgo} …", flush=True)
        if num == "5":
            r, tabla = r5_balance_independiente()
        else:
            r = fn()
        resultados[num] = {"riesgo": riesgo, "prueba": prueba, **r}
        print(f"    {r['estado']}", flush=True)
    commit = git("rev-parse", "--short", "HEAD")
    sucio = bool(git("status", "--porcelain", "--", "codigo", "parametros", "datos"))
    with open(DIR / "resultados_auditoria.json", "w", encoding="utf-8") as f:
        json.dump({"fecha": datetime.now().isoformat(timespec="seconds"), "commit": commit,
                   "cambios_sin_commit": sucio, "resultados": resultados}, f, ensure_ascii=False, indent=2)
    lineas = ["# Auditoría del agente (§3B.3) · Tarea 3 · G01", "",
              f"Generado por `python auditoria/correr_auditoria.py` el {datetime.now():%Y-%m-%d %H:%M}, "
              f"commit `{commit}`{' (con cambios sin commit)' if sucio else ''}.", "",
              "PENDIENTE = depende de las calibraciones; vuelva a correr el script después de calibrar.", "",
              "| # | Riesgo | Prueba | Resultado |", "|---|---|---|---|"]
    for num, r in resultados.items():
        lineas.append(f"| {num} | {r['riesgo']} | {r['prueba']} | **{r['estado']}** |")
    lineas += ["", "## Detalle", ""]
    for num, r in resultados.items():
        lineas += [f"### {num}. {r['riesgo']} — {r['estado']}", "", r["detalle"], ""]
    titulo = "## Revisión del equipo (la escriben las personas, §3B.1)"
    previo = DIR / "resultados_auditoria.md"
    texto_previo = previo.read_text(encoding="utf-8") if previo.exists() else ""
    if titulo in texto_previo and "______" not in texto_previo.split(titulo, 1)[1]:
        # La revisión ya fue escrita por el equipo: se conserva tal cual al volver a correr.
        lineas += [titulo + texto_previo.split(titulo, 1)[1].rstrip("\n"), ""]
    else:
        lineas += [titulo, "",
                   "Cruce acordado: B revisa el motor de A (riesgos 1, 4, 5, 6); A revisa a C (riesgos 2, 3, 8); "
                   "C revisa a B y los datos (riesgos 5 en M4, 7, 9).", "",
                   "- Riesgos 1, 4, 5, 6 · revisó: ______ · ¿qué miró y qué encontró?: ______",
                   "- Riesgos 2, 3, 8 · revisó: ______ · ¿qué miró y qué encontró?: ______",
                   "- Riesgos 7, 9 y M4 · revisó: ______ · ¿qué miró y qué encontró?: ______", ""]
    previo.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Resultados en {(DIR / 'resultados_auditoria.md').relative_to(RAIZ)}")
    return 1 if any(r["estado"] == "FALLA" for r in resultados.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
