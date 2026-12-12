"""Hoja para el seguimiento manual de dos días de HBV (§3A.5) y verificador contra el código.

El seguimiento lo hace el EQUIPO, a mano (calculadora u hoja de cálculo propia). Este script solo:
  1. elige dos días consecutivos con una regla fija (uno con entrada líquida y el siguiente seco),
  2. escribe la hoja con las entradas, los parámetros y los estados iniciales (sin las respuestas),
  3. después, compara los valores que el equipo calculó con los del código.

Regla de selección (fijada antes de ver resultados): en el bloque A, el primer día d con P de la
cuenca ≥ 10 mm, entrada líquida al suelo ≥ 5 mm y P(d+1) < 0.5 mm.
Parámetros: la solución V1_M2 si existe; si no, un conjunto ilustrativo fijo (queda anotado).

Uso:
  python auditoria/seguimiento_hbv.py                 # escribe auditoria/seguimiento_hbv/hoja.md y a_mano.csv
  python auditoria/seguimiento_hbv.py --verificar     # compara a_mano.csv (lleno) con el código
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "codigo"))
from lectura import leer_forzamientos  # noqa: E402
from simular import simulador_para  # noqa: E402

DIR = RAIZ / "auditoria" / "seguimiento_hbv"
ILUSTRATIVOS = {"FC": 250.0, "beta": 2.0, "LP": 0.7, "PERC": 2.0, "k1": 0.2, "k2": 0.02, "TT": 0.0, "CFMAX": 4.0}
TOL = 0.01   # mm: redondeo de un cálculo a mano
POR_BANDA = ["nevada", "lluvia", "SWE_estrella", "fusion", "SWE", "entrada_liquida"]
SUELO = ["P_suelo", "R", "W_antes_de_X", "X", "W", "E", "SM", "U_estrella", "D", "q_r", "U", "L_estrella", "q_b", "L", "q"]


def parametros() -> tuple[dict, str]:
    ruta = RAIZ / "parametros" / "soluciones" / "V1_M2_s2026.json"
    if ruta.exists():
        return json.loads(ruta.read_text(encoding="utf-8"))["parametros"], ruta.name
    return dict(ILUSTRATIVOS), "conjunto ilustrativo (todavía no existe V1_M2)"


def elegir_dias(df: pd.DataFrame) -> pd.Timestamp:
    A = df.loc["1981-04-01":"2000-03-31"]
    P, ent = A["P"].to_numpy(), A["entrada_liquida"].to_numpy()
    for i in range(1, len(A) - 1):
        if P[i] >= 10.0 and ent[i] >= 5.0 and P[i + 1] < 0.5:
            return A.index[i]
    raise SystemExit("Ningún par de días cumple la regla")


def valores_del_codigo(df: pd.DataFrame, d: pd.Timestamp, par: dict, n_u: int) -> pd.DataFrame:
    filas = {}
    for k, dia in enumerate([d, d + pd.Timedelta(days=1)], start=1):
        hoy, ayer = df.loc[dia], df.loc[dia - pd.Timedelta(days=1)]
        v = {}
        for i in range(1, n_u + 1):
            v[f"nevada_U{i}"] = hoy[f"nevada_U{i}"]
            v[f"lluvia_U{i}"] = hoy[f"lluvia_U{i}"]
            v[f"SWE_estrella_U{i}"] = ayer[f"SWE_U{i}"] + hoy[f"nevada_U{i}"]
            v[f"fusion_U{i}"] = hoy[f"fusion_U{i}"]
            v[f"SWE_U{i}"] = hoy[f"SWE_U{i}"]
            v[f"entrada_liquida_U{i}"] = hoy[f"entrada_liquida_U{i}"]
        v["P_suelo"] = hoy["entrada_liquida"]
        v["R"] = hoy["R"]
        v["W_antes_de_X"] = ayer["SM"] + hoy["entrada_liquida"] - hoy["R"]
        v["X"] = hoy["X"]
        v["W"] = min(v["W_antes_de_X"], par["FC"])
        v["E"], v["SM"] = hoy["E"], hoy["SM"]
        v["U_estrella"] = ayer["U"] + hoy["R"] + hoy["X"]
        v["D"], v["q_r"], v["U"] = hoy["D"], hoy["q_r"], hoy["U"]
        v["L_estrella"] = ayer["L"] + hoy["D"]
        v["q_b"], v["L"], v["q"] = hoy["q_b"], hoy["L"], hoy["q"]
        filas[f"dia{k}"] = v
    return pd.DataFrame(filas)


def correr() -> tuple[pd.DataFrame, dict, str, object]:
    F = leer_forzamientos()
    par, origen = parametros()
    df = simulador_para("M2", F)(par)
    return df, par, origen, F


def escribir_hoja() -> None:
    df, par, origen, F = correr()
    d = elegir_dias(df)
    d2, d0 = d + pd.Timedelta(days=1), d - pd.Timedelta(days=1)
    DIR.mkdir(parents=True, exist_ok=True)
    i_d = df.index.get_loc(d)
    L = [f"# Seguimiento manual de dos días de HBV (M2) · {d.date()} (con agua) y {d2.date()} (seco)", "",
         "> La llena el EQUIPO a mano (§3A.5). Después: `python auditoria/seguimiento_hbv.py --verificar`.", "",
         f"Parámetros ({origen}):", "", "| " + " | ".join(par) + " |", "|" + "---|" * len(par),
         "| " + " | ".join(f"{v:.6g}" for v in par.values()) + " |", "",
         f"ETp del modelo = fETp·ETo con fETp = {par.get('fETp', 1.0)}. Pesos de área wᵢ = " +
         ", ".join(f"U{i + 1} {w:.5f}" for i, w in enumerate(F.w_u)) + ".", "",
         f"## Estados al final del {d0.date()} (iniciales del día 1)", "",
         "| SWE_U1 | SWE_U2 | SWE_U3 | SWE_U4 | SWE_U5 | SM | U | L |", "|---|---|---|---|---|---|---|---|",
         "| " + " | ".join(f"{df.loc[d0, f'SWE_U{i}']:.4f}" for i in range(1, F.n_unidades + 1)) +
         f" | {df.loc[d0, 'SM']:.4f} | {df.loc[d0, 'U']:.4f} | {df.loc[d0, 'L']:.4f} |", "",
         "## Forzantes", "", "| Día | " + " | ".join(f"P_U{i} (mm)" for i in range(1, 6)) + " | " +
         " | ".join(f"T_U{i} (°C)" for i in range(1, 6)) + " | ETp cuenca (mm) |", "|" + "---|" * 12]
    for k, dia in enumerate([d, d2]):
        t = i_d + k
        L.append(f"| {dia.date()} | " + " | ".join(f"{F.P_u[t, i]:.4f}" for i in range(F.n_unidades)) + " | " +
                 " | ".join(f"{F.T_u[t, i]:.4f}" for i in range(F.n_unidades)) + f" | {df.loc[dia, 'ETp']:.4f} |")
    L += ["", "## Orden de cálculo (el mismo de codigo/modelos.py)", "",
          "Por banda: nevada = P si T < TT (si no 0); lluvia = P − nevada; SWE* = SWE + nevada;",
          "fusión = min[CFMAX·max(T − TT, 0), SWE*]; SWE = SWE* − fusión; entrada líquida = lluvia + fusión.",
          "Cuenca: P_suelo = Σ wᵢ·entrada líquidaᵢ; R = P_suelo·(SM/FC)^β; W = SM + P_suelo − R; X = max(0, W − FC);",
          "W = min(W, FC); E = min[W, ETp·min(1, W/(LP·FC))]; SM = W − E; U* = U + R + X; D = min(PERC, U*);",
          "q_r = k1·(U* − D); U = U* − D − q_r; L* = L + D; q_b = k2·L*; L = L* − q_b; q = q_r + q_b.", "",
          "Anoten cada valor en `auditoria/seguimiento_hbv/a_mano.csv` (columnas dia1 y dia2) con 4 decimales.",
          "Comprueben además el balance de cada día: ΔSWE, ΔSM, ΔU y ΔL contra entradas y salidas."]
    (DIR / "hoja.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    plantilla = valores_del_codigo(df, d, par, F.n_unidades)
    pd.DataFrame({"variable": plantilla.index, "dia1": "", "dia2": ""}).to_csv(DIR / "a_mano.csv", index=False)
    (DIR / "dias.json").write_text(json.dumps({"dia1": str(d.date()), "dia2": str(d2.date()), "parametros": origen}),
                                   encoding="utf-8")
    print(f"Hoja en {(DIR / 'hoja.md').relative_to(RAIZ)}; días {d.date()} y {d2.date()}; parámetros: {origen}")


def verificar() -> int:
    dias = json.loads((DIR / "dias.json").read_text(encoding="utf-8"))
    df, par, origen, F = correr()
    if origen != dias["parametros"]:
        print(f"Atención: la hoja se hizo con «{dias['parametros']}» y ahora hay «{origen}». Regenere la hoja.")
        return 1
    codigo = valores_del_codigo(df, pd.Timestamp(dias["dia1"]), par, F.n_unidades)
    mano = pd.read_csv(DIR / "a_mano.csv").set_index("variable")
    filas = []
    for dia in ("dia1", "dia2"):
        for var in codigo.index:
            a = pd.to_numeric(mano.loc[var, dia], errors="coerce") if var in mano.index else np.nan
            c = float(codigo.loc[var, dia])
            filas.append({"dia": dia, "variable": var, "a_mano": a, "codigo": c, "diferencia": a - c,
                          "coincide": bool(np.isfinite(a) and abs(a - c) <= TOL)})
    t = pd.DataFrame(filas)
    t.to_csv(DIR / "comparacion.csv", index=False, float_format="%.6f")
    faltan = int(t["a_mano"].isna().sum())
    malos = t[t["a_mano"].notna() & ~t["coincide"]]
    print(f"{int(t['coincide'].sum())} de {len(t)} valores coinciden (tolerancia {TOL} mm); faltan {faltan}.")
    if len(malos):
        print(malos.round(4).to_string(index=False))
    return 0 if faltan == 0 and malos.empty else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--verificar", action="store_true")
    a = ap.parse_args()
    sys.exit(verificar() if a.verificar else escribir_hoja() or 0)
