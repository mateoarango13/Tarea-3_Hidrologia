"""Forzamientos y suelos POR UNIDAD de M4 desde Google Earth Engine (§2, §3.4, §6.0A).

Las unidades se reconstruyen en Earth Engine con los mismos límites de elevación de
comun.LIMITES_UNIDADES sobre el DEM Copernicus GLO-30, dentro del polígono CAMELS-CL. (El DEM
local ASTER de la Tarea 1 no está en Earth Engine. 05_construir_base.py compara las áreas de las
dos versiones.) Para cada imagen se usa UN solo reduceRegion con un reductor agrupado por
unidad (ee.Reducer.mean().group), así que los cinco promedios salen de la misma muestra de
píxeles. Escala de muestreo: ESCALA_M = 1000 m. ERA5-Land (0.1°) se lee con vecino más cercano,
de modo que cada celda pesa según su área dentro de cada unidad.

Productos
  era5land  ECMWF/ERA5_LAND/DAILY_AGGR (Muñoz-Sabater et al., 2021), diario 1980-2020:
            Tmax, Tmin, Tmed, Td, Rs, Rns, Rnl, presión, P total, nevada, SWE, E total, pev y
            las componentes u/v medias del viento a 10 m.
            -> datos/forzamientos/gee/era5land_unidades_<año>.csv (por año, se retoma si se corta)
  imerg     NASA/GPM_L3/IMERG_MONTHLY_V07 (Huffman et al.), mensual 2000-06 a 2020-12, mm/mes.
            Contraste de la distribución espacial de la lluvia (sugerido por §3.4).
            -> datos/forzamientos/gee/imerg_mensual_unidades.csv
  suelos    HiHydroSoil v2.0 (Simons et al., 2020; awesome-gee-community-catalog): wcpf2
            (capacidad de campo, pF 2), wcpf4-2 (marchitez, pF 4.2), wcsat, wcres, alpha, n y
            ksat por profundidad. OpenLandMap (Hengl, 2018): arena, arcilla, carbono orgánico y
            densidad aparente por profundidad.
            -> datos/suelos/gee_hihydrosoil_unidades.csv, gee_openlandmap_unidades.csv
  cobertura ESA WorldCover v200 (2021), fracción por clase y unidad.
            -> datos/unidades/cobertura_worldcover_unidades.csv
  areas     Área de cada unidad según GLO-30 (control frente al ASTER local).
            -> datos/unidades/areas_glo30_gee.csv

Uso
  python codigo/datos/03_descargar_gee_unidades.py --project <id> [--solo era5land imerg ...]
Requiere `earthengine authenticate` y un proyecto de Google Cloud registrado en Earth Engine.
No se guardan credenciales en el repositorio. Si un producto falla tras varios reintentos, el
script se detiene con error: nunca rellena datos.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import FORZ, INSUMOS, LIMITES_UNIDADES, NOMBRES_UNIDADES, SUELOS, UNIDADES  # noqa: E402

ESCALA_M = 1000
GEE_DIR = FORZ / "gee"
ERA5_BANDAS = {
    "temperature_2m_max": "Tmax_C", "temperature_2m_min": "Tmin_C", "temperature_2m": "Tmed_C",
    "dewpoint_temperature_2m": "Td_C",
    "surface_solar_radiation_downwards_sum": "Rs_MJ", "surface_net_solar_radiation_sum": "Rns_MJ",
    "surface_net_thermal_radiation_sum": "Rnl_MJ", "surface_pressure": "Ps_kPa",
    "total_precipitation_sum": "P_mm", "snowfall_sum": "nevada_mm",
    "snow_depth_water_equivalent": "SWE_mm", "total_evaporation_sum": "ET_mm",
    "potential_evaporation_sum": "PEV_mm",
    "u_component_of_wind_10m": "u10_ms", "v_component_of_wind_10m": "v10_ms",
}


def reintentar(fn, *args, n=5):
    for k in range(1, n + 1):
        try:
            return fn(*args)
        except Exception as e:  # timeouts y límites transitorios de Earth Engine
            print(f"    intento {k}/{n} falló: {str(e)[:160]}", flush=True)
            time.sleep(20 * k)
    raise RuntimeError(f"fallo definitivo en {fn.__name__}")


def cuenca_y_unidades():
    g = gpd.read_file(INSUMOS / "cuenca" / "polygon" / "polygon.shp").to_crs(4326)
    cuenca = ee.Geometry(json.loads(g.to_json())["features"][0]["geometry"])
    dem = (ee.ImageCollection("COPERNICUS/DEM/GLO30").filterBounds(cuenca).select("DEM")
           .mosaic().setDefaultProjection("EPSG:4326", None, 30))
    uni = ee.Image(0)
    for k, (z0, z1) in enumerate(zip(LIMITES_UNIDADES[:-1], LIMITES_UNIDADES[1:]), start=1):
        uni = uni.where(dem.gte(z0).And(dem.lt(z1)), k)
    uni = uni.updateMask(uni.gt(0)).clip(cuenca).rename("unidad").toInt()
    return cuenca, uni


def por_unidad(img: ee.Image, uni: ee.Image, cuenca, escala=ESCALA_M) -> ee.Dictionary:
    """Media de cada banda de img en cada unidad, con un reductor agrupado."""
    nb = img.bandNames().size()
    red = ee.Reducer.mean().repeat(nb).group(groupField=nb, groupName="unidad")
    return img.addBands(uni).reduceRegion(red, cuenca, escala, maxPixels=1e10, tileScale=4)


def a_filas(grupos, nombres, extra):
    filas = []
    for gr in grupos:
        fila = dict(extra, unidad=int(gr["unidad"]))
        fila.update({n: v for n, v in zip(nombres, gr["mean"])})
        filas.append(fila)
    return filas


def bajar_era5_anio(cuenca, uni, anio):
    col = (ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR")
           .filterDate(f"{anio}-01-01", f"{anio + 1}-01-01").select(list(ERA5_BANDAS)))

    def f(img):
        return ee.Feature(None, {"fecha": img.date().format("YYYY-MM-dd"),
                                 "g": por_unidad(img, uni, cuenca).get("groups")})

    feats = col.map(f).getInfo()["features"]
    filas = []
    for ft in feats:
        p = ft["properties"]
        filas += a_filas(p["g"], list(ERA5_BANDAS.values()), {"fecha": p["fecha"]})
    df = pd.DataFrame(filas)
    for c in ["Tmax_C", "Tmin_C", "Tmed_C", "Td_C"]:
        df[c] = df[c] - 273.15
    for c in ["Rs_MJ", "Rns_MJ", "Rnl_MJ"]:
        df[c] = df[c] / 1e6
    df["Ps_kPa"] = df["Ps_kPa"] / 1000
    for c in ["P_mm", "nevada_mm", "SWE_mm"]:
        df[c] = df[c] * 1000
    for c in ["ET_mm", "PEV_mm"]:
        df[c] = -df[c] * 1000          # ECMWF: negativo = hacia la atmósfera
    return df


def era5land(cuenca, uni, a0, a1):
    GEE_DIR.mkdir(parents=True, exist_ok=True)
    for anio in range(a0, a1 + 1):
        f = GEE_DIR / f"era5land_unidades_{anio}.csv"
        if f.exists():
            continue
        print(f"ERA5-Land {anio}...", flush=True)
        reintentar(bajar_era5_anio, cuenca, uni, anio).to_csv(f, index=False, float_format="%.5f")


def imerg(cuenca, uni):
    GEE_DIR.mkdir(parents=True, exist_ok=True)
    f = GEE_DIR / "imerg_mensual_unidades.csv"
    if f.exists():
        return
    col = (ee.ImageCollection("NASA/GPM_L3/IMERG_MONTHLY_V07")
           .filterDate("2000-06-01", "2021-01-01").select("precipitation"))

    def g(img):
        # precipitation en mm/h promedio del mes -> mm/mes
        dias = img.date().advance(1, "month").difference(img.date(), "day")
        mm = img.multiply(24).multiply(dias).rename("P_mm_mes")
        return ee.Feature(None, {"mes": img.date().format("YYYY-MM"),
                                 "g": por_unidad(mm, uni, cuenca, 5000).get("groups")})

    feats = reintentar(lambda: col.map(g).getInfo()["features"])
    filas = []
    for ft in feats:
        filas += a_filas(ft["properties"]["g"], ["P_mm_mes"], {"mes": ft["properties"]["mes"]})
    pd.DataFrame(filas).to_csv(f, index=False, float_format="%.3f")
    print(f"IMERG: {len(feats)} meses")


def suelos(cuenca, uni):
    SUELOS.mkdir(parents=True, exist_ok=True)
    f = SUELOS / "gee_hihydrosoil_unidades.csv"
    if not f.exists():
        parcial = SUELOS / "gee_hihydrosoil_parcial"      # una tabla por variable: se retoma si se corta
        parcial.mkdir(exist_ok=True)
        variables = ["wcpf2", "wcpf4-2", "wcsat", "wcres", "alpha", "N", "ksat"]  # 'N' va en mayúscula
        for var in variables:
            fv = parcial / f"{var}.csv"
            if fv.exists():
                continue
            filas = []
            col = ee.ImageCollection(f"projects/sat-io/open-datasets/HiHydroSoilv2_0/{var}")
            ids = reintentar(lambda: col.aggregate_array("system:index").getInfo())
            for i in ids:
                img = col.filter(ee.Filter.eq("system:index", i)).first().toFloat()
                gr = reintentar(lambda: por_unidad(img, uni, cuenca, 250).get("groups").getInfo())
                filas += a_filas(gr, ["valor_bruto"], {"variable": var, "capa": i})
                print(f"  HiHydroSoil {i}", flush=True)
            pd.DataFrame(filas).to_csv(fv, index=False, float_format="%.6f")
        pd.concat([pd.read_csv(parcial / f"{v}.csv") for v in variables]).to_csv(
            f, index=False, float_format="%.6f")
        for v in variables:
            (parcial / f"{v}.csv").unlink()
        parcial.rmdir()
    f = SUELOS / "gee_openlandmap_unidades.csv"
    if not f.exists():
        filas = []
        for var, a in [("arena_pct", "OpenLandMap/SOL/SOL_SAND-WFRACTION_USDA-3A1A1A_M/v02"),
                       ("arcilla_pct", "OpenLandMap/SOL/SOL_CLAY-WFRACTION_USDA-3A1A1A_M/v02"),
                       ("carbono_org_x5gkg", "OpenLandMap/SOL/SOL_ORGANIC-CARBON_USDA-6A1C_M/v02"),
                       ("densidad_ap_x10kgm3", "OpenLandMap/SOL/SOL_BULKDENS-FINEEARTH_USDA-4A1H_M/v02")]:
            img = ee.Image(a).toFloat()
            bandas = reintentar(lambda: img.bandNames().getInfo())
            gr = reintentar(lambda: por_unidad(img, uni, cuenca, 250).get("groups").getInfo())
            for fila in a_filas(gr, bandas, {"variable": var}):
                for b in bandas:
                    filas.append({"variable": var, "unidad": fila["unidad"], "profundidad": b,
                                  "valor_bruto": fila[b]})
            print(f"  OpenLandMap {var}", flush=True)
        pd.DataFrame(filas).to_csv(f, index=False, float_format="%.4f")


def cobertura_y_areas(cuenca, uni):
    f = UNIDADES / "cobertura_worldcover_unidades.csv"
    if not f.exists():
        wc = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map")
        area = ee.Image.pixelArea().divide(1e6)
        red = ee.Reducer.sum().group(groupField=1, groupName="clase").group(groupField=2, groupName="unidad")
        r = reintentar(lambda: area.addBands(wc).addBands(uni).reduceRegion(
            red, cuenca, 100, maxPixels=1e11, tileScale=8).getInfo())
        filas = [{"unidad": int(u["unidad"]), "clase_worldcover": int(c["clase"]), "area_km2": c["sum"]}
                 for u in r["groups"] for c in u["groups"]]
        pd.DataFrame(filas).to_csv(f, index=False, float_format="%.4f")
    f = UNIDADES / "areas_glo30_gee.csv"
    if not f.exists():
        area = ee.Image.pixelArea().divide(1e6)
        red = ee.Reducer.sum().group(groupField=1, groupName="unidad")
        r = reintentar(lambda: area.addBands(uni).reduceRegion(red, cuenca, 30, maxPixels=1e11,
                                                                 tileScale=8).getInfo())
        pd.DataFrame([{"unidad": int(g["unidad"]), "nombre": NOMBRES_UNIDADES[int(g["unidad"]) - 1],
                       "area_km2_glo30": g["sum"]} for g in r["groups"]]).to_csv(f, index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--inicio", type=int, default=1980)
    ap.add_argument("--fin", type=int, default=2020)
    ap.add_argument("--solo", nargs="*", default=["areas", "suelos", "imerg", "era5land"])
    a = ap.parse_args()
    ee.Initialize(project=a.project)
    cuenca, uni = cuenca_y_unidades()
    if "areas" in a.solo:
        cobertura_y_areas(cuenca, uni)
    if "suelos" in a.solo:
        suelos(cuenca, uni)
    if "imerg" in a.solo:
        imerg(cuenca, uni)
    if "era5land" in a.solo:
        era5land(cuenca, uni, a.inicio, a.fin)
    print("Listo.")


if __name__ == "__main__":
    main()
