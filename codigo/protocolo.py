"""Protocolo común de calibración y validación (§5.1): años hidrológicos, calentamiento, bloques A
y B, años húmedos y secos por terciles, y máscaras de V1–V4.

Qué hace
  1. Lee la serie diaria de la cuenca (datos/base/cuenca_diario.csv) y las decisiones del equipo
     en parametros/protocolo.yaml. Este script no decide fechas: las aplica y las verifica.
  2. Asigna a cada día su año hidrológico (abril–marzo; el año lleva el número del año en que
     empieza). Clasifica los años completos de A ∪ B en terciles de la P anual:
     seco (inferior), medio y húmedo (superior).
  3. Construye las máscaras diarias booleanas:
       - calentamiento, A, B;
       - valido (q_valido = 1);
       - seco, medio y humedo;
       - para cada experimento, cal_Vk y val_Vk (= periodo & valido).
  4. Verifica, y se detiene con error si algo falla:
       - calentamiento ≥ 365 días, antes de los bloques y sin superposición;
       - A y B disjuntos, de duración comparable (cociente ≥ 0.8) y hechos de años hidrológicos
         completos;
       - terciles con el mismo número de años en los extremos;
       - en cada experimento, calibración y validación disjuntas, fuera del calentamiento y solo
         con días de caudal observado; en V3 y V4, sin días del tercil medio.
  5. Guarda:
       - en resultados/protocolo/: mascaras_diarias.csv, anios_hidrologicos.csv,
         experimentos_resumen.csv, constantes.json (ε del NSE log y umbrales de los terciles) y
         verificaciones_protocolo.txt;
       - la figura figuras/protocolo/anios_bloques_terciles.png.

Decisiones
  - Caudal anual descriptivo (tabla anual): se calcula solo en años con ≥ 95 % de días válidos,
    como media de los días válidos × días del año. Con menos días queda vacío. Es contexto, no
    entra en ninguna métrica: las métricas usan solo días observados.
  - Terciles por rango (13 + 13 + 13 con 39 años). Si el número de años no es múltiplo de 3, el
    tercil medio recibe los sobrantes.

Uso
  python codigo/protocolo.py                (desde la raíz del repositorio)
  from protocolo import cargar              # cuenca, máscaras y constantes, para otros scripts
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metricas import epsilon_comun  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ARCH_PROTOCOLO = RAIZ / "parametros" / "protocolo.yaml"
ARCH_CUENCA = RAIZ / "datos" / "base" / "cuenca_diario.csv"
DIR_RES = RAIZ / "resultados" / "protocolo"
DIR_FIG = RAIZ / "figuras" / "protocolo"
CLASES = ("seco", "medio", "humedo")
UMBRAL_Q_ANUAL = 0.95      # fracción mínima de días válidos para reportar q anual descriptivo


# ------------------------------------------------------------------ lectura
def leer_protocolo(ruta: Path = ARCH_PROTOCOLO) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def leer_cuenca(ruta: Path = ARCH_CUENCA) -> pd.DataFrame:
    c = pd.read_csv(ruta, parse_dates=["fecha"]).set_index("fecha")
    if c.index.has_duplicates or not c.index.is_monotonic_increasing:
        raise ValueError("fechas duplicadas o desordenadas en la base de la cuenca")
    if (c.index.to_series().diff().dropna() != pd.Timedelta(days=1)).any():
        raise ValueError("la base de la cuenca no es continua")
    incoherentes = ((c["q_valido"] == 1) != c["q_mm"].notna()).sum()
    if incoherentes:
        raise ValueError(f"q_valido no coincide con los caudales presentes en {incoherentes} días")
    return c


# ------------------------------------------------------------------ años y clases
def anio_hidrologico(fechas: pd.DatetimeIndex, mes_inicio: int = 4) -> np.ndarray:
    """Número del año hidrológico = año calendario en que empieza (2019-04 a 2020-03 → 2019)."""
    return np.where(fechas.month >= mes_inicio, fechas.year, fechas.year - 1)


def clasificar_anios(P: pd.Series, ah: np.ndarray, anios) -> pd.DataFrame:
    """Terciles de la P anual por rango. Devuelve P_anual_mm, rango (1 = más seco) y clase."""
    tot = P.groupby(ah).sum().loc[list(anios)]
    n, k = len(tot), len(tot) // 3
    rango = tot.rank(method="first").astype(int)
    clase = pd.Series("medio", index=tot.index)
    clase[rango <= k] = "seco"
    clase[rango > n - k] = "humedo"
    out = pd.DataFrame({"P_anual_mm": tot, "rango": rango, "clase": clase})
    out.index.name = "anio_hidrologico"
    return out


def _entre(fechas: pd.DatetimeIndex, inicio: str, fin: str) -> np.ndarray:
    return np.asarray((fechas >= pd.Timestamp(inicio)) & (fechas <= pd.Timestamp(fin)))


# ------------------------------------------------------------------ máscaras
def construir_mascaras(cuenca: pd.DataFrame, prot: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Máscaras diarias (DataFrame booleano indexado por fecha) y clasificación de años."""
    f = cuenca.index
    m = pd.DataFrame(index=f)
    m["anio_hidrologico"] = anio_hidrologico(f, prot["anio_hidrologico"]["mes_inicio"])
    m["calentamiento"] = _entre(f, prot["calentamiento"]["inicio"], prot["calentamiento"]["fin"])
    for b, lim in prot["bloques"].items():
        m[b] = _entre(f, lim["inicio"], lim["fin"])
    m["valido"] = (cuenca["q_valido"] == 1).to_numpy() & cuenca["q_mm"].notna().to_numpy()

    cl = prot["clasificacion_anios"]
    anios = range(cl["anio_inicial"], cl["anio_final"] + 1)
    clasif = clasificar_anios(cuenca[cl["variable"]], m["anio_hidrologico"].to_numpy(), anios)
    clase_dia = m["anio_hidrologico"].map(clasif["clase"])
    for c in CLASES:
        m[c] = (clase_dia == c).to_numpy()

    for exp, d in prot["experimentos"].items():
        m[f"cal_{exp}"] = m[d["calibracion"]] & m["valido"]
        m[f"val_{exp}"] = m[d["validacion"]] & m["valido"]
    return m, clasif


