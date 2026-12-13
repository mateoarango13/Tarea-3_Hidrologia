"""Genera las tablas del informe (informe/tablas/*.tex) y los anexos (informe/anexos/*.tex).

Todo sale de los archivos de resultados/, parametros/, hipotesis/ y auditoria/ que ya están en el
repositorio: este script NO simula ni recalcula nada, solo da formato. Así cada cifra del informe se
puede rastrear hasta su CSV. Vuelva a correrlo si cambia algún resultado.

Las tablas son solo números. La interpretación física, el contraste de cada predicción con su
resultado y las conclusiones las escribe el equipo en informe.tex (§3B.1).

Uso (desde la raíz del repositorio):  python informe/generar_tablas_y_anexos.py
Los anexos necesitan pandoc (convierte los .md a LaTeX); si no está, se avisa y se omiten.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "resultados"
TAB = RAIZ / "informe" / "tablas"
ANX = RAIZ / "informe" / "anexos"


# ----------------------------------------------------------------------------- utilidades
def num(x, d=2) -> str:
    """Número con d decimales, signo menos tipográfico y guion largo si falta."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)) or pd.isna(x):
        return "---"
    s = f"{float(x):.{d}f}"
    return s.replace("-", "$-$") if s.startswith("-") else s


def residuo(x) -> str:
    """Residual de balance: cota superior legible en lugar de «-0e+00»."""
    x = abs(float(x))
    return "$<10^{-9}$" if x < 1e-9 else f"{x:.1e}"


def tex(s) -> str:
    """Escapa texto para LaTeX."""
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")]:
        s = s.replace(a, b)
    return s


