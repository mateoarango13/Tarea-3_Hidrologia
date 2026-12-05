"""Base de datos final de la Tarea 3: series diarias de la cuenca y por unidad, suelos y nieve.

Qué hace
  A. Cuenca, diario (datos/base/cuenca_diario.csv)
     - P: CR2MET v2.0 (CAMELS-CL, la de las Tareas 1 y 2) y CR2MET v2.5 (04_cr2met_unidades.py),
       si existe. La columna P_mm es la recomendada para los modelos (ver METADATOS.md).
     - T: Tmax, Tmin y Tmed de CR2MET (v2.5 si existe la malla de temperatura; si no, v2.0).
     - ETp: ETo FAO-56 diaria de la Tarea 2 (decisión D5) y PET Hargreaves de CAMELS-CL.
     - Caudal: Q en m³/s (DGA) y q = 86.4·Q/A en mm/d. Se recalcula y se compara con el Q_mm de
       la base de la Tarea 2. Los días sin caudal quedan vacíos y q_valido = 0: NUNCA se rellenan.
     - Validación: SWE de CAMELS-CL, ET real y SWE de ERA5-Land.
  B. Unidades, diario (datos/base/unidades_diario.csv, formato largo fecha-unidad)
     - P_mm: CR2MET v2.5 por unidad (04); P_era5_mm de ERA5-Land como contraste.
     - Temperatura: CR2MET v2.5 por unidad si existe. Si no, T de CR2MET de la cuenca + la anomalía
       espacial de ERA5-Land (T_era5_unidad − T_era5_cuenca). La media ponderada por área
       reproduce la T de la cuenca y conserva el gradiente con la elevación. Queda
       documentado en la columna fuente_T.
     - ETo_mm: FAO-56 por unidad (mismo módulo y mismas decisiones que la Tarea 2) con la
       meteorología de ERA5-Land de cada unidad y su elevación media. El viento de cada unidad
       es el de la cuenca de la Tarea 2 (magnitud horaria) × |v̄_unidad| / |v̄_cuenca| de las
       componentes medias diarias.
  C. Suelos por unidad (datos/base/suelos_unidades.csv y suelos_unidades_por_capa.csv)
     HiHydroSoil v2.0 (× 0.0001): θ_FC (pF2), θ_WP (pF4.2), θs, θr, α, n, Ks por capa. AWC por capa
     = (θ_FC − θ_WP)·Δz y acumulada a 1 m y 2 m. Textura OpenLandMap y clase USDA.
  D. Nieve y glaciares por unidad (datos/base/nieve_modis_unidades_mensual.csv,
     glaciares_unidades.csv): fracción de nieve MOD10A1 de la Tarea 2 (bandas de 500 m
     agrupadas en unidades, ponderadas por área) y área de glaciar GLIMS por unidad.

Las verificaciones se escriben en datos/base/verificaciones_base.txt. Si alguna falla, el script
se detiene con código de error.

Uso   python codigo/datos/05_construir_base.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (AREA_KM2, BASE, FIN, FORZ, INICIO, INSUMOS, LIMITES_UNIDADES,  # noqa: E402
                   NOMBRES_UNIDADES, SUELOS, UNIDADES)

sys.path.insert(0, str(INSUMOS / "tarea2_eto"))
import fao56  # noqa: E402  (copia congelada del módulo de la Tarea 2)

VERIF: list[tuple[str, bool]] = []


def chequear(texto: str, ok: bool) -> None:
    VERIF.append((texto, bool(ok)))
    print(f"{'OK   ' if ok else 'FALLA'} {texto}", flush=True)


# ---------------------------------------------------------------- A. cuenca
def base_cuenca() -> pd.DataFrame:
    b = pd.read_csv(INSUMOS / "tarea2_base" / "base_diaria_punto1.csv", parse_dates=["date"])
    b = b.rename(columns={"date": "fecha"}).set_index("fecha")
    eto = pd.read_csv(INSUMOS / "tarea2_eto" / "eto_fao56_diaria.csv", parse_dates=["date"]).set_index("date")

    c = pd.DataFrame(index=pd.date_range(INICIO, FIN, freq="D", name="fecha"))
    c["P_cr2met_v20_mm"] = b["P_cr2met_mm"]
    c["Tmax_cr2met_v20_C"] = b["Tmax_cr2met_C"]
    c["Tmin_cr2met_v20_C"] = b["Tmin_cr2met_C"]
    c["ETo_fao56_mm"] = eto["eto"]
    c["PET_harg_camels_mm"] = b["PET_harg_camels_mm"]
    c["Q_m3s"] = b["Q_m3s"]
    c["q_mm"] = 86.4 * c["Q_m3s"] / AREA_KM2
    c["q_valido"] = c["q_mm"].notna().astype(int)
    c["SWE_camels_mm"] = b["SWE_camels_mm"]
    c["ET_era5_mm"] = b["ET_era5_mm"]
    c["ws10_era5_ms"] = b["ws10_era5_ms"]

    v25 = FORZ / "cr2met_v25_cuenca_diario.csv"
    if v25.exists():
        x = pd.read_csv(v25, parse_dates=["fecha"]).set_index("fecha")
        c["P_cr2met_v25_mm"] = x["pr_cr2met_v25"]
        if "tmax_cr2met_v25" in x:
            c["Tmax_cr2met_v25_C"] = x["tmax_cr2met_v25"]
            c["Tmin_cr2met_v25_C"] = x["tmin_cr2met_v25"]
    c["P_mm"] = c["P_cr2met_v25_mm"] if "P_cr2met_v25_mm" in c else c["P_cr2met_v20_mm"]
    tv = "v25" if "Tmax_cr2met_v25_C" in c else "v20"
    c["Tmax_C"], c["Tmin_C"] = c[f"Tmax_cr2met_{tv}_C"], c[f"Tmin_cr2met_{tv}_C"]
    c["Tmed_C"] = 0.5 * (c["Tmax_C"] + c["Tmin_C"])
    c["ETp_mm"] = c["ETo_fao56_mm"]

    # --- verificaciones de la cuenca
    dif = (c["q_mm"] - b["Q_mm"].reindex(c.index)).abs().max()
    chequear(f"q = 86.4·Q/A reproduce el Q_mm de la Tarea 2 (máx. dif. {dif:.2e} mm)", dif < 1e-4)
    d0 = c.loc["2000-07-01"]
    a_mano = 86.4 * d0["Q_m3s"] / 4839.047
    chequear(f"conversión a mano 2000-07-01: Q={d0['Q_m3s']:.3f} m³/s -> {a_mano:.4f} mm/d "
             f"(base {d0['q_mm']:.4f})", abs(a_mano - d0["q_mm"]) < 1e-9)
    chequear(f"fechas continuas {INICIO} a {FIN} ({len(c)} días, sin duplicados)",
             c.index.is_unique and len(c) == (pd.Timestamp(FIN) - pd.Timestamp(INICIO)).days + 1)
    chequear(f"P y ETo sin faltantes en el periodo (P: {c['P_mm'].isna().sum()}, "
             f"ETo: {c['ETo_fao56_mm'].isna().sum()})",
             c["P_mm"].isna().sum() == 0 and c["ETo_fao56_mm"].isna().sum() == 0)
    chequear(f"caudal no rellenado: {int((c['q_valido'] == 0).sum())} días sin dato quedan vacíos",
             c["q_mm"].isna().sum() == (c["q_valido"] == 0).sum())
    chequear("sin valores negativos en P, ETo ni Q",
             (c[["P_mm", "ETo_fao56_mm", "Q_m3s"]].min() >= 0).all())
    if "P_cr2met_v25_mm" in c:
        anual = c[["P_cr2met_v20_mm", "P_cr2met_v25_mm"]].resample("YS").sum().loc["1980":"2019"]
        r = anual.corr().iloc[0, 1]
        sesgo = anual.mean()
        chequear(f"P anual CR2MET v2.5 vs v2.0: r = {r:.3f}, medias {sesgo.iloc[1]:.0f} y "
                 f"{sesgo.iloc[0]:.0f} mm/año (se reporta, no se corrige)", r > 0.8)
    return c


# ---------------------------------------------------------------- B. unidades
def era5_unidades() -> pd.DataFrame | None:
    arch = sorted((FORZ / "gee").glob("era5land_unidades_*.csv"))
    if not arch:
        return None
    e = pd.concat([pd.read_csv(f, parse_dates=["fecha"]) for f in arch], ignore_index=True)
    return e.sort_values(["fecha", "unidad"])


def base_unidades(c: pd.DataFrame) -> pd.DataFrame | None:
    areas = pd.read_csv(UNIDADES / "unidades_areas.csv").set_index("unidad")
    w = areas["fraccion_area"]
    e = era5_unidades()
    cr = FORZ / "cr2met_v25_unidades_diario.csv"
    if e is None or not cr.exists():
        print("AVISO: faltan ERA5-Land por unidad o CR2MET v2.5 por unidad; no se arma la base por unidad")
        return None
    x = pd.read_csv(cr, parse_dates=["fecha"]).pivot_table(index=["fecha", "unidad"],
                                                           columns="variable", values="valor")
    u = e.set_index(["fecha", "unidad"]).join(x, how="left")
    u = u.loc[pd.IndexSlice[pd.Timestamp(INICIO):pd.Timestamp(FIN), :], :]

    # media ponderada por área de una columna de ERA5 sobre las unidades, por día
    def media_cuenca(col):
        return (u[col].unstack("unidad") * w).sum(axis=1)

    out = pd.DataFrame(index=u.index)
    out["P_mm"] = u["pr"]
    out["P_era5_mm"] = u["P_mm"]
    if "tmax" in u:
        out["Tmax_C"], out["Tmin_C"], fuente = u["tmax"], u["tmin"], "CR2MET v2.5 por unidad"
    else:
        fuente = "CR2MET cuenca + anomalía espacial de ERA5-Land"
        for v, col in [("Tmax_C", "Tmax_C"), ("Tmin_C", "Tmin_C")]:
            anom = u[col].unstack("unidad").sub(media_cuenca(col), axis=0)
            out[v] = anom.add(c[v].reindex(anom.index), axis=0).stack()
    out["Tmed_C"] = 0.5 * (out["Tmax_C"] + out["Tmin_C"])
    out["fuente_T"] = fuente

    # ETo FAO-56 por unidad
    um = np.hypot(u["u10_ms"], u["v10_ms"])
    um_cuenca = (um.unstack("unidad") * w).sum(axis=1)
    factor = c["ws10_era5_ms"].reindex(um_cuenca.index) / um_cuenca
    ws10 = um.unstack("unidad").mul(factor, axis=0).stack()
    u2 = fao56.u2_desde_uz(ws10, 10.0)
    ea = fao56.e_sat(u["Td_C"])
    fechas = u.index.get_level_values("fecha")
    z = u.index.get_level_values("unidad").map(areas["z_media_m"]).to_numpy()
    gdf = gpd.read_file(UNIDADES / "unidades.geojson").set_index("unidad")
    lat_u = gdf.to_crs("+proj=laea +lat_0=-33.7 +lon_0=-70.1").centroid.to_crs(4326).y
    lat = u.index.get_level_values("unidad").map(lat_u).to_numpy()
    r = fao56.eto_terminos(u["Tmax_C"].to_numpy(), u["Tmin_C"].to_numpy(), ea.to_numpy(),
                           u["Rs_MJ"].to_numpy(), u2.reindex(u.index).to_numpy(),
                           fechas.dayofyear.to_numpy(), lat, z)
    out["ETo_mm"] = r["eto"]
    out["SWE_era5_mm"] = u["SWE_mm"]
    out["nevada_era5_mm"] = u["nevada_mm"]
    out["ET_era5_mm"] = u["ET_mm"]

    # --- verificaciones por unidad
    cuenca_P = (out["P_mm"].unstack("unidad") * w).sum(axis=1)
    dif = (cuenca_P - c["P_mm"].reindex(cuenca_P.index)).abs().max()
    chequear(f"Σ (A_k/A)·P_k reproduce P_mm de la cuenca (máx. dif. {dif:.2e} mm)", dif < 1e-3)
    cuenca_T = (out["Tmed_C"].unstack("unidad") * w).sum(axis=1)
    dif = (cuenca_T - c["Tmed_C"].reindex(cuenca_T.index)).abs().max()
    chequear(f"Σ (A_k/A)·T_k reproduce Tmed de la cuenca (máx. dif. {dif:.2e} °C)", dif < 0.05)
    tm = out["Tmed_C"].groupby("unidad").mean()
    chequear(f"T media decrece con la elevación de U1 a U5 ({', '.join(f'{v:.1f}' for v in tm)} °C)",
             (np.diff(tm.to_numpy()) < 0).all())
    eto_c = (out["ETo_mm"].unstack("unidad") * w).sum(axis=1)
    rel = eto_c.mean() / c["ETo_fao56_mm"].reindex(eto_c.index).mean() - 1
    chequear(f"ETo ponderada de unidades vs ETo de cuenca de la Tarea 2: {100 * rel:+.1f} % "
             f"(no es idéntica: FAO-56 no es lineal y la elevación cambia por unidad)", abs(rel) < 0.15)
    chequear("sin faltantes en P, T y ETo por unidad",
             out[["P_mm", "Tmax_C", "Tmin_C", "ETo_mm"]].isna().sum().sum() == 0)
    chequear("ETo por unidad no negativa", (out["ETo_mm"] >= -1e-9).all())
    out["nombre"] = out.index.get_level_values("unidad").map(lambda k: NOMBRES_UNIDADES[k - 1])
    return out


# ---------------------------------------------------------------- C. suelos
PROF_HHS = {"0-5cm": (0, 50), "5-15cm": (50, 150), "15-30cm": (150, 300), "30-60cm": (300, 600),
            "60-100cm": (600, 1000), "100-200cm": (1000, 2000)}          # mm
PROF_OLM = {"b0": "0-5cm", "b10": "5-15cm", "b30": "15-30cm", "b60": "30-60cm",
            "b100": "60-100cm", "b200": "100-200cm"}   # OpenLandMap: profundidad estándar más cercana


def clase_usda(arena, arcilla):
    """Clase textural USDA desde % arena y % arcilla (limo = 100 − ambos)."""
    limo = 100 - arena - arcilla
    if limo + 1.5 * arcilla < 15: return "Sand"
    if limo + 1.5 * arcilla < 30: return "Loamy sand"
    if (7 <= arcilla < 20 and arena > 52 and limo + 2 * arcilla >= 30) or (arcilla < 7 and limo < 50 and limo + 2 * arcilla >= 30): return "Sandy loam"
    if 7 <= arcilla < 27 and 28 <= limo < 50 and arena <= 52: return "Loam"
    if (limo >= 50 and 12 <= arcilla < 27) or (50 <= limo < 80 and arcilla < 12): return "Silt loam"
    if limo >= 80 and arcilla < 12: return "Silt"
    if 20 <= arcilla < 35 and limo < 28 and arena > 45: return "Sandy clay loam"
    if 27 <= arcilla < 40 and 20 < arena <= 45: return "Clay loam"
    if 27 <= arcilla < 40 and arena <= 20: return "Silty clay loam"
    if arcilla >= 35 and arena > 45: return "Sandy clay"
    if arcilla >= 40 and limo >= 40: return "Silty clay"
    return "Clay"


def base_suelos() -> None:
    fh, fo = SUELOS / "gee_hihydrosoil_unidades.csv", SUELOS / "gee_openlandmap_unidades.csv"
    if not (fh.exists() and fo.exists()):
        print("AVISO: faltan los suelos de Earth Engine; no se arma la tabla de suelos")
        return
    h = pd.read_csv(fh)
    h["capa"] = h["capa"].str.extract(r"_(\d+-\d+cm)_")[0]
    h["valor"] = h["valor_bruto"] * 1e-4               # HiHydroSoil v2.0: entero × 0.0001
    p = h.pivot_table(index=["unidad", "capa"], columns="variable", values="valor").reset_index()
    p["z_sup_mm"] = p["capa"].map(lambda k: PROF_HHS[k][0])
    p["z_inf_mm"] = p["capa"].map(lambda k: PROF_HHS[k][1])
    p["dz_mm"] = p["z_inf_mm"] - p["z_sup_mm"]
    p = p.rename(columns={"wcpf2": "theta_FC", "wcpf4-2": "theta_WP", "wcsat": "theta_s",
                          "wcres": "theta_r", "ksat": "Ks_cm_dia"})
    p["AWC_capa_mm"] = (p["theta_FC"] - p["theta_WP"]) * p["dz_mm"]

    o = pd.read_csv(fo)
    o["capa"] = o["profundidad"].map(PROF_OLM)
    op = o.pivot_table(index=["unidad", "capa"], columns="variable", values="valor_bruto").reset_index()
    p = p.merge(op, on=["unidad", "capa"], how="left")
    p["limo_pct"] = 100 - p["arena_pct"] - p["arcilla_pct"]
    p["clase_usda"] = [clase_usda(a, c) for a, c in zip(p["arena_pct"], p["arcilla_pct"])]
    p = p.sort_values(["unidad", "z_sup_mm"])
    p.to_csv(BASE / "suelos_unidades_por_capa.csv", index=False, float_format="%.4f")

    filas = []
    for k, g in p.groupby("unidad"):
        g1 = g[g["z_inf_mm"] <= 1000]
        filas.append({"unidad": k, "nombre": NOMBRES_UNIDADES[k - 1],
                      "AWC_0_1m_mm": g1["AWC_capa_mm"].sum(), "AWC_0_2m_mm": g["AWC_capa_mm"].sum(),
                      "theta_FC_0_1m": np.average(g1["theta_FC"], weights=g1["dz_mm"]),
                      "theta_WP_0_1m": np.average(g1["theta_WP"], weights=g1["dz_mm"]),
                      "theta_s_0_1m": np.average(g1["theta_s"], weights=g1["dz_mm"]),
                      "Ks_0_1m_cm_dia_geom": float(np.exp(np.average(np.log(g1["Ks_cm_dia"].clip(lower=1e-6)), weights=g1["dz_mm"]))),
                      "arena_0_1m_pct": np.average(g1["arena_pct"], weights=g1["dz_mm"]),
                      "arcilla_0_1m_pct": np.average(g1["arcilla_pct"], weights=g1["dz_mm"]),
                      "clase_usda_0_30cm": g[g["z_inf_mm"] <= 300]["clase_usda"].mode().iloc[0]})
    s = pd.DataFrame(filas)
    s.to_csv(BASE / "suelos_unidades.csv", index=False, float_format="%.4f")
    chequear("HiHydroSoil escalado (× 0.0001) dentro de rangos físicos: 0 < θ_WP < θ_FC < θ_s < 1",
             ((p["theta_WP"] > 0) & (p["theta_WP"] < p["theta_FC"]) & (p["theta_FC"] < p["theta_s"])
              & (p["theta_s"] < 1)).all())
    chequear(f"textura OpenLandMap suma ≤ 100 % (máx. arena+arcilla {(p['arena_pct'] + p['arcilla_pct']).max():.1f})",
             ((p["arena_pct"] + p["arcilla_pct"]) <= 100).all())
    print(s.to_string(index=False, float_format=lambda v: f"{v:.3f}"))


# ---------------------------------------------------------------- D. nieve y glaciares
def base_nieve() -> None:
    m = pd.read_csv(INSUMOS / "tarea2_nieve" / "nieve_mod10a1_mensual_bandas.csv")
    bandas = pd.read_csv(INSUMOS / "tarea2_espacial" / "bandas_elevacion_area.csv")
    bandas["z_inf"] = bandas["banda_m"].str.split("-").str[0].astype(int)
    bandas["unidad"] = np.searchsorted(LIMITES_UNIDADES, bandas["z_inf"], side="right")
    col_banda = next(cn for cn in m.columns if "banda" in cn.lower())
    col_val = [cn for cn in m.columns if cn not in (col_banda,) and m[cn].dtype.kind == "f"]
    col_t = next(cn for cn in m.columns if cn.lower() in ("mes", "fecha", "date", "month"))
    mm = m.merge(bandas[["banda", "area_km2", "unidad"]], left_on=col_banda, right_on="banda")
    filas = []
    for (t, k), g in mm.groupby([col_t, "unidad"]):
        fila = {"mes": t, "unidad": int(k)}
        for v in col_val:
            ok = g[v].notna()
            fila[v] = np.average(g.loc[ok, v], weights=g.loc[ok, "area_km2"]) if ok.any() else np.nan
        filas.append(fila)
    pd.DataFrame(filas).to_csv(BASE / "nieve_modis_unidades_mensual.csv", index=False, float_format="%.4f")

    gl = gpd.read_file(INSUMOS / "tarea2_nieve" / "glaciares_glims_maipo.geojson").to_crs(4326)
    if "src_date" in gl and "glac_id" in gl:
        gl = gl.sort_values("src_date").drop_duplicates("glac_id", keep="last")  # contorno más reciente
    u = gpd.read_file(UNIDADES / "unidades.geojson")
    proj = "+proj=laea +lat_0=-33.7 +lon_0=-70.1 +datum=WGS84"
    inter = gpd.overlay(gl[["geometry"]].to_crs(proj), u[["unidad", "geometry"]].to_crs(proj),
                        how="intersection")
    inter["area_km2"] = inter.area / 1e6
    g = inter.groupby("unidad")["area_km2"].sum().reindex(range(1, 6), fill_value=0.0)
    a = pd.read_csv(UNIDADES / "unidades_areas.csv").set_index("unidad")["area_km2"]
    out = pd.DataFrame({"unidad": g.index, "nombre": NOMBRES_UNIDADES,
                        "area_glaciar_km2": g.values, "fraccion_glaciar": (g / a).values})
    out.to_csv(BASE / "glaciares_unidades.csv", index=False, float_format="%.4f")
    frac = g.sum() / a.sum()
    chequear(f"glaciares GLIMS en la cuenca: {g.sum():.0f} km² ({100 * frac:.1f} %; CAMELS-CL dice 7.2 %)",
             0.02 < frac < 0.15)


def main() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    c = base_cuenca()
    c.to_csv(BASE / "cuenca_diario.csv", float_format="%.5f")
    u = base_unidades(c)
    if u is not None:
        u.to_csv(BASE / "unidades_diario.csv", float_format="%.5f")
    base_suelos()
    base_nieve()
    lineas = ["Verificaciones de 05_construir_base.py", ""]
    lineas += [f"{'OK   ' if ok else 'FALLA'} {t}" for t, ok in VERIF]
    (BASE / "verificaciones_base.txt").write_text("\n".join(lineas), encoding="utf-8")
    if not all(ok for _, ok in VERIF):
        sys.exit("Alguna verificación FALLÓ (ver datos/base/verificaciones_base.txt)")
    print("Listo.")


if __name__ == "__main__":
    main()
