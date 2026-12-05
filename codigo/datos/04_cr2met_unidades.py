"""CR2MET v2.5 en malla -> series diarias por unidad y de la cuenca (forzamiento principal de M4).

Fuente
  CR2MET v2.5 (Boisier et al., 2018; Centro de Ciencia del Clima y la Resiliencia CR2),
  0.05°, diario, 1960-2021. Zenodo, doi:10.5281/zenodo.7529682, licencia CC BY 4.0.
    CR2MET_pr_v2.5.zip   (2 542 740 551 bytes, md5 9592734a22764e2ed4ad9dc2cd839ed3)
    CR2MET_txn_v2.5.zip  (6 780 991 369 bytes, md5 4f97387b92dd1bed8a9c5c7ffdbf9eb0), opcional
  Es el mismo producto de la Tarea 1 (CAMELS-CL usa CR2MET v2.0), en su versión más reciente:
  así la lluvia de M4a y M4b viene del mismo producto que la de M2.

Ponderación espacial
  Cada celda de CR2MET pesa según el área del DEM ASTER (unidades.tif, 30 m) que cae dentro de
  ella y de cada unidad: w[k, celda] = área de la unidad k dentro de la celda / área de la
  unidad k. Los pesos de cada unidad suman 1. La serie de la cuenca es la suma de las unidades
  ponderada por área, así que sum_k (A_k/A) P_k = P_cuenca por construcción, sin reescalar nada.

Qué hace
  1. Descomprime los .nc de DIR_CRUDOS/cr2met/*.zip (fuera del repositorio) si hace falta.
  2. Recorta la caja de la cuenca, calcula los pesos y agrega por unidad.
  3. Guarda datos/forzamientos/cr2met_v25_unidades_diario.csv (formato largo: fecha, unidad,
     variable) y cr2met_v25_cuenca_diario.csv, más los pesos (cr2met_v25_pesos_celdas.csv) y
     un recorte pequeño en malla (cr2met_v25_recorte_<var>.nc) para que cualquiera pueda
     verificar la agregación sin bajar los 9 GB.

Uso   python codigo/datos/04_cr2met_unidades.py [--crudos <carpeta>]
Si faltan los zip, se detiene con error e indica cómo bajarlos (no inventa datos).
"""
from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DIR_CRUDOS, FORZ, NOMBRES_UNIDADES, UNIDADES, md5  # noqa: E402

MD5_ZIP = {"CR2MET_pr_v2.5.zip": "9592734a22764e2ed4ad9dc2cd839ed3",
           "CR2MET_txn_v2.5.zip": "4f97387b92dd1bed8a9c5c7ffdbf9eb0"}
BYTES_ZIP = {"CR2MET_pr_v2.5.zip": 2_542_740_551, "CR2MET_txn_v2.5.zip": 6_780_991_369}
URL = "https://zenodo.org/records/7529682/files/{}?download=1"
MARGEN = 0.1  # grados alrededor de la cuenca en el recorte


def extraer(carpeta: Path, nombre_zip: str) -> list[Path]:
    z = carpeta / nombre_zip
    if not z.exists():
        return []
    destino = carpeta / z.stem
    if not destino.exists() and z.stat().st_size != BYTES_ZIP[nombre_zip]:
        print(f"AVISO: {nombre_zip} incompleto ({z.stat().st_size:,} de {BYTES_ZIP[nombre_zip]:,} bytes); se omite.")
        return []
    if not destino.exists():
        h = md5(z)
        if h != MD5_ZIP[nombre_zip]:
            sys.exit(f"{nombre_zip}: md5 {h} distinto del publicado en Zenodo ({MD5_ZIP[nombre_zip]})")
        print(f"descomprimiendo {nombre_zip} ...", flush=True)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(destino)
    return sorted(destino.rglob("*.nc"))


def nombres_coords(ds) -> tuple[str, str]:
    lat = next(c for c in ds.coords if c.lower() in ("lat", "latitude", "y"))
    lon = next(c for c in ds.coords if c.lower() in ("lon", "longitude", "x"))
    return lat, lon


def pesos_por_celda(lats: np.ndarray, lons: np.ndarray) -> pd.DataFrame:
    """Área de cada unidad (ASTER 30 m) dentro de cada celda de la malla CR2MET."""
    with rasterio.open(UNIDADES / "unidades.tif") as src:
        uni = src.read(1)
        tr = src.transform
    filas, cols = np.nonzero(uni)
    lat_p = tr.f + tr.e * (filas + 0.5)
    lon_p = tr.c + tr.a * (cols + 0.5)
    # área de píxel por fila (misma fórmula que 02_unidades_espaciales.py)
    r = 6371.0088
    lat_sup = tr.f + tr.e * filas
    a_pix = r ** 2 * np.radians(abs(tr.a)) * np.abs(np.sin(np.radians(lat_sup)) - np.sin(np.radians(lat_sup + tr.e)))
    dlat, dlon = np.median(np.diff(lats)), np.median(np.diff(lons))
    i = np.rint((lat_p - lats[0]) / dlat).astype(int)
    j = np.rint((lon_p - lons[0]) / dlon).astype(int)
    if (i < 0).any() or (i >= len(lats)).any() or (j < 0).any() or (j >= len(lons)).any():
        sys.exit("Hay píxeles de la cuenca fuera del recorte de CR2MET")
    df = pd.DataFrame({"unidad": uni[filas, cols], "i": i, "j": j, "a": a_pix})
    w = df.groupby(["unidad", "i", "j"], as_index=False)["a"].sum()
    w["lat"] = lats[w["i"]]
    w["lon"] = lons[w["j"]]
    w["peso"] = w["a"] / w.groupby("unidad")["a"].transform("sum")
    return w.rename(columns={"a": "area_km2"})


