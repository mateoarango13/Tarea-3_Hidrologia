"""Firmas hidrológicas (§6.1) del caudal observado y, con las mismas funciones, del simulado.

Qué hace
  Funciones que reciben una serie diaria de caudal q (mm/d), las fechas, una máscara de días a usar
  y, cuando hace falta, la precipitación. Sirven igual para el observado que para cualquier
  simulado: la comparación usa exactamente las mismas definiciones.

  - curva_duracion: probabilidad de excedencia de Weibull, p = i/(n + 1).
  - q_excedencia: Qp = caudal excedido el p % del tiempo (convención del enunciado: Q5 es un
    caudal ALTO y Q95 uno BAJO). OJO: CAMELS-CL usa la convención contraria (percentil de no
    excedencia).
  - pendiente_cdc: pendiente de la curva de duración entre las excedencias de 33 % y 66 %, en
    logaritmo natural (Sawicz et al., 2011; Addor et al., 2017).
  - ciclo_mensual: media de q por mes calendario, en mm/d.
  - coeficiente_escorrentia: Σq / ΣP en los mismos días válidos.
  - fecha_mitad_caudal: día del año hidrológico (desde el 1 de abril) en que el volumen acumulado
    llega a la mitad del anual. Es una firma de la sincronía del deshielo. Solo usa años
    completos.
  - maximos_anuales: máximo diario de cada año hidrológico. Solo años con ≥ 95 % de días con dato.
  - flujo_base_ladson e indice_flujo_base: filtro de Lyne–Hollick según Ladson et al. (2013):
      - α = 0.925, 3 pasadas (adelante, atrás, adelante) y reflexión de 30 días en los extremos;
      - es lo que usa CAMELS-CL para su baseflow_index;
      - se aplica por tramos continuos con dato (≥ 60 días) y no se rellena nada;
      - el flujo base es una separación numérica, NO una observación del flujo subterráneo (§6.1).
  - recesiones: tramos de ≥ 7 días con q decreciente y sin lluvia (P < 1 mm/d ese día).
      - Se descartan los 2 primeros días de cada tramo, que todavía llevan flujo rápido.
      - Ajuste −dq/dt = a·q^b por MCO en log-log.
      - Constante diaria k_r = mediana de q_t/q_{t−1} y τ = −1/ln(k_r) días (§6.0).
      - Se separa por estación: abr–sep (invierno, con poco deshielo) y oct–mar (deshielo).
  - firmas(): todas juntas en un diccionario, para las tablas comparativas.

  Como script (python codigo/firmas.py) calcula las firmas del caudal OBSERVADO en A, B y A ∪ B
  (días válidos) y en 1980–2010, para contrastarlas con CAMELS-CL. Guarda:
    - resultados/firmas/: firmas_observadas.csv, ciclo_mensual_observado.csv,
      maximos_anuales_observados.csv, fdc_observada.csv, recesiones_observadas.csv,
      contraste_camels_cl.csv y verificaciones_firmas.txt;
    - figuras/firmas/: fdc_observada.png, ciclo_mensual_observado.png, flujo_base_ladson.png y
      recesiones_observadas.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAIZ = Path(__file__).resolve().parents[1]
DIR_RES = RAIZ / "resultados" / "firmas"
DIR_FIG = RAIZ / "figuras" / "firmas"

ALFA_LADSON, PASADAS_LADSON, REFLEJO_LADSON = 0.925, 3, 30
TRAMO_MINIMO_BFI = 60          # días continuos con dato para aplicar el filtro
FRACCION_MINIMA_ANIO = 0.95    # años con al menos este % de días con dato (máximos, fecha de la mitad)


# ------------------------------------------------------------------ utilidades
def _datos(q, mascara=None) -> np.ndarray:
    q = np.asarray(q, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    return q[m & np.isfinite(q)]


def tramos_continuos(validos: np.ndarray) -> list[tuple[int, int]]:
    """Índices [inicio, fin) de cada racha de True consecutivos."""
    v = np.r_[False, np.asarray(validos, dtype=bool), False].astype(int)
    d = np.diff(v)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def anio_hidrologico(fechas: pd.DatetimeIndex, mes_inicio: int = 4) -> np.ndarray:
    return np.where(fechas.month >= mes_inicio, fechas.year, fechas.year - 1)


# ------------------------------------------------------------------ curva de duración
def curva_duracion(q, mascara=None) -> pd.DataFrame:
    x = np.sort(_datos(q, mascara))[::-1]
    p = np.arange(1, x.size + 1) / (x.size + 1)
    return pd.DataFrame({"p_excedencia": p, "q_mm_d": x})


def q_excedencia(q, mascara=None, p_porcentaje: float = 50.0) -> float:
    """Caudal excedido el p % del tiempo (Q5 alto, Q95 bajo)."""
    x = _datos(q, mascara)
    if x.size == 0:
        return float("nan")
    return float(np.quantile(x, 1.0 - p_porcentaje / 100.0))


def pendiente_cdc(q, mascara=None) -> float:
    """(ln Q33 − ln Q66)/(0.66 − 0.33), con Qp de excedencia. Valores altos = régimen más variable."""
    q33, q66 = q_excedencia(q, mascara, 33.0), q_excedencia(q, mascara, 66.0)
    if not (q33 > 0 and q66 > 0):
        return float("nan")
    return float((np.log(q33) - np.log(q66)) / (0.66 - 0.33))


# ------------------------------------------------------------------ estacionalidad y volumen
def ciclo_mensual(q, fechas: pd.DatetimeIndex, mascara=None) -> pd.Series:
    s = pd.Series(np.asarray(q, dtype=float), index=fechas)
    if mascara is not None:
        s = s[np.asarray(mascara, dtype=bool)]
    return s.groupby(s.index.month).mean()


def coeficiente_escorrentia(q, P, mascara=None) -> float:
    """Σq/ΣP en los días con caudal válido dentro de la máscara (mismos días en ambos)."""
    q, P = np.asarray(q, dtype=float), np.asarray(P, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    m = m & np.isfinite(q) & np.isfinite(P)
    return float(q[m].sum() / P[m].sum()) if P[m].sum() > 0 else float("nan")


def _anios_completos(q, fechas, mascara, mes_inicio):
    ah = anio_hidrologico(fechas, mes_inicio)
    q = np.asarray(q, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    usar = m & np.isfinite(q)
    for a in np.unique(ah[m]):
        dias = ah == a
        if dias.sum() < 365:
            continue
        yield a, dias, usar[dias].mean()


def maximos_anuales(q, fechas: pd.DatetimeIndex, mascara=None, mes_inicio: int = 4) -> pd.DataFrame:
    q = np.asarray(q, dtype=float)
    filas = []
    for a, dias, frac in _anios_completos(q, fechas, mascara, mes_inicio):
        if frac < FRACCION_MINIMA_ANIO:
            continue
        qa = np.where(np.isfinite(q[dias]), q[dias], -np.inf)
        i = int(np.argmax(qa))
        filas.append({"anio_hidrologico": int(a), "q_max_mm_d": float(qa[i]),
                      "fecha": fechas[dias][i].date(), "fraccion_dias_con_dato": round(float(frac), 4)})
    return pd.DataFrame(filas)


def fecha_mitad_caudal(q, fechas: pd.DatetimeIndex, mascara=None, mes_inicio: int = 4) -> pd.DataFrame:
    """Día (1 = 1 de abril) en que Σq del año hidrológico llega al 50 %. Solo años 100 % completos."""
    q = np.asarray(q, dtype=float)
    filas = []
    for a, dias, frac in _anios_completos(q, fechas, mascara, mes_inicio):
        if frac < 1.0:
            continue
        acum = np.cumsum(q[dias])
        filas.append({"anio_hidrologico": int(a), "dia_mitad": int(np.searchsorted(acum, 0.5 * acum[-1]) + 1)})
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ flujo base (Ladson et al., 2013)
def _pasada(x: np.ndarray, alfa: float, adelante: bool) -> np.ndarray:
    """Una pasada del filtro sobre x; devuelve el flujo base con 0 ≤ b ≤ x."""
    idx = range(1, x.size) if adelante else range(x.size - 2, -1, -1)
    b = np.empty_like(x)
    ini = 0 if adelante else x.size - 1
    b[ini] = x[ini]                       # sin flujo rápido en el primer día de la pasada
    qf = 0.0
    previo = ini
    for i in idx:
        qf = alfa * qf + 0.5 * (1.0 + alfa) * (x[i] - x[previo])
        if qf < 0.0:                      # flujo rápido no negativo
            qf = 0.0
        b[i] = x[i] - qf
        if b[i] < 0.0:
            b[i] = 0.0
        previo = i
    return b


def flujo_base_ladson(q, alfa: float = ALFA_LADSON, pasadas: int = PASADAS_LADSON,
                      reflejo: int = REFLEJO_LADSON) -> np.ndarray:
    """Flujo base de una serie CONTINUA (sin NaN): reflexión de `reflejo` días, pasadas alternas."""
    q = np.asarray(q, dtype=float)
    if not np.all(np.isfinite(q)):
        raise ValueError("el filtro necesita una serie continua sin faltantes: aplíquelo por tramos")
    r = min(reflejo, q.size - 1)
    x = np.concatenate([q[1:r + 1][::-1], q, q[-r - 1:-1][::-1]]) if r > 0 else q.copy()
    for k in range(pasadas):
        x = _pasada(x, alfa, adelante=(k % 2 == 0))
    return x[r:r + q.size]


def indice_flujo_base(q, mascara=None, alfa: float = ALFA_LADSON, tramo_minimo: int = TRAMO_MINIMO_BFI):
    """BFI = Σ base / Σ q en los tramos continuos con dato de al menos `tramo_minimo` días.

    Devuelve (BFI, serie de flujo base con NaN fuera de los tramos usados, días usados, días descartados).
    """
    q = np.asarray(q, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    usar = m & np.isfinite(q)
    base = np.full(q.size, np.nan)
    usados = 0
    for i0, i1 in tramos_continuos(usar):
        if i1 - i0 >= tramo_minimo:
            base[i0:i1] = flujo_base_ladson(q[i0:i1], alfa)
            usados += i1 - i0
    ok = np.isfinite(base)
    bfi = float(base[ok].sum() / q[ok].sum()) if ok.any() else float("nan")
    return bfi, base, usados, int(usar.sum()) - usados


# ------------------------------------------------------------------ recesiones
def recesiones(q, P, fechas: pd.DatetimeIndex, mascara=None, min_dias: int = 7, descartar: int = 2,
               p_max: float = 1.0) -> pd.DataFrame:
    """Puntos de recesión: fecha, q medio del paso, −dq/dt (mm/d²), cociente q_t/q_{t−1} y estación."""
    q, P = np.asarray(q, dtype=float), np.asarray(P, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    ok = m & np.isfinite(q)
    cae = np.zeros(q.size, dtype=bool)
    cae[1:] = ok[1:] & ok[:-1] & (q[1:] < q[:-1]) & (P[1:] < p_max)
    filas = []
    for tramo, (i0, i1) in enumerate(tramos_continuos(cae)):
        if i1 - i0 < min_dias:
            continue
        for i in range(i0 + descartar, i1):
            mes = fechas[i].month
            filas.append({"fecha": fechas[i].date(), "tramo": tramo, "q_mm_d": 0.5 * (q[i] + q[i - 1]),
                          "menos_dqdt": q[i - 1] - q[i], "cociente": q[i] / q[i - 1],
                          "estacion": "abr-sep" if 4 <= mes <= 9 else "oct-mar"})
    return pd.DataFrame(filas)


def ajuste_recesion(puntos: pd.DataFrame) -> dict:
    """−dq/dt = a·q^b (MCO en log-log), k_r = mediana del cociente diario y τ = −1/ln(k_r)."""
    if len(puntos) < 10:
        return {"n_puntos": len(puntos), "n_tramos": 0, "a": np.nan, "b": np.nan, "k_r": np.nan, "tau_d": np.nan}
    x, y = np.log(puntos["q_mm_d"].to_numpy()), np.log(puntos["menos_dqdt"].to_numpy())
    b, log_a = np.polyfit(x, y, 1)
    k = float(np.median(puntos["cociente"]))
    return {"n_puntos": len(puntos), "n_tramos": int(puntos["tramo"].nunique()), "a": float(np.exp(log_a)),
            "b": float(b), "k_r": k, "tau_d": float(-1.0 / np.log(k))}


# ------------------------------------------------------------------ todas juntas
def firmas(q, P, fechas: pd.DatetimeIndex, mascara=None, mes_inicio: int = 4) -> dict:
    q = np.asarray(q, dtype=float)
    m = np.ones(q.size, dtype=bool) if mascara is None else np.asarray(mascara, dtype=bool)
    usar = m & np.isfinite(q)
    bfi, _, usados, descartados = indice_flujo_base(q, m)
    rec = recesiones(q, P, fechas, m)
    ajustes = {e: ajuste_recesion(rec[rec["estacion"] == e]) if len(rec) else ajuste_recesion(rec)
               for e in ("abr-sep", "oct-mar")}
    maxi = maximos_anuales(q, fechas, m, mes_inicio)
    mitad = fecha_mitad_caudal(q, fechas, m, mes_inicio)
    return {
        "dias_con_dato": int(usar.sum()),
        "q_medio_mm_d": float(q[usar].mean()),
        "Q5_mm_d": q_excedencia(q, m, 5), "Q50_mm_d": q_excedencia(q, m, 50), "Q95_mm_d": q_excedencia(q, m, 95),
        "pendiente_cdc": pendiente_cdc(q, m),
        "coef_escorrentia": coeficiente_escorrentia(q, P, m),
        "BFI_ladson": bfi, "BFI_dias_usados": usados, "BFI_dias_descartados": descartados,
        "q_max_anual_medio_mm_d": float(maxi["q_max_mm_d"].mean()) if len(maxi) else np.nan,
        "anios_con_maximo": len(maxi),
        "dia_mitad_caudal_medio": float(mitad["dia_mitad"].mean()) if len(mitad) else np.nan,
        "anios_con_dia_mitad": len(mitad),
        **{f"recesion_{e}_{k}": v for e, aj in ajustes.items() for k, v in aj.items()},
    }


# ------------------------------------------------------------------ figuras del observado
def _figuras(cuenca: pd.DataFrame, mk: dict, base: np.ndarray, rec: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt
    from estilo_figuras import SERIE, TINTA_2, aplicar_estilo

    aplicar_estilo()
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    q = cuenca["q_mm"].to_numpy()
    fuente = "Fuente: caudal DGA/CAMELS-CL (Q = 86.4·Q/A), base de la Tarea 3; solo días con dato."

    # 1. Curva de duración A frente a B
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for i, b in enumerate(("A", "B")):
        c = curva_duracion(q, mk[b])
        ax.plot(100 * c["p_excedencia"], c["q_mm_d"], color=SERIE[i], lw=2,
                label=f"Bloque {b} · Q50 = {q_excedencia(q, mk[b], 50):.2f} mm/d")
    ax.set_yscale("log")
    ax.set_xlabel("Probabilidad de excedencia (%)")
    ax.set_ylabel("q (mm/d, escala log)")
    ax.set_title("Curva de duración del caudal observado", loc="left")
    for p in (5, 50, 95):
        ax.axvline(p, color=TINTA_2, lw=0.7, ls=(0, (3, 3)))
        ax.annotate(f"Q{p}", (p, ax.get_ylim()[1]), xytext=(2, -10), textcoords="offset points",
                    fontsize=7.5, color=TINTA_2)
    ax.legend(loc="lower left")
    ax.annotate(fuente, (0, -0.2), xycoords="axes fraction", fontsize=7, color=TINTA_2)
    fig.savefig(DIR_FIG / "fdc_observada.png")
    plt.close(fig)

    # 2. Ciclo mensual de P, ETo y q (A ∪ B), todo en mm/mes (un solo eje)
    m_ab = mk["A ∪ B"]
    dias_mes = pd.Series(cuenca.index.days_in_month, index=cuenca.index).groupby(cuenca.index.month).mean()
    series = {"P (CR2MET v2.5)": ciclo_mensual(cuenca["P_mm"], cuenca.index, m_ab) * dias_mes,
              "ETo FAO-56 (Tarea 2)": ciclo_mensual(cuenca["ETp_mm"], cuenca.index, m_ab) * dias_mes,
              "q observado": ciclo_mensual(q, cuenca.index, m_ab & cuenca["q_valido"].eq(1).to_numpy()) * dias_mes}
    orden = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3]
    meses = ["abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic", "ene", "feb", "mar"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for i, (nombre, s) in enumerate(series.items()):
        ax.plot(range(12), s.loc[orden].to_numpy(), color=SERIE[i], lw=2, marker="o", ms=4, label=nombre)
        ax.annotate(nombre.split(" ")[0] if i < 2 else "q", (11, s.loc[3]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8, color=TINTA_2)
    ax.set_xticks(range(12), meses)
    ax.set_ylabel("mm/mes")
    ax.set_xlabel("Mes (año hidrológico abril–marzo)")
    ax.set_title("Ciclo mensual medio, 1981/82–2019/20", loc="left")
    ax.legend(loc="upper right")
    ax.annotate("P y ETo: todos los días; q: solo días con dato.", (0, -0.2), xycoords="axes fraction",
                fontsize=7, color=TINTA_2)
    fig.savefig(DIR_FIG / "ciclo_mensual_observado.png")
    plt.close(fig)

    # 3. Separación de flujo base en dos años contrastantes (húmedo 2005/06 y seco 2019/20)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8), sharey=False)
    for ax, (a, texto) in zip(axes, ((2005, "2005/06 · año húmedo"), (2019, "2019/20 · año seco"))):
        sel = (cuenca.index >= f"{a}-04-01") & (cuenca.index <= f"{a + 1}-03-31")
        ax.plot(cuenca.index[sel], q[sel], color=SERIE[0], lw=1.6, label="q observado")
        ax.plot(cuenca.index[sel], base[sel], color=SERIE[1], lw=1.6, label="flujo base (Ladson, α = 0.925)")
        ax.set_title(texto, loc="left")
        ax.set_ylabel("mm/d")
        ax.tick_params(axis="x", rotation=30)
        ax.set_ylim(bottom=0)
    axes[0].legend(loc="upper left")
    fig.suptitle("Separación numérica del flujo base (no es una observación del flujo subterráneo)",
                 x=0.01, ha="left", fontsize=10, color=TINTA_2)
    fig.tight_layout()
    fig.savefig(DIR_FIG / "flujo_base_ladson.png")
    plt.close(fig)

    # 4. Recesiones: −dq/dt frente a q por estación
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for i, e in enumerate(("abr-sep", "oct-mar")):
        r = rec[rec["estacion"] == e]
        if r.empty:
            continue
        aj = ajuste_recesion(r)
        ax.scatter(r["q_mm_d"], r["menos_dqdt"], s=9, color=SERIE[i], alpha=0.45, edgecolors="none",
                   label=f"{e}: b = {aj['b']:.2f}, k_r = {aj['k_r']:.3f}, τ = {aj['tau_d']:.0f} d")
        xs = np.geomspace(r["q_mm_d"].min(), r["q_mm_d"].max(), 50)
        ax.plot(xs, aj["a"] * xs ** aj["b"], color=SERIE[i], lw=2)
    from matplotlib.ticker import FuncFormatter
    ax.set_xscale("log")
    ax.set_yscale("log")
    simple = FuncFormatter(lambda v, _: f"{v:g}")
    ax.xaxis.set_major_formatter(simple)
    ax.xaxis.set_minor_formatter(simple)
    ax.yaxis.set_major_formatter(simple)
    ax.tick_params(axis="x", which="minor", labelsize=7.5)
    ax.set_xlabel("q (mm/d)")
    ax.set_ylabel("−dq/dt (mm/d²)")
    ax.set_title("Recesiones observadas (tramos ≥ 7 días sin lluvia)", loc="left")
    ax.legend(loc="upper left", fontsize=7.5)
    ax.annotate("Días con P < 1 mm; se descartan los 2 primeros días de cada tramo. Bloques A y B.",
                (0, -0.2), xycoords="axes fraction", fontsize=7, color=TINTA_2)
    fig.savefig(DIR_FIG / "recesiones_observadas.png")
    plt.close(fig)


# ------------------------------------------------------------------ principal
def main() -> int:
    from protocolo import cargar

    cuenca, m, clasif, prot, eps = cargar()
    f = cuenca.index
    q = cuenca["q_mm"].to_numpy()
    P = cuenca["P_mm"].to_numpy()
    mk = {"A": m["A"].to_numpy(), "B": m["B"].to_numpy()}
    mk["A ∪ B"] = mk["A"] | mk["B"]
    mk["1980–2010 (CAMELS-CL)"] = np.asarray(f <= pd.Timestamp("2010-12-31"))

    tabla = pd.DataFrame({k: firmas(q, P, f, v) for k, v in mk.items()}).T
    tabla.index.name = "periodo"

    # Contraste con las firmas que publica CAMELS-CL (1979–2010; nuestra base empieza en 1980)
    attrs = pd.read_csv(RAIZ / "datos/insumos/cuenca/catchment_attributes.csv", header=None, index_col=0)[1]
    ref = tabla.loc["1980–2010 (CAMELS-CL)"]
    contraste = pd.DataFrame([
        ("q medio (mm/d)", float(attrs["q_mean_1979_2010"]), ref["q_medio_mm_d"]),
        ("BFI Ladson α = 0.925", float(attrs["baseflow_index_1979_2010"]), ref["BFI_ladson"]),
        ("pendiente de la curva de duración", float(attrs["slope_fdc_1979_2010"]), ref["pendiente_cdc"]),
        ("caudal bajo: «Q5» CAMELS = nuestro Q95 (mm/d)", float(attrs["Q5_1979_2010"]), ref["Q95_mm_d"]),
        ("caudal alto: «Q95» CAMELS = nuestro Q5 (mm/d)", float(attrs["Q95_1979_2010"]), ref["Q5_mm_d"]),
        ("día de la mitad del caudal (desde 1-abr)", float(attrs["hfd_mean"]), ref["dia_mitad_caudal_medio"]),
    ], columns=["firma", "CAMELS_CL_1979_2010", "tarea3_1980_2010"])
    contraste["diferencia_relativa_pct"] = 100 * (contraste.tarea3_1980_2010 / contraste.CAMELS_CL_1979_2010 - 1)

    verif = []
    for k, r in tabla.iterrows():
        verif.append((f"{k}: Q5 ≥ Q50 ≥ Q95 ({r.Q5_mm_d:.3f} ≥ {r.Q50_mm_d:.3f} ≥ {r.Q95_mm_d:.3f})",
                      r.Q5_mm_d >= r.Q50_mm_d >= r.Q95_mm_d))
        verif.append((f"{k}: 0 < BFI = {r.BFI_ladson:.3f} ≤ 1", 0 < r.BFI_ladson <= 1))
    for _, r in contraste.iterrows():
        verif.append((f"contraste CAMELS-CL · {r.firma}: {r.CAMELS_CL_1979_2010:.3f} frente a "
                      f"{r.tarea3_1980_2010:.3f} ({r.diferencia_relativa_pct:+.1f} %, tolerancia ±10 %: "
                      "periodos y tratamiento de faltantes no son idénticos)", abs(r.diferencia_relativa_pct) <= 10))

    _, base, _, _ = indice_flujo_base(q, mk["A ∪ B"] | m["calentamiento"].to_numpy())
    rec = recesiones(q, P, f, mk["A ∪ B"])

    DIR_RES.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(DIR_RES / "firmas_observadas.csv", float_format="%.5g")
    contraste.to_csv(DIR_RES / "contraste_camels_cl.csv", index=False, float_format="%.4g")
    ciclo = pd.DataFrame({k: ciclo_mensual(q, f, v) for k, v in mk.items() if k != "1980–2010 (CAMELS-CL)"})
    ciclo.index.name = "mes"
    ciclo.to_csv(DIR_RES / "ciclo_mensual_observado.csv", float_format="%.4f")
    maximos_anuales(q, f, mk["A ∪ B"]).to_csv(DIR_RES / "maximos_anuales_observados.csv", index=False)
    pd.concat({k: curva_duracion(q, mk[k]).iloc[::10] for k in ("A", "B", "A ∪ B")}, names=["periodo", "i"]) \
        .reset_index(level=0).to_csv(DIR_RES / "fdc_observada.csv", index=False, float_format="%.5g")
    rec.to_csv(DIR_RES / "recesiones_observadas.csv", index=False, float_format="%.5g")
    with open(DIR_RES / "verificaciones_firmas.txt", "w", encoding="utf-8") as fh:
        fh.write("Verificaciones de codigo/firmas.py (caudal observado)\n\n")
        for texto, ok in verif:
            fh.write(f"{'OK   ' if ok else 'REVISAR'} {texto}\n")
    _figuras(cuenca, mk, base, rec)

    pd.set_option("display.width", 220, "display.max_columns", 40)
    print(tabla.T.to_string(float_format=lambda x: f"{x:.4g}"))
    print(contraste.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    for texto, ok in verif:
        print(f"{'OK   ' if ok else 'REVISAR'} {texto}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