def tabla(nombre: str, titulo: str, etiqueta: str, columnas: list[str], filas: list[list[str]], alineacion: str,
          nota: str | None = None, tamano: str = "small", fuente: str | None = None) -> None:
    lineas = [f"% Generado por informe/generar_tablas_y_anexos.py a partir de {fuente or 'resultados/'}. No editar a mano.",
              r"\begin{table}[H]\centering", f"\\{tamano}", f"\\caption{{{titulo}}}\\label{{{etiqueta}}}",
              r"\setlength{\tabcolsep}{4pt}", f"\\begin{{tabular}}{{{alineacion}}}", r"\toprule",
              " & ".join(columnas) + r" \\", r"\midrule"]
    for f in filas:
        lineas.append(r"\midrule" if f == ["---regla---"] else " & ".join(f) + r" \\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    if nota:
        lineas.append(f"\\par\\smallskip\\parbox{{0.95\\linewidth}}{{\\footnotesize {nota}}}")
    lineas.append(r"\end{table}")
    (TAB / f"{nombre}.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def rangos() -> dict:
    r = yaml.safe_load((RAIZ / "parametros" / "rangos.yaml").read_text(encoding="utf-8"))
    out = {}
    for bloque in r.values():
        if isinstance(bloque, dict):
            out.update(bloque.get("parametros", {}))
    return out


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True).stdout.strip()


# ----------------------------------------------------------------------------- tablas
NOMBRE = {"V1_M1": "M1 · V1", "V1_M2": "M2 · V1", "V1_M2N": "M2N · V1 (Nash)", "V1_M4a": "M4a · V1",
          "V1_M4b": "M4b · V1", "V2_M2": "M2 · V2", "V3_M2": "M2 · V3", "V4_M2": "M2 · V4",
          "V1_M2_KGE": "M2 · V1 (KGE)"}
ORDEN = ["V1_M1", "V1_M2", "V1_M2N", "V1_M4a", "V1_M4b", "V2_M2", "V3_M2", "V4_M2", "V1_M2_KGE"]


def t_calibraciones():
    t = pd.read_csv(RES / "tabla_final" / "parametros_metricas.csv")
    t["o"] = t["id"].map({k: i for i, k in enumerate(ORDEN)})
    t = t.sort_values(["o", "semilla"])
    filas = []
    for _, r in t.iterrows():
        filas.append([tex(NOMBRE[r["id"]]), r["criterio"], str(int(r["semilla"])),
                      num(r["NSE_calibracion"], 3), num(r["NSE_validacion"], 3), num(r["KGE_validacion"], 3),
                      num(r["PBIAS_validacion"], 1), num(r["NSElog_validacion"], 3),
                      f"{int(r['generaciones'])}{'' if r['convergio'] else '*'}", num(r["segundos"], 0)])
    tabla("calibraciones", "Métricas de las calibraciones de referencia (V1: A$\\to$B; V2: B$\\to$A; V3: húmedos$\\to$secos; "
          "V4: secos$\\to$húmedos).", "tab:calibraciones",
          ["Configuración", "Criterio", "Semilla", "NSE cal.", "NSE val.", "KGE val.", "PBIAS val. (\\%)", "NSE$_{\\log}$ val.",
           "Gen.", "s"], filas, "lllrrrrrrr",
          nota="PBIAS $>0$: sobreestimación. NSE$_{\\log}$ con $\\varepsilon = 0.01\\,\\bar q = 0.0197$ mm/d. "
               "Gen.: generaciones de la evolución diferencial; * = llegó al máximo de 150 sin cumplir la tolerancia. "
               "Fuente: \\texttt{resultados/tabla\\_final/parametros\\_metricas.csv}.",
          fuente="resultados/tabla_final/parametros_metricas.csv")


def t_parametros():
    t = pd.read_csv(RES / "tabla_final" / "parametros_metricas.csv")
    t["o"] = t["id"].map({k: i for i, k in enumerate(ORDEN)})
    t = t.sort_values(["o", "semilla"])
    lim = rangos()
    cols = [("Sc", "$S_c$", 0), ("k", "$k$", 4), ("FC", "FC", 0), ("beta", "$\\beta$", 2), ("LP", "LP", 3),
            ("PERC", "PERC", 2), ("k1", "$k_1$", 3), ("k2", "$k_2$", 4), ("TT", "TT", 2), ("CFMAX", "CFMAX", 2),
            ("lambda", "$\\lambda$", 3), ("n_nash", "$n$", 2), ("k_nash", "$k_N$", 3)]
    filas = []
    for _, r in t.iterrows():
        fila = [tex(NOMBRE[r["id"]]) + ("" if r["semilla"] == 2026 else f" s{int(r['semilla'])}")]
        for c, _, d in cols:
            v = r.get(f"par_{c}", np.nan)
            s = num(v, d)
            if c in lim and pd.notna(v):
                lo, hi = lim[c]
                if min(abs(v - lo), abs(v - hi)) < 0.005 * (hi - lo):
                    s += "$^\\dagger$"
            fila.append(s)
        filas.append(fila)
    tabla("parametros", "Parámetros calibrados por configuración.", "tab:parametros",
          ["Config."] + [c[1] for c in cols], filas, "l" + "r" * len(cols),
          nota="$^\\dagger$: a menos del 0.5\\,\\% del ancho del rango de un borde de \\texttt{parametros/rangos.yaml} "
               "(fijado antes de calibrar). Unidades: $S_c$, FC en mm; PERC en mm/d; $k$, $k_1$, $k_2$ en d$^{-1}$; "
               "TT en °C; CFMAX en mm/(°C·d); $k_N$ en d. En M2N el HBV es el de M2 · V1 y solo se calibran $n$ y $k_N$.",
          tamano="scriptsize", fuente="resultados/tabla_final/parametros_metricas.csv")


def t_et():
    t = pd.read_csv(RES / "tabla_final" / "et_largo_plazo.csv")
    ref = [c for c in t.columns if c.startswith("ET[")]
    filas = [[r["modelo"], num(r["P_modelo_mm_anio"], 0), num(r["q_simulado_mm_anio"], 0), num(r["ET_simulada_mm_anio"], 0)]
             for _, r in t.iterrows()]
    r0 = t.iloc[0]
    nota = "Referencias (mm/año): " + "; ".join(f"{tex(c[3:-1])}: {num(r0[c], 0)}" for c in ref) + \
        ". Fuente: \\texttt{resultados/tabla\\_final/et\\_largo\\_plazo.csv}."
    tabla("et_largo_plazo", "ET real simulada de largo plazo (bloques A $\\cup$ B, mm/año) con los parámetros de V1.",
          "tab:et", ["Modelo", "P", "q simulado", "ET simulada"], filas, "lrrr", nota=nota,
          fuente="resultados/tabla_final/et_largo_plazo.csv")


def t_firmas():
    t = pd.read_csv(RES / "tabla_final" / "firmas_V1.csv")
    filas = []
    for _, r in t.iterrows():
        filas.append([tex(r["serie"]), num(r["q_medio_mm_d"]), num(r["Q5_mm_d"]), num(r["Q50_mm_d"]), num(r["Q95_mm_d"]),
                      num(r["coef_escorrentia"]), num(r["BFI_ladson"]), num(r.get("q_b_sobre_q_simulado"), 2),
                      num(r["q_max_anual_medio_mm_d"]), num(r["dia_mitad_caudal_medio"], 0),
                      num(r["recesion_abr-sep_tau_d"], 0), num(r["recesion_oct-mar_tau_d"], 0)])
    tabla("firmas", "Firmas hidrológicas del bloque B (validación de V1), observadas y simuladas.", "tab:firmas",
          ["Serie", "$\\bar q$", "Q5", "Q50", "Q95", "$C$", "BFI", "$q_b/q$", "$q_{\\max}$", "Día mitad", "$\\tau$ abr--sep",
           "$\\tau$ oct--mar"], filas, "lrrrrrrrrrrr",
          nota="Caudales en mm/d; Q5/Q50/Q95 por probabilidad de excedencia; $C = \\bar q/\\bar P$; BFI de Ladson aplicado "
               "a cada serie; $q_b/q$: fracción del caudal simulado que sale del reservorio lento (no es observable); "
               "$q_{\\max}$: máximo diario anual medio; día mitad: día del año hidrológico en que pasa la mitad del caudal; "
               "$\\tau$ (d) de la recesión ajustada. Fuente: \\texttt{resultados/tabla\\_final/firmas\\_V1.csv}.",
          tamano="scriptsize", fuente="resultados/tabla_final/firmas_V1.csv")


def t_calentamiento():
    m = pd.read_csv(RES / "calentamiento" / "calentamiento_muestra.csv")
    c = m[m["conjunto"].astype(str).str.startswith("calibrado")]
    s = pd.read_csv(RES / "calentamiento" / "calentamiento_resumen.csv")
    filas = []
    for (mo, cic), g in s.groupby(["modelo", "ciclos_previos"]):
        filas.append([mo, str(cic), num(100 * g["fraccion_lhs_suficiente"].iloc[0], 1), num(g["dif_q_fin_cal_p95_lhs"].iloc[0], 4)])
    tabla("calentamiento_lhs", "Suficiencia del calentamiento en el espacio de parámetros (muestra LHS): fracción de conjuntos "
          "con $|\\Delta q| < 0.01$ mm/d el 31-mar-1981 entre un arranque seco y uno húmedo.", "tab:calentamiento_lhs",
          ["Modelo", "Ciclos previos", "Suficientes (\\%)", "p95 de $|\\Delta q|$ (mm/d)"], filas, "lrrr",
          fuente="resultados/calentamiento/calentamiento_resumen.csv")
    filas = []
    for _, r in c.sort_values(["ciclos_previos", "modelo"]).iterrows():
        filas.append([tex(r["conjunto"].replace("calibrado ", "")), str(int(r["ciclos_previos"])),
                      f"{r['dif_q_fin_calentamiento_mm_d']:.1e}", num(r["dif_volumen_bloque_A_mm"], 3),
                      "sí" if r["suficiente"] else "no"])
    tabla("calentamiento_calibrados", "Calentamiento con los parámetros calibrados: diferencia entre arranque seco y húmedo.",
          "tab:calentamiento_cal", ["Solución", "Ciclos", "$|\\Delta q|$ 31-mar-1981 (mm/d)", "$|\\Delta V|$ en A (mm)", "Basta"],
          filas, "lrrrl", tamano="scriptsize", fuente="resultados/calentamiento/calentamiento_muestra.csv")


def t_episodios():
    t = pd.read_csv(RES / "analisis_profundo" / "balance_por_episodio.csv")
    ep = pd.read_csv(RES / "analisis_profundo" / "episodios.csv").set_index("episodio")
    nombres = {"B completo": "B completo", "creciente": "Creciente", "recesion": "Recesión", "transicion": "Transición"}
    for mo, g in t.groupby("modelo"):
        filas, previo = [], None
        for _, r in g.iterrows():
            if previo is not None and r["episodio"] != previo:
                filas.append(["---regla---"])
            e = r["episodio"]
            etiqueta = nombres.get(e, e) if e != previo else ""
            filas.append([etiqueta, tex(r["compartimento"]), num(r["S_inicial_mm"], 1), num(r["S_final_mm"], 1),
                          num(r["entradas_mm"], 1), num(r["salidas_mm"], 1), num(r["dS_mm"], 1),
                          residuo(r['residual_acumulado_mm'])])
            previo = e
        fechas = "; ".join(f"{nombres[k].lower()}: {ep.loc[k, 'desde']} a {ep.loc[k, 'hasta']}" for k in ep.index)
        tabla(f"episodios_{mo}", f"Balance por compartimento y por episodio de {mo} (V1), en mm de lámina sobre la cuenca.",
              f"tab:episodios_{mo}", ["Episodio", "Compartimento", "$S_{\\mathrm{ini}}$", "$S_{\\mathrm{fin}}$", "Entradas",
                                      "Salidas", "$\\Delta S$", "Residual"], filas, "llrrrrrr",
              nota=f"Episodios elegidos con reglas fijadas antes de simular ({fechas}). Residual = $\\Delta S - $(entradas $-$ salidas), "
                   "calculado con \\texttt{codigo/balance.py} a partir de las series guardadas. "
                   "Fuente: \\texttt{resultados/analisis\\_profundo/balance\\_por\\_episodio.csv}.",
              tamano="scriptsize", fuente="resultados/analisis_profundo/balance_por_episodio.csv")
    v = pd.read_csv(RES / "analisis_profundo" / "tiempos_de_vaciado.csv")
    filas = [[r["modelo"], num(r["k1"], 4), num(r["tau_U_d"], 1), num(r["k2"], 4), num(r["tau_L_d"], 1), num(r["FC_mm"], 0),
              num(r["SM_rel_medio_B"], 3), num(100 * r["fraccion_dias_B_SM_mayor_LP"], 1)] for _, r in v.iterrows()]
    tabla("tiempos_vaciado", "Tiempos de vaciado $\\tau = -1/\\ln(1-k)$ de U y L y estado medio del suelo en B.", "tab:tau",
          ["Modelo", "$k_1$", "$\\tau_U$ (d)", "$k_2$", "$\\tau_L$ (d)", "FC (mm)", "$\\overline{SM/FC}$", "Días $SM/FC>LP$ (\\%)"],
          filas, "lrrrrrrr", fuente="resultados/analisis_profundo/tiempos_de_vaciado.csv")


def t_comparaciones():
    t = pd.read_csv(RES / "comparaciones" / "comparaciones.csv")
    filas, previo = [], None
    for _, r in t.iterrows():
        if previo is not None and r["parte"] != previo:
            filas.append(["---regla---"])
        filas.append([tex(r["configuracion"]), "sí" if r["recalibrado"] else "no", num(r["NSE_A"], 3), num(r["NSE_B"], 3),
                      num(r["KGE_B"], 3), num(r["PBIAS_B"], 1), num(r["NSElog_B"], 3), num(r.get("segundos_calibracion"), 0),
                      residuo(r['balance_max_residual_mm'])])
        previo = r["parte"]
    tabla("comparaciones", "Comparación de configuraciones (§6.4): métricas en A (calibración) y B (validación), costo y balance.",
          "tab:comparaciones", ["Configuración", "Recal.", "NSE A", "NSE B", "KGE B", "PBIAS B", "NSE$_{\\log}$ B", "s", "Residual (mm)"],
          filas, "p{6.2cm}lrrrrrrr", tamano="scriptsize",
          nota="s: segundos de calibración. Residual: máximo residual diario del balance independiente. "
               "Fuente: \\texttt{resultados/comparaciones/comparaciones.csv}.", fuente="resultados/comparaciones/comparaciones.csv")
    u = pd.read_csv(RES / "comparaciones" / "aporte_unidades_M4b.csv")
    filas = [[r["unidad"], num(r["fraccion_area"], 3), num(r["q_medio_lamina_unidad_mm_d"], 2), num(r["fraccion_del_volumen_de_q"], 3),
              num(r["SWE_max_medio_anual_mm"], 0), num(r["fusion_media_mm_d"], 2), num(r["E_media_mm_d"], 2), num(r["FC_U_mm"], 0)]
             for _, r in u.iterrows()]
    tabla("aporte_unidades", "Aporte de cada unidad de elevación en M4b (bloque B).", "tab:aporte",
          ["Unidad", "Área", "$q_i$ (mm/d)", "Fracción de $q$", "SWE máx. (mm)", "Fusión (mm/d)", "ET (mm/d)", "FC$_i$ (mm)"],
          filas, "lrrrrrrr", fuente="resultados/comparaciones/aporte_unidades_M4b.csv")


def t_nash():
    t = pd.read_csv(RES / "nash" / "comparacion_con_sin_nash.csv")
    filas = [[tex(r["configuracion"]), num(r["n_nash"], 2), num(r["k_nash"], 3), num(r["tp_d"], 2), num(r["tm_d"], 2),
              num(r["NSE_A"], 3), num(r["NSE_B"], 3), num(r["KGE_B"], 3), num(r["NSElog_B"], 3), num(r["PBIAS_B"], 2),
              num(r["tp_mediano_eventos_B_d"], 1), num(r["tm_mediano_eventos_B_d"], 2)] for _, r in t.iterrows()]
    o = pd.read_csv(RES / "nash" / "eventos_bloque_B_observados.csv")
    tabla("nash", "M2 con y sin tránsito de Nash de $q_r$ (HBV fijo en M2 · V1).", "tab:nash",
          ["Configuración", "$n$", "$k$ (d)", "$t_p$ (d)", "$t_m$ (d)", "NSE A", "NSE B", "KGE B", "NSE$_{\\log}$ B", "PBIAS B",
           "$\\tilde t_p$ B", "$\\tilde t_m$ B"], filas, "lrrrrrrrrrrr", tamano="scriptsize",
          nota=f"$t_p = (n-1)k$ y $t_m = nk$ del hidrograma de Nash. $\\tilde t_p$ y $\\tilde t_m$: medianas (d) en las crecientes "
               f"aisladas de lluvia del bloque B simuladas con cada configuración; en las {len(o)} observadas son "
               f"{num(o['tp_d'].median(), 1)} y {num(o['tm_d'].median(), 2)} d. Fuente: \\texttt{{resultados/nash/}}.",
          fuente="resultados/nash/")


def t_sensibilidad():
    t = pd.read_csv(RES / "sensibilidad" / "sensibilidad.csv")
    filas = []
    for mo in ("M2", "M1"):
        g = t[(t["modelo"] == mo) & (t["factor"] != "base")]
        if filas:
            filas.append(["---regla---"])
        for _, r in g.iterrows():
            filas.append([mo, tex(r["factor"]), f"{int(r['cambio_pct']):+d}", num(r["dif_q_medio_mm_d_pct"], 1),
                          num(r["dif_Q5_mm_d_pct"], 1), num(r["dif_Q95_mm_d_pct"], 1), num(r["dif_ET_real_mm_d_pct"], 1),
                          num(r["dif_almacenamiento_medio_mm_pct"], 1), num(r.get("elasticidad_q"), 2)])
    tabla("sensibilidad", "Sensibilidad de M2 y M1 calibrados (V1), sin recalibrar: cambio relativo (\\%) respecto de la corrida base.",
          "tab:sensibilidad", ["Modelo", "Factor", "Cambio (\\%)", "$\\bar q$", "Q5", "Q95", "ET", "Almac.", "Elasticidad"], filas,
          "llrrrrrrr", tamano="scriptsize",
          nota="Perturbaciones permanentes con el calentamiento repetido. Elasticidad $= (\\Delta q/q)/(\\Delta X/X)$ del factor "
               "perturbado. Fuente: \\texttt{resultados/sensibilidad/sensibilidad.csv}.", fuente="resultados/sensibilidad/sensibilidad.csv")
    h = pd.read_csv(RES / "sensibilidad" / "humedad_antecedente.csv")
    filas = [[num(100 * r["SM_inicial_frac_FC"], 0), num(r["SM_inicial_mm"], 0), num(r["q_total_mm"], 1), num(r["q_pico_mm_d"], 2),
              num(r["R_total_mm"], 1), num(r["X_total_mm"], 1), num(r["E_total_mm"], 1), num(r["q_r_total_mm"], 1),
              num(r["q_b_total_mm"], 1)] for _, r in h.iterrows()]
    tabla("humedad_antecedente", "Humedad antecedente: el mismo evento con SM inicial de 10, 50 y 90\\,\\% de FC (M2 · V1).",
          "tab:humedad", ["SM$_0$ (\\% FC)", "SM$_0$ (mm)", "$q$ total", "$q$ pico (mm/d)", "$R$", "$X$", "$E$", "$q_r$", "$q_b$"],
          filas, "rrrrrrrrr", nota="Totales del evento en mm. Fuente: \\texttt{resultados/sensibilidad/humedad\\_antecedente.csv}.",
          fuente="resultados/sensibilidad/humedad_antecedente.csv")


def t_equifinalidad():
    r = pd.read_csv(RES / "equifinalidad" / "resumen.csv", index_col=0)["valor"]
    ruta = RES / "equifinalidad" / "aceptables_segun_delta.csv"
    if not ruta.exists():
        return
    d = pd.read_csv(ruta)
    filas = [[num(x["delta_NSE"], 2), num(x["umbral_NSE_A"], 3), str(int(x["n_aceptables"])), f"{100 * x['fraccion_de_validos']:.3f}"]
             for _, x in d.iterrows()]
    tabla("equifinalidad", "Equifinalidad de M2: conjuntos de la muestra LHS con NSE en A $\\ge$ NSE óptimo $-\\ \\delta$.",
          "tab:equifinalidad", ["$\\delta$", "Umbral NSE A", "Aceptables", "\\% de válidos"], filas, "rrrr",
          nota=f"Muestra por hipercubo latino de {int(float(r['n_muestra']))} conjuntos (semilla {int(float(r['semilla']))}) en los rangos "
               f"fijados antes de calibrar; {int(float(r['descartados_k2_mayor_k1']))} descartados por $k_2 \\ge k_1$ "
               f"({int(float(r['n_validos']))} válidos). NSE óptimo (M2 · V1) = {num(float(r['NSE_optimo_V1_M2']), 4)}; máximo NSE A "
               f"de la muestra = {num(d['NSE_A_maximo_muestra'].iloc[0], 4)}. El $\\delta$ del protocolo es "
               f"{num(float(r['delta_NSE']), 2)}; las demás filas solo describen la muestra. "
               "Fuente: \\texttt{resultados/equifinalidad/}.", fuente="resultados/equifinalidad/")


def t_tormentas():
    t = pd.read_csv(RES / "tormentas_scs" / "tormentas_scs.csv")
    filas, previo = [], None
    for _, r in t.iterrows():
        if previo is not None and r["tormenta"] != previo:
            filas.append(["---regla---"])
        filas.append([tex(r["tormenta"]) if r["tormenta"] != previo else "", r["condicion"], num(r["CN"], 1), num(r["S_mm"], 1),
                      num(r["Ia_mm"], 1), num(r["P_total_mm"], 1), num(r["Pe_total_mm"], 1), num(r["Pe_sobre_P"], 2),
                      num(r["Qp_m3s"], 2), num(r["t_pico_h"], 2), num(r["razon_volumen"], 3)])
        previo = r["tormenta"]
    s = pd.read_csv(RES / "tormentas_scs" / "sensibilidad_Qp_tc.csv")
    sens = "; ".join(f"$t_c$ = {num(x['tc_min'], 1)} min: $T_p$ = {num(x['Tp_h'], 2)} h, $Q_p$ = {num(x['Qp_m3s'], 1)}" for _, x in s.iterrows())
    tabla("tormentas", "Tormentas de diseño (IDF de la Tarea 2) con SCS-CN e hidrograma unitario triangular, por condición "
          "antecedente.", "tab:tormentas",
          ["Tormenta", "AMC", "CN", "$S$", "$I_a$", "$P$", "$P_e$", "$P_e/P$", "$Q_p$ (m$^3$/s)", "$t_{\\mathrm{pico}}$ (h)", "Vol. $Q/P_e$"],
          filas, "llrrrrrrrrr", tamano="scriptsize",
          nota=f"Láminas en mm. $T_p$ = {num(t['Tp_h'].iloc[0], 3)} h y $T_b$ = {num(t['Tb_h'].iloc[0], 3)} h. Sensibilidad de $Q_p$ "
               f"(m$^3$/s) a $t_c$ en T10\\_d1h\\_centrado, AMC II: {sens}. Fuente: \\texttt{{resultados/tormentas\\_scs/}}.",
          fuente="resultados/tormentas_scs/")


def t_suelos():
    a = pd.read_csv(RES / "suelos" / "almacenamiento_por_unidad.csv")
    filas = [[f"U{int(r['unidad'])}", num(r["AWC_FC100_mm"], 0), num(r["AWC_FC330_mm"], 0), num(r["almacenamiento_total_mm"], 0),
              num(r["agua_drenable_mm"], 0), num(r["agua_no_disponible_mm"], 0), num(r["Ks_media_geometrica_cm_d"], 1)]
             for _, r in a.iterrows()]
    tabla("suelos_unidades", "Almacenamiento del suelo de 0 a 1 m por unidad (van Genuchten con HiHydroSoil v2.0).",
          "tab:suelos", ["Unidad", "AWC$_{100}$", "AWC$_{330}$", "Total", "Drenable", "No disponible", "$K_s$ (cm/d)"], filas,
          "lrrrrrr", nota="Láminas en mm; AWC con capacidad de campo a 100 y a 330 cm de succión y punto de marchitez a 15\\,000 cm; "
                          "$K_s$: media geométrica de las capas. Fuente: \\texttt{resultados/suelos/almacenamiento\\_por\\_unidad.csv}.",
          fuente="resultados/suelos/almacenamiento_por_unidad.csv")
    d = pd.read_csv(RES / "suelos" / "darcy_acuifero_libre.csv")
    filas = [[tex(r["caso"]), f"{r['K_m_d']:.3g}", num(r["gradiente"], 4), f"{r['j_darcy_m_d']:.2e}", f"{r['v_poros_m_d']:.2e}",
              num(r["Q_l_s"], 3), num(r["dV_lamina_sobre_A_mm"], 1), num(r["dV_lamina_sobre_cuenca_mm"], 2)] for _, r in d.iterrows()]
    tabla("darcy", "Actividad 3: flujo saturado (Darcy) y cambio de almacenamiento de un acuífero libre.", "tab:darcy",
          ["Caso", "$K$ (m/d)", "$i$", "$j$ (m/d)", "$v$ (m/d)", "$Q$ (L/s)", "$\\Delta V/A_{\\mathrm{acuífero}}$ (mm)",
           "$\\Delta V/A_{\\mathrm{cuenca}}$ (mm)"], filas, "lrrrrrrr", tamano="scriptsize",
          fuente="resultados/suelos/darcy_acuifero_libre.csv")
    p = pd.read_csv(RES / "actividades_suelos" / "parametrizaciones_resumen.csv")
    cols = [("E_mm_anio", "$E$"), ("R_mm_anio", "$R$"), ("D_mm_anio", "$D$"), ("q_r_mm_anio", "$q_r$"), ("q_b_mm_anio", "$q_b$"),
            ("q_mm_anio", "$q$"), ("q_b_sobre_q", "$q_b/q$"), ("SM_medio_mm", "$\\overline{SM}$"), ("U_medio_mm", "$\\bar U$"),
            ("L_medio_mm", "$\\bar L$")]
    filas = []
    for _, r in p.iterrows():
        if r.iloc[0] == "efecto FC":
            filas.append(["---regla---"])
        filas.append([tex(r.iloc[0])] + [num(r[c], 2 if c == "q_b_sobre_q" else 1) for c, _ in cols])
    tabla("parametrizaciones", "Actividad 4: dos parametrizaciones de HBV (P1 franco arenoso local, P2 arcilla hipotética) y "
          "perturbaciones individuales de FC y PERC.", "tab:parametrizaciones", ["Corrida"] + [c[1] for c in cols], filas,
          "l" + "r" * len(cols), tamano="scriptsize",
          nota="Flujos en mm/año y almacenamientos medios en mm, con la misma lluvia, ETp y $SM/FC$ inicial. "
               "Fuente: \\texttt{resultados/actividades\\_suelos/parametrizaciones\\_resumen.csv}.",
          fuente="resultados/actividades_suelos/parametrizaciones_resumen.csv")
    x = pd.read_csv(RES / "actividades_suelos" / "exceso_infiltracion_saturacion.csv")
    filas = [[f"U{int(r['unidad'])}", num(r["entrada_liquida_max_mm_d"], 1), num(r["p99_9_mm_d"], 1), num(r["Ks_superficial_local_mm_d"], 0),
              str(int(r["dias_sobre_Ks_local"])), num(r["Ks_arcilla_hipotetica_mm_d"], 0), str(int(r["dias_sobre_Ks_arcilla"]))]
             for _, r in x.iterrows()]
    tabla("excesos", "Actividad 6: días en que la entrada líquida diaria supera la $K_s$ superficial (1980--2020).", "tab:excesos",
          ["Unidad", "Máx. (mm/d)", "p99.9 (mm/d)", "$K_s$ local (mm/d)", "Días $>K_s$", "$K_s$ arcilla (mm/d)", "Días $>K_s$"],
          filas, "lrrrrrr", nota="Una comparación diaria no resuelve intensidades subdiarias. "
                                 "Fuente: \\texttt{resultados/actividades\\_suelos/exceso\\_infiltracion\\_saturacion.csv}.",
          fuente="resultados/actividades_suelos/exceso_infiltracion_saturacion.csv")


def t_auditoria():
    d = json.loads((RAIZ / "auditoria" / "resultados_auditoria.json").read_text(encoding="utf-8"))
    filas = []
    res = d["resultados"]
    pares = sorted(res.items(), key=lambda kv: int(kv[0])) if isinstance(res, dict) else list(enumerate(res, 1))
    for i, r in pares:
        filas.append([str(i), tex(r.get("riesgo", "")), tex(r.get("prueba", "")), f"\\textbf{{{tex(r.get('estado', ''))}}}"])
    tabla("auditoria", f"Auditoría del agente (§3B.3): nueve riesgos y su prueba (commit {d.get('commit', '')}).", "tab:auditoria",
          ["\\#", "Riesgo", "Prueba", "Resultado"], filas, "rp{4.6cm}p{7.2cm}l", tamano="scriptsize",
          fuente="auditoria/resultados_auditoria.json")


HIP = [("C1_calibracion_V1-V4.md", "Calibraciones V1--V4 y KGE", "parametros/soluciones/V1_M1_s2026.json"),
       ("C2_sensibilidad_equifinalidad.md", "Sensibilidad y equifinalidad", "resultados/sensibilidad/sensibilidad.csv"),
       ("A1_transito_nash.md", "Nash con y sin tránsito", "resultados/nash/comparacion_con_sin_nash.csv"),
       ("A2_comparacion_M1_M2.md", "Comparación M1--M2", "resultados/comparaciones/comparaciones.csv"),
       ("A3_tormentas_scs.md", "Tormentas SCS-CN", "resultados/tormentas_scs/tormentas_scs.csv"),
       ("A4_analisis_profundo_M2.md", "Análisis profundo de M2", "resultados/analisis_profundo/balance_por_episodio.csv"),
       ("B1_comparacion_M2_M4a_M4b.md", "Comparación M2--M4a--M4b", "resultados/comparaciones/aporte_unidades_M4b.csv"),
       ("B2_analisis_profundo_M4b.md", "Análisis profundo de M4b", "figuras/analisis_profundo/M4b_unidades_bloque_B.png"),
       ("B3_actividades_suelos.md", "Actividades 2, 4 y 6 de suelos", "resultados/actividades_suelos/parametrizaciones_resumen.csv")]


def primer_commit(ruta: str) -> tuple[str, str]:
    out = git("log", "--no-renames", "--diff-filter=A", "--format=%h %ad", "--date=format:%H:%M", "--", ruta).splitlines()
    return tuple(out[-1].split(" ", 1)) if out else ("---", "---")


def t_orden_hipotesis():
    filas = []
    for archivo, exp, resultado in HIP:
        h, fh = primer_commit(f"hipotesis/{archivo}")
        r, fr = primer_commit(resultado)
        autor = ""
        texto = (RAIZ / "hipotesis" / archivo).read_text(encoding="utf-8")
        for linea in texto.splitlines():
            if "Escrita por:" in linea:
                autor = linea.split("Escrita por:**")[-1].split("**")[0].strip()
                break
        filas.append([tex(archivo.split("_")[0]), tex(exp), tex(autor), f"\\texttt{{{h}}} {fh}", f"\\texttt{{{r}}} {fr}"])
    tabla("orden_hipotesis", "Orden en el historial de Git: commit de cada hipótesis y primer commit de sus resultados (§3B.2).",
          "tab:orden_hipotesis", ["Hip.", "Experimento", "Autor", "Commit de la hipótesis", "Primer commit de resultados"], filas,
          "lllll", tamano="scriptsize",
          nota="Hora local (UTC$-5$) del 12-dic-2026. Las calibraciones V1 de M2, M4a y M4b quedaron en \\texttt{13ade25} "
               "(21:58) y el análisis profundo de M2 en \\texttt{1d4dff4} (21:59), antes del commit de B1 y B2 (22:07).",
          fuente="git log")


# ----------------------------------------------------------------------------- anexos
def anexos():
    pandoc = shutil.which("pandoc")
    if not pandoc:
        print("pandoc no está instalado: se omiten los anexos (las tablas sí se generaron).")
        return
    ANX.mkdir(parents=True, exist_ok=True)
    md = [(f"hipotesis/{a}", f"hipotesis_{a.split('_')[0]}") for a, _, _ in HIP]
    md += [("auditoria/resultados_auditoria.md", "auditoria"), ("auditoria/tabla_proceso_ecuacion_codigo.md", "tabla_proceso"),
           ("auditoria/seguimiento_hbv/hoja.md", "seguimiento_hbv")]
    for ruta, nombre in md:
        texto = (RAIZ / ruta).read_text(encoding="utf-8")
        lineas = texto.splitlines()
        if lineas and lineas[0].startswith("# "):      # el título lo pone informe.tex
            texto = "\n".join(lineas[1:])
        r = subprocess.run([pandoc, "-f", "markdown+tex_math_dollars-auto_identifiers", "-t", "latex", "--wrap=preserve",
                            "--shift-heading-level-by=1"], input=texto, capture_output=True, text=True, check=True)
        cuerpo = r.stdout.replace("\\begin{longtable}[]", "\\begin{longtable}[l]")
        cuerpo = re.sub(r"\\texttt\{([^{}]*)\}", lambda m: "\\texttt{" + m.group(1).replace("/", "/\\allowbreak{}") + "}", cuerpo)
        (ANX / f"{nombre}.tex").write_text(f"% Generado desde {ruta} con pandoc. No editar a mano.\n" + cuerpo, encoding="utf-8")
    # Seguimiento manual: tabla a mano frente al código.
    c = pd.read_csv(RAIZ / "auditoria" / "seguimiento_hbv" / "comparacion.csv")
    filas = [[tex(r["dia"]), tex(r["variable"]), num(r["a_mano"], 4), num(r["codigo"], 4), "sí" if r["coincide"] else "no"]
             for _, r in c.iterrows()]
    cuerpo = ["% Generado por informe/generar_tablas_y_anexos.py desde auditoria/seguimiento_hbv/comparacion.csv.",
              r"{\scriptsize\setlength{\tabcolsep}{4pt}\begin{longtable}{llrrl}",
              r"\caption{Seguimiento manual de dos días de HBV frente al código (tolerancia 0.01 mm).}\\", r"\toprule",
              r"Día & Variable & A mano & Código & Coincide \\ \midrule \endhead"]
    cuerpo += [" & ".join(f) + r" \\" for f in filas]
    cuerpo += [r"\bottomrule\end{longtable}}"]
    (ANX / "seguimiento_comparacion.tex").write_text("\n".join(cuerpo) + "\n", encoding="utf-8")


def main() -> int:
    TAB.mkdir(parents=True, exist_ok=True)
    for f in (t_calibraciones, t_parametros, t_et, t_firmas, t_calentamiento, t_episodios, t_comparaciones, t_nash,
              t_sensibilidad, t_equifinalidad, t_tormentas, t_suelos, t_auditoria, t_orden_hipotesis):
        f()
    anexos()
    print(f"Tablas en {TAB.relative_to(RAIZ)}/ y anexos en {ANX.relative_to(RAIZ)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