def mascaras_experimento(m: pd.DataFrame, experimento: str) -> tuple[np.ndarray, np.ndarray]:
    """(calibración, validación) del experimento como arreglos booleanos."""
    return m[f"cal_{experimento}"].to_numpy(), m[f"val_{experimento}"].to_numpy()


def cargar(ruta_cuenca: Path = ARCH_CUENCA, ruta_protocolo: Path = ARCH_PROTOCOLO):
    """Para otros scripts: (cuenca, máscaras, clasificación, protocolo, ε común del NSE log)."""
    prot = leer_protocolo(ruta_protocolo)
    cuenca = leer_cuenca(ruta_cuenca)
    m, clasif = construir_mascaras(cuenca, prot)
    analisis = np.zeros(len(m), dtype=bool)
    for b in prot["bloques"]:
        analisis |= m[b].to_numpy()
    eps = epsilon_comun(cuenca["q_mm"], analisis & m["valido"].to_numpy(), prot["nse_log"]["factor_eps"])
    return cuenca, m, clasif, prot, eps


# ------------------------------------------------------------------ verificaciones
def verificar(m: pd.DataFrame, clasif: pd.DataFrame, prot: dict) -> list[tuple[str, bool]]:
    v: list[tuple[str, bool]] = []
    bloques = list(prot["bloques"])
    ah = m["anio_hidrologico"]

    n_cal = int(m["calentamiento"].sum())
    v.append((f"calentamiento de {n_cal} días (mínimo 365)", n_cal >= 365))
    nombres = ["calentamiento"] + bloques
    for i, b1 in enumerate(nombres):
        for b2 in nombres[i + 1:]:
            comunes = int((m[b1] & m[b2]).sum())
            v.append((f"{b1} y {b2} no se superponen ({comunes} días en común)", comunes == 0))
    fin_cal = m.index[m["calentamiento"]].max()
    ini_bloq = min(m.index[m[b]].min() for b in bloques)
    v.append((f"el calentamiento termina ({fin_cal.date()}) antes del primer bloque ({ini_bloq.date()})",
              fin_cal < ini_bloq))

    largos = {b: int(m[b].sum()) for b in bloques}
    cociente = min(largos.values()) / max(largos.values())
    v.append((f"bloques de duración comparable: {largos} días (cociente {cociente:.2f}, mínimo 0.80)",
              cociente >= 0.8))
    for b in bloques:
        ah_b = ah[m[b]]
        anios_b = np.unique(ah_b)
        incompletos = [int(a) for a in anios_b if int((ah == a).sum()) != int((ah_b == a).sum())]
        v.append((f"{b}: {len(anios_b)} años hidrológicos completos ({anios_b.min()}/{anios_b.min() + 1}–"
                  f"{anios_b.max()}/{anios_b.max() + 1})" + (f"; incompletos {incompletos}" if incompletos else ""),
                  not incompletos))

    en_bloques = set(np.unique(ah[np.logical_or.reduce([m[b] for b in bloques])]).tolist())
    fuera = sorted(set(clasif.index.tolist()) - en_bloques)
    v.append((f"los {len(clasif)} años clasificados están dentro de los bloques" +
              (f"; fuera: {fuera}" if fuera else ""), not fuera))
    cnt = clasif["clase"].value_counts()
    n_s, n_m, n_h = (int(cnt.get(c, 0)) for c in CLASES)
    v.append((f"terciles: {n_s} secos, {n_m} medios y {n_h} húmedos", n_s == n_h and n_m >= n_s))
    p_s = clasif.loc[clasif.clase == "seco", "P_anual_mm"]
    p_m = clasif.loc[clasif.clase == "medio", "P_anual_mm"]
    p_h = clasif.loc[clasif.clase == "humedo", "P_anual_mm"]
    v.append((f"clases ordenadas por P: seco ≤ {p_s.max():.0f} < medio {p_m.min():.0f}–{p_m.max():.0f} "
              f"< húmedo ≥ {p_h.min():.0f} mm/año", p_s.max() < p_m.min() and p_m.max() < p_h.min()))

    for exp, d in prot["experimentos"].items():
        c, w = m[f"cal_{exp}"], m[f"val_{exp}"]
        v.append((f"{exp}: calibración en {d['calibracion']} ({int(c.sum())} días válidos) y validación en "
                  f"{d['validacion']} ({int(w.sum())} días válidos), sin días en común",
                  not (c & w).any() and c.sum() > 0 and w.sum() > 0))
        v.append((f"{exp}: ningún día de calibración ni de validación cae en el calentamiento",
                  not ((c | w) & m["calentamiento"]).any()))
        v.append((f"{exp}: solo entran días con caudal observado (no hay relleno)",
                  not ((c | w) & ~m["valido"]).any()))
        if d["calibracion"] in CLASES or d["validacion"] in CLASES:
            v.append((f"{exp}: el tercil medio queda fuera de calibración y validación",
                      not ((c | w) & m["medio"]).any()))
    return v