def agregar(archivos: list[Path], variables: list[str], caja) -> tuple[pd.DataFrame, dict]:
    ds = xr.open_mfdataset(archivos, combine="by_coords") if len(archivos) > 1 else xr.open_dataset(archivos[0])
    lat, lon = nombres_coords(ds)
    la0, la1, lo0, lo1 = caja
    sl_lat = slice(la0, la1) if ds[lat][0] < ds[lat][-1] else slice(la1, la0)
    sub = ds.sel({lat: sl_lat, lon: slice(lo0, lo1)})
    sub = sub.sortby(lat)
    recortes = {}
    for v in variables:
        if v not in sub:
            sys.exit(f"variable {v} no está en {archivos[0].name}: {list(sub.data_vars)}")
        recortes[v] = sub[v].load()
    return recortes, (sub[lat].values, sub[lon].values, lat, lon)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crudos", type=Path, default=DIR_CRUDOS / "cr2met")
    a = ap.parse_args()
    FORZ.mkdir(parents=True, exist_ok=True)

    import geopandas as gpd
    u = gpd.read_file(UNIDADES / "unidades.geojson")
    lo0, la0, lo1, la1 = u.total_bounds
    caja = (la0 - MARGEN, la1 + MARGEN, lo0 - MARGEN, lo1 + MARGEN)

    nc_pr = extraer(a.crudos, "CR2MET_pr_v2.5.zip")
    if not nc_pr:
        sys.exit(f"Falta {a.crudos / 'CR2MET_pr_v2.5.zip'}. Bájelo de {URL.format('CR2MET_pr_v2.5.zip')}")
    nc_t = extraer(a.crudos, "CR2MET_txn_v2.5.zip")
    if not nc_t:
        print("AVISO: no está CR2MET_txn_v2.5.zip; se agrega solo la precipitación.")

    largos, pesos = [], None
    for archivos, vars_buscar in [(nc_pr, ["pr"]), (nc_t, ["tmin", "tmax"])]:
        if not archivos:
            continue
        rec, (lats, lons, nlat, nlon) = agregar(archivos, vars_buscar, caja)
        w = pesos_por_celda(lats, lons)
        if pesos is None:
            pesos = w
            w.to_csv(FORZ / "cr2met_v25_pesos_celdas.csv", index=False, float_format="%.6f")
        for v, da in rec.items():
            da = da.sel(time=slice("1979-01-01", "2021-12-31"))
            # la librería netCDF en C no abre rutas con tildes en Windows ("Hidrología"):
            # se escribe en la carpeta de crudos (ruta ASCII) y luego se mueve.
            tmp = a.crudos / f"_tmp_recorte_{v}.nc"
            da.astype("float32").to_netcdf(tmp, encoding={v: {"zlib": True, "complevel": 5}})
            shutil.move(tmp, FORZ / f"cr2met_v25_recorte_{v}.nc")
            tiempo = pd.to_datetime(da["time"].values).normalize()
            x = da.transpose("time", nlat, nlon).values      # (t, i, j)
            for k, g in w.groupby("unidad"):
                serie = (x[:, g["i"].values, g["j"].values] * g["peso"].values).sum(axis=1)
                nan_celdas = np.isnan(x[:, g["i"].values, g["j"].values]).any(axis=1)
                serie[nan_celdas] = np.nan                    # no se rellena ningún faltante
                largos.append(pd.DataFrame({"fecha": tiempo, "unidad": int(k),
                                            "variable": v, "valor": serie}))
            print(f"{v}: {len(tiempo)} días, {tiempo.min().date()} a {tiempo.max().date()}", flush=True)

    larga = pd.concat(largos, ignore_index=True)
    larga["nombre"] = larga["unidad"].map(lambda k: NOMBRES_UNIDADES[k - 1])
    larga.to_csv(FORZ / "cr2met_v25_unidades_diario.csv", index=False, float_format="%.4f")

    areas = pd.read_csv(UNIDADES / "unidades_areas.csv").set_index("unidad")["fraccion_area"]
    ancha = larga.pivot_table(index="fecha", columns=["variable", "unidad"], values="valor")
    cuenca = pd.DataFrame(index=ancha.index)
    for v in ancha.columns.get_level_values(0).unique():
        cuenca[f"{v}_cr2met_v25"] = sum(ancha[(v, k)] * areas[k] for k in areas.index)
    cuenca.index.name = "fecha"
    cuenca.to_csv(FORZ / "cr2met_v25_cuenca_diario.csv", float_format="%.4f")
    print("Listo.")


if __name__ == "__main__":
    main()
