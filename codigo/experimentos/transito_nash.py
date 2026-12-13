"""M2 con y sin tránsito de Nash (§4.1 y §6.4), con HBV fijo en los parámetros de V1_M2.

Hipótesis previa: hipotesis/A1_*.md (Mateo). Sin ella en un commit, el script no corre.

Estimación de n y k ANTES de comparar (dos caminos, ambos solo con el bloque A = calibración)
  eventos:  crecientes observadas de A. Regla objetiva: días de A en mayo–septiembre con la
            mayor lluvia de la cuenca (P con T media > 0 °C), aisladas (sin otro día > 5 mm en
            ±3 días), con q observado completo en la ventana. Para cada evento:
              t_p = días entre la lluvia y el pico de q (0 a 5 días);
              t_m = centroide del exceso de caudal sobre el caudal del día previo (10 días).
            Medianas de los eventos → k = t_m − t_p y n = t_m / k (requiere t_m > t_p).
  calibrar: evolución diferencial solo sobre n_nash y k_nash en A, con HBV fijo (semilla 2026).
            La solución se registra en parametros/soluciones/ como V1_M2N.
Comparación: métricas en A y B; t_p y t_m medianos de las crecientes aisladas de B (observado,
sin y con tránsito, mismos eventos); hidrograma de la mayor creciente de B; almacenamiento en
tránsito y balance de masa (incluye el tránsito).

Uso: python codigo/experimentos/transito_nash.py [--principal calibrar|eventos] [--prueba ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (argumentos, cargar_solucion, carpetas, escribir_procedencia, exigir_hipotesis,  # noqa: E402
                   observado)
from balance import resumen as resumen_balance  # noqa: E402
from calibrar import calibrar, guardar_solucion, leer_configuracion, leer_rangos  # noqa: E402
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402
from lectura import leer_forzamientos  # noqa: E402
from metricas import calcular_todas  # noqa: E402
from nash import pesos_nash  # noqa: E402
from protocolo import mascaras_experimento  # noqa: E402
from simular import HBV, NIEVE, simulador_para  # noqa: E402


def seleccionar_eventos(cuenca: pd.DataFrame, q_obs: np.ndarray, mascara: np.ndarray, n_max: int = 15) -> list[int]:
    """Índices de lluvias aisladas de mayo–septiembre con q observado completo en la ventana."""
    P = cuenca["P_mm"].to_numpy()
    lluvia = np.where(cuenca["Tmed_C"].to_numpy() > 0.0, P, 0.0)
    fechas = cuenca.index
    usados = []
    for i in np.argsort(lluvia)[::-1]:
        if len(usados) >= n_max or lluvia[i] < 5.0:
            break
        if not mascara[i] or fechas[i].month not in (5, 6, 7, 8, 9) or i < 4 or i + 11 >= len(P):
            continue
        if any(abs(i - j) <= 10 for j in usados):
            continue
        if (np.r_[P[i - 3:i], P[i + 1:i + 4]] > 5.0).any() or not np.isfinite(q_obs[i - 1:i + 11]).all():
            continue
        if np.clip(q_obs[i:i + 11] - q_obs[i - 1], 0.0, None).sum() <= 0:
            continue
        usados.append(int(i))
    return usados


def tiempos(q: np.ndarray, indices: list[int], cuenca: pd.DataFrame) -> pd.DataFrame:
    """t_p (día del pico, 0–5) y t_m (centroide del exceso sobre el día previo, 10 días) por evento."""
    filas = []
    for i in indices:
        v = q[i - 1:i + 11]
        exceso = np.clip(v[1:] - v[0], 0.0, None)
        tm = float(np.sum(np.arange(len(exceso)) * exceso) / exceso.sum()) if exceso.sum() > 0 else np.nan
        filas.append({"fecha_lluvia": cuenca.index[i].date(), "lluvia_mm": float(cuenca["P_mm"].iloc[i]),
                      "q_previo_mm_d": v[0], "q_pico_mm_d": v[1:7].max(), "tp_d": int(np.argmax(v[1:7])), "tm_d": tm})
    return pd.DataFrame(filas)


def n_k_desde_eventos(ev: pd.DataFrame) -> dict:
    tp, tm = float(ev["tp_d"].median()), float(ev["tm_d"].median())
    if not tm > tp:
        return {"tp_d": tp, "tm_d": tm, "n_nash": np.nan, "k_nash": np.nan,
                "nota": "t_m ≤ t_p: los eventos no permiten despejar n y k"}
    k = tm - tp
    return {"tp_d": tp, "tm_d": tm, "n_nash": tm / k, "k_nash": k, "nota": ""}


def figura(df_sin, df_con, q_obs, fechas, ventana, titulo, ruta: Path) -> None:
    import matplotlib.pyplot as plt
    aplicar_estilo()
    sel = (fechas >= ventana[0]) & (fechas <= ventana[1])
    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(9, 6), sharex=True, gridspec_kw={"height_ratios": [1, 2.4]})
    ax0.bar(fechas[sel], df_sin["P"].to_numpy()[sel], color=TINTA_2, width=0.9)
    ax0.set_ylabel("P (mm/d)")
    ax0.invert_yaxis()
    ax1.plot(fechas[sel], q_obs[sel], color=TINTA, lw=1.4, label="q observado")
    ax1.plot(fechas[sel], df_sin["q"].to_numpy()[sel], color=SERIE[1], lw=1.6, label="M2 sin tránsito")
    ax1.plot(fechas[sel], df_con["q"].to_numpy()[sel], color=SERIE[0], lw=1.6, label="M2 con Nash")
    ax1.plot(fechas[sel], df_con["q_b"].to_numpy()[sel], color=SERIE[2], lw=1.2, ls="--", label="flujo base q_b (igual en ambos)")
    ax1.set_ylabel("q (mm/d)")
    ax1.legend(loc="upper right")
    fig.suptitle(titulo, fontsize=10.5, fontweight="bold", color=TINTA)
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argumentos(__doc__.splitlines()[0])
    ap.add_argument("--principal", choices=["calibrar", "eventos"], default="calibrar",
                    help="qué estimación de n y k se usa en la comparación principal")
    ap.add_argument("--recalibrar", action="store_true",
                    help="volver a calibrar n y k aunque exista parametros/soluciones/V1_M2N_s2026.json")
    args = ap.parse_args(argv)
    hip = exigir_hipotesis(["nash"], args.prueba)
    res, fig = carpetas("nash", args.salida, args.prueba)
    F = leer_forzamientos()
    cuenca, m, clasif, prot, eps, q_obs = observado(args.prueba, F)
    mcal, mval = mascaras_experimento(m, "V1")
    sol = cargar_solucion("V1_M2", args.soluciones)
    hbv = {k: sol["parametros"][k] for k in HBV + NIEVE}

    ev = tiempos(q_obs, seleccionar_eventos(cuenca, q_obs, mcal), cuenca)
    ev.to_csv(res / "eventos_bloque_A.csv", index=False, float_format="%.3f")
    est_ev = n_k_desde_eventos(ev) if len(ev) else {"n_nash": np.nan, "k_nash": np.nan, "nota": "sin eventos"}

    cfg = leer_configuracion()
    rangos, _ = leer_rangos(["Nash"])
    sim_n = simulador_para("M2N", F)
    ruta_m2n = Path(args.soluciones) / f"V1_M2N_s{cfg['semillas']['principal']}.json"
    if ruta_m2n.exists() and not args.prueba and not args.recalibrar:
        # La calibración de n y k ya está registrada: se reutiliza para que volver a correr el script
        # (por ejemplo con codigo/correr_todo.py) no agregue filas repetidas al registro de corridas.
        r = cargar_solucion("V1_M2N", args.soluciones)
        print(f"Se reutiliza {ruta_m2n.name} (use --recalibrar para repetir la calibración de n y k).")
    else:
        r = calibrar(sim_n, q_obs, mcal, rangos, criterio="NSE", semilla=cfg["semillas"]["principal"],
                     presupuesto=cfg["presupuesto"], fijos=hbv, mascaras_eval={"validacion": mval}, eps=eps)
        if not args.prueba:
            guardar_solucion(r, "V1_M2N", "M2N", "V1", directorio=args.soluciones,
                             notas="solo n_nash y k_nash; HBV fijo en V1_M2")
    est_cal = {"n_nash": r["parametros"]["n_nash"], "k_nash": r["parametros"]["k_nash"]}

    elegido = est_cal if args.principal == "calibrar" or not np.isfinite(est_ev["n_nash"]) else est_ev
    df_sin = simulador_para("M2", F)(hbv)
    filas = [{"configuracion": "M2 sin tránsito", "n_nash": np.nan, "k_nash": np.nan}]
    corridas = {"M2 sin tránsito": df_sin}
    for nombre, est in (("M2 + Nash (calibrado en A)", est_cal), ("M2 + Nash (eventos de A)", est_ev)):
        if not np.isfinite(est.get("n_nash", np.nan)):
            continue
        df = sim_n({**hbv, "n_nash": est["n_nash"], "k_nash": est["k_nash"]})
        corridas[nombre] = df
        w, info = pesos_nash(est["n_nash"], est["k_nash"])
        filas.append({"configuracion": nombre, "n_nash": est["n_nash"], "k_nash": est["k_nash"],
                      "tp_d": info["tiempo_al_pico_d"], "tm_d": info["tiempo_medio_d"], "n_pesos": info["n_pesos"],
                      "masa_truncada": info["masa_truncada"],
                      "almacen_transito_medio_mm": df["almacen_transito"].mean()})
    tabla = pd.DataFrame(filas)
    eventos_B = seleccionar_eventos(cuenca, q_obs, mval)
    obs_B = tiempos(q_obs, eventos_B, cuenca)
    obs_B.to_csv(res / "eventos_bloque_B_observados.csv", index=False, float_format="%.3f")
    for i, fila in tabla.iterrows():
        df = corridas[fila["configuracion"]]
        for per, mk in (("A", mcal), ("B", mval)):
            met = calcular_todas(q_obs, df["q"].to_numpy(), mk, eps)
            for k_ in ("NSE", "KGE", "NSElog", "PBIAS"):
                tabla.loc[i, f"{k_}_{per}"] = met[k_]
        tB = tiempos(df["q"].to_numpy(), eventos_B, cuenca)
        tabla.loc[i, "tp_mediano_eventos_B_d"] = tB["tp_d"].median() if len(tB) else np.nan
        tabla.loc[i, "tm_mediano_eventos_B_d"] = tB["tm_d"].median() if len(tB) else np.nan
        tabla.loc[i, "balance_cierra"] = resumen_balance(df)["cierra"]
    tabla.to_csv(res / "comparacion_con_sin_nash.csv", index=False, float_format="%.5g")

    i_max = int(np.nanargmax(np.where(mval, q_obs, np.nan)))
    ventana = (F.fechas[i_max - 15], F.fechas[i_max + 30])
    nombre_con = "M2 + Nash (calibrado en A)" if args.principal == "calibrar" else "M2 + Nash (eventos de A)"
    if nombre_con in corridas:
        figura(df_sin, corridas[nombre_con], q_obs, F.fechas, ventana,
               f"Mayor creciente de B ({F.fechas[i_max].date()}): M2 con y sin tránsito de Nash", fig / "creciente_B.png")
    escribir_procedencia(res, hip, [sol["_archivo"]], args.prueba,
                         {"estimacion_eventos": {k: (None if isinstance(v, float) and not np.isfinite(v) else v)
                                                 for k, v in est_ev.items()},
                          "estimacion_calibrada": est_cal, "principal": args.principal, "elegido": elegido,
                          "n_eventos_A": len(ev), "n_eventos_B": len(obs_B),
                          "tp_mediano_observado_B_d": float(obs_B["tp_d"].median()) if len(obs_B) else None,
                          "tm_mediano_observado_B_d": float(obs_B["tm_d"].median()) if len(obs_B) else None})
    print(ev.round(3).to_string(index=False))
    print("Desde eventos:", est_ev)
    print("Calibrado en A:", est_cal, f"({r['segundos']:.0f} s)")
    print(tabla.round(4).to_string(index=False))
    if len(obs_B):
        print(f"Eventos de B observados: t_p mediano {obs_B['tp_d'].median():.1f} d, t_m mediano {obs_B['tm_d'].median():.2f} d")
    return 0


if __name__ == "__main__":
    sys.exit(main())