# ------------------------------------------------------------------ tablas
def tabla_anual(cuenca: pd.DataFrame, m: pd.DataFrame, clasif: pd.DataFrame, prot: dict) -> pd.DataFrame:
    cl = prot["clasificacion_anios"]
    ah = m["anio_hidrologico"].to_numpy()
    g = cuenca.groupby(ah)
    t = pd.DataFrame({
        "inicio": g.apply(lambda x: x.index.min().date()),
        "fin": g.apply(lambda x: x.index.max().date()),
        "dias": g.size(),
        "P_mm": g[cl["variable"]].sum(),
        "P_v20_mm": g[cl["variable_contraste"]].sum(),
        "ETo_mm": g["ETp_mm"].sum(),
        "Tmed_C": g["Tmed_C"].mean(),
        "dias_q_validos": g["q_valido"].sum(),
    })
    t.index.name = "anio_hidrologico"
    t["fraccion_q_valida"] = t["dias_q_validos"] / t["dias"]
    t["q_media_valida_mm_d"] = cuenca["q_mm"].groupby(ah).mean()   # pandas ignora NaN
    completo = (t["fraccion_q_valida"] >= UMBRAL_Q_ANUAL) & (t["dias"] >= 365)
    t["q_anual_mm"] = np.where(completo, t["q_media_valida_mm_d"] * t["dias"], np.nan)
    t["coef_escorrentia"] = t["q_anual_mm"] / t["P_mm"]
    t["P_menos_q_mm"] = t["P_mm"] - t["q_anual_mm"]

    def bloque(a):
        dias = ah == a
        for b in ["calentamiento"] + list(prot["bloques"]):
            if m[b].to_numpy()[dias].all():
                return b
        return "fuera de los bloques"

    t["bloque"] = [bloque(a) for a in t.index]
    t["clase"] = clasif["clase"].reindex(t.index)
    anios = list(clasif.index)
    clasif_v20 = clasificar_anios(cuenca[cl["variable_contraste"]], ah, anios)
    t["clase_con_P_v20"] = clasif_v20["clase"].reindex(t.index)
    return t


def resumen_experimentos(cuenca: pd.DataFrame, m: pd.DataFrame, t: pd.DataFrame, prot: dict) -> pd.DataFrame:
    filas = []
    for exp, d in prot["experimentos"].items():
        fila = {"experimento": exp, "calibracion": d["calibracion"], "validacion": d["validacion"]}
        for rol in ("calibracion", "validacion"):
            periodo = d[rol]
            mk = m[f"{'cal' if rol == 'calibracion' else 'val'}_{exp}"]
            anios = np.unique(m.loc[m[periodo], "anio_hidrologico"])
            pre = "cal" if rol == "calibracion" else "val"
            fila[f"{pre}_anios"] = len(anios)
            fila[f"{pre}_dias_periodo"] = int(m[periodo].sum())
            fila[f"{pre}_dias_q_validos"] = int(mk.sum())
            fila[f"{pre}_P_media_mm_anio"] = round(float(t.loc[anios, "P_mm"].mean()), 1)
            fila[f"{pre}_q_media_mm_d"] = round(float(cuenca.loc[mk.to_numpy(), "q_mm"].mean()), 4)
        filas.append(fila)
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ figura
def figura(t: pd.DataFrame, clasif: pd.DataFrame, prot: dict, ruta: Path) -> None:
    from estilo_figuras import HUMEDO, MEDIO, SECO, TINTA, TINTA_2, aplicar_estilo
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    aplicar_estilo()
    tt = t[t["dias"] >= 365]
    color = {"seco": SECO, "medio": MEDIO, "humedo": HUMEDO}
    colores = [color.get(c, "#e0e0e0") if isinstance(c, str) else "#e0e0e0" for c in tt["clase"]]

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    ax.bar(tt.index, tt["P_mm"], width=0.82, color=colores, edgecolor="white", linewidth=0.8, zorder=2)
    con_q = tt["q_anual_mm"].notna()
    ax.plot(tt.index[con_q], tt.loc[con_q, "q_anual_mm"], ls="none", marker="o", ms=5,
            mfc=TINTA, mec="white", mew=0.8, zorder=3)
    for a in tt.index[~con_q]:
        ax.annotate("sin q", (a, 25), ha="center", va="bottom", fontsize=6.5, color="white", rotation=90)

    q33, q67 = np.quantile(clasif["P_anual_mm"], [1 / 3, 2 / 3])
    for y, nombre in ((q33, "P₃₃"), (q67, "P₆₇")):
        ax.axhline(y, color=TINTA_2, lw=0.9, ls=(0, (4, 3)), zorder=1)
        ax.annotate(f"{nombre} = {y:.0f} mm", (tt.index.max() + 0.6, y), va="center", fontsize=8, color=TINTA_2,
                    annotation_clip=False)

    ymax = tt["P_mm"].max() * 1.13
    limites = [("calentamiento", "Calentamiento")] + [(b, f"Bloque {b}") for b in prot["bloques"]]
    for b, texto in limites:
        anios = tt.index[tt["bloque"] == b]
        if len(anios) == 0:
            continue
        x0, x1 = anios.min() - 0.5, anios.max() + 0.5
        if b == "calentamiento":
            ax.annotate(texto, ((x0 + x1) / 2, ymax * 0.985), ha="center", va="top", fontsize=7.5,
                        color=TINTA_2, rotation=90)
            continue
        ax.axvline(x0, color=TINTA_2, lw=0.8, zorder=1)
        etiqueta = f"{texto} · {anios.min()}/{str(anios.min() + 1)[2:]}–{anios.max()}/{str(anios.max() + 1)[2:]}"
        ax.annotate(etiqueta, ((x0 + x1) / 2, ymax * 0.985), ha="center", va="top", fontsize=8.5,
                    color=TINTA, fontweight="bold")
    ax.set_ylim(0, ymax)
    ax.set_xlim(tt.index.min() - 0.7, tt.index.max() + 0.7)
    ax.set_xlabel("Año hidrológico (abril–marzo), por el año en que empieza")
    ax.set_ylabel("mm/año")
    ax.set_title("Precipitación anual por tercil, caudal observado y bloques de calibración", loc="left")
    leyenda = [Patch(color=HUMEDO, label="P · año húmedo (tercil superior)"),
               Patch(color=MEDIO, label="P · año medio (fuera de V3–V4)"),
               Patch(color=SECO, label="P · año seco (tercil inferior)"),
               Patch(color="#e0e0e0", label="P · calentamiento (sin clase)"),
               Line2D([], [], ls="none", marker="o", ms=5, mfc=TINTA, mec="white",
                      label="q observado (años con ≥ 95 % de días)")]
    ax.legend(handles=leyenda, loc="upper left", bbox_to_anchor=(0.0, -0.15), ncol=3, fontsize=8)
    ax.annotate("Fuente: CR2MET v2.5 (P) y DGA/CAMELS-CL (Q), base de la Tarea 3. Terciles de los "
                f"{len(clasif)} años de A ∪ B. «sin q»: menos de 95 % de días con caudal.",
                (0.0, -0.36), xycoords="axes fraction", fontsize=7.5, color=TINTA_2)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta)
    plt.close(fig)


# ------------------------------------------------------------------ principal
def main() -> int:
    cuenca, m, clasif, prot, eps = cargar()
    verif = verificar(m, clasif, prot)
    t = tabla_anual(cuenca, m, clasif, prot)
    res = resumen_experimentos(cuenca, m, t, prot)

    cambian = t.dropna(subset=["clase"]).query("clase != clase_con_P_v20")
    analisis = np.logical_or.reduce([m[b].to_numpy() for b in prot["bloques"]])
    constantes = {
        "eps_nse_log_mm_d": eps,
        "factor_eps": prot["nse_log"]["factor_eps"],
        "q_medio_analisis_mm_d": float(cuenca.loc[analisis & m["valido"].to_numpy(), "q_mm"].mean()),
        "dias_validos_analisis": int((analisis & m["valido"].to_numpy()).sum()),
        "P33_mm": float(np.quantile(clasif["P_anual_mm"], 1 / 3)),
        "P67_mm": float(np.quantile(clasif["P_anual_mm"], 2 / 3)),
        "anios_secos": [int(a) for a in clasif.index[clasif.clase == "seco"]],
        "anios_medios": [int(a) for a in clasif.index[clasif.clase == "medio"]],
        "anios_humedos": [int(a) for a in clasif.index[clasif.clase == "humedo"]],
        "anios_que_cambian_de_clase_con_P_v20": {int(a): f"{r.clase} → {r.clase_con_P_v20}" for a, r in cambian.iterrows()},
    }
    verif.append((f"ε común del NSE log = {eps:.5f} mm/d (= {prot['nse_log']['factor_eps']} · q̄ de A ∪ B), positivo", eps > 0))

    DIR_RES.mkdir(parents=True, exist_ok=True)
    salida = m.copy()
    for col in salida.columns:
        if salida[col].dtype == bool:
            salida[col] = salida[col].astype(int)
    salida.to_csv(DIR_RES / "mascaras_diarias.csv", index_label="fecha")
    t.round(4).to_csv(DIR_RES / "anios_hidrologicos.csv")
    res.to_csv(DIR_RES / "experimentos_resumen.csv", index=False)
    with open(DIR_RES / "constantes.json", "w", encoding="utf-8") as f:
        json.dump(constantes, f, ensure_ascii=False, indent=2)
    with open(DIR_RES / "verificaciones_protocolo.txt", "w", encoding="utf-8") as f:
        f.write("Verificaciones de codigo/protocolo.py (parametros/protocolo.yaml)\n\n")
        for texto, ok in verif:
            f.write(f"{'OK   ' if ok else 'FALLA'} {texto}\n")
    figura(t, clasif, prot, DIR_FIG / "anios_bloques_terciles.png")

    for texto, ok in verif:
        print(f"{'OK   ' if ok else 'FALLA'} {texto}")
    print(res.to_string(index=False))
    print(json.dumps({k: v for k, v in constantes.items() if not k.startswith("anios_")}, indent=1))
    print("años que cambian de clase con P v2.0:", constantes["anios_que_cambian_de_clase_con_P_v20"])
    return 0 if all(ok for _, ok in verif) else 1


if __name__ == "__main__":
    sys.exit(main())
