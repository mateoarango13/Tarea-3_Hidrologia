"""Unidades espaciales de M4a/M4b (§3.4): bandas de elevación agrupadas en 5 unidades.

Qué hace
  1. Lee el DEM ASTER GDEM v3 recortado (Tarea 1/2) y el polígono CAMELS-CL de la cuenca.
  2. Enmascara el DEM con el polígono (centro de píxel dentro) y clasifica cada píxel en una
     unidad según LIMITES_UNIDADES de comun.py (decisión D6 de la guía):
        U1 < 2000 m, U2 2000-3000, U3 3000-3500, U4 3500-4000, U5 > 4000 m.
     Las unidades no se superponen y cubren toda la cuenca, como pide §3.4.
  3. Calcula el área de cada píxel en la esfera de radio medio (depende de la latitud de la
     fila), el área de cada unidad y su elevación media, mínima y máxima.
  4. Guarda el raster de unidades, sus polígonos (GeoJSON) y una tabla de áreas.

Verificaciones (verificaciones_unidades.txt)
  - Las áreas de las unidades suman el área del polígono (tolerancia 0.5 %).
  - El área del polígono es coherente con la de CAMELS-CL (4839 km², tolerancia 1 %).
  - La elevación media ponderada reproduce la de la ficha de la Tarea 1 (3181 m, ±20 m).

Entradas  datos/insumos/cuenca/aster_gdem_v3_maipo_recorte.tif, datos/insumos/cuenca/polygon/
Salidas   datos/unidades/unidades.tif, unidades.geojson, unidades_areas.csv,
          verificaciones_unidades.txt
Uso       python codigo/datos/02_unidades_espaciales.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features
from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (AREA_KM2, INSUMOS, LIMITES_UNIDADES, NOMBRES_UNIDADES, UNIDADES,  # noqa: E402
                   Z_MEDIA_M)

R_TIERRA_KM = 6371.0088  # radio medio (IUGG)


def area_pixeles_km2(transform, alto: int, ancho: int) -> np.ndarray:
    """Área de cada píxel de una malla lat-lon regular [km²], exacta en la esfera."""
    dlon = np.radians(abs(transform.a))
    lat_sup = transform.f + transform.e * np.arange(alto)          # borde superior de cada fila
    lat_inf = lat_sup + transform.e
    franja = R_TIERRA_KM ** 2 * dlon * np.abs(np.sin(np.radians(lat_sup)) - np.sin(np.radians(lat_inf)))
    return np.repeat(franja[:, None], ancho, axis=1)


def main() -> None:
    UNIDADES.mkdir(parents=True, exist_ok=True)
    poly = gpd.read_file(INSUMOS / "cuenca" / "polygon" / "polygon.shp").to_crs(4326)
    with rasterio.open(INSUMOS / "cuenca" / "aster_gdem_v3_maipo_recorte.tif") as src:
        if src.crs is None or src.crs.to_epsg() != 4326:
            sys.exit(f"El DEM debe estar en EPSG:4326 (está en {src.crs})")
        dem = src.read(1).astype(float)
        if src.nodata is not None:
            dem[dem == src.nodata] = np.nan
        perfil = src.profile
        tr = src.transform

    dentro = features.geometry_mask(poly.geometry, out_shape=dem.shape, transform=tr, invert=True)
    if np.isnan(dem[dentro]).any():
        sys.exit(f"El DEM tiene {np.isnan(dem[dentro]).sum()} píxeles sin dato dentro de la cuenca")
    apix = area_pixeles_km2(tr, *dem.shape)

    uni = np.zeros(dem.shape, dtype=np.uint8)              # 0 = fuera de la cuenca
    for k, (z0, z1) in enumerate(zip(LIMITES_UNIDADES[:-1], LIMITES_UNIDADES[1:]), start=1):
        uni[dentro & (dem >= z0) & (dem < z1)] = k
    if (uni[dentro] == 0).any():
        sys.exit("Hay píxeles de la cuenca fuera de los límites de elevación de las unidades")

    filas = []
    for k, nombre in enumerate(NOMBRES_UNIDADES, start=1):
        m = uni == k
        a = apix[m].sum()
        filas.append({"unidad": k, "nombre": nombre,
                      "z_inf_m": LIMITES_UNIDADES[k - 1], "z_sup_m": LIMITES_UNIDADES[k],
                      "area_km2": a, "fraccion_area": np.nan,
                      "z_media_m": float((dem[m] * apix[m]).sum() / a),
                      "z_min_m": float(dem[m].min()), "z_max_m": float(dem[m].max()),
                      "n_pixeles": int(m.sum())})
    tab = pd.DataFrame(filas)
    a_total = tab["area_km2"].sum()
    tab["fraccion_area"] = tab["area_km2"] / a_total
    tab.to_csv(UNIDADES / "unidades_areas.csv", index=False, float_format="%.4f")

    perfil.update(dtype="uint8", nodata=0, count=1, compress="deflate")
    with rasterio.open(UNIDADES / "unidades.tif", "w", **perfil) as dst:
        dst.write(uni, 1)

    geoms = [(shape(g), int(v)) for g, v in features.shapes(uni, mask=uni > 0, transform=tr)]
    gdf = gpd.GeoDataFrame({"unidad": [v for _, v in geoms]}, geometry=[g for g, _ in geoms], crs=4326)
    gdf = gdf.dissolve(by="unidad").reset_index()
    gdf["nombre"] = gdf["unidad"].map(dict(zip(tab["unidad"], tab["nombre"])))
    gdf = gdf.merge(tab[["unidad", "area_km2", "z_media_m"]], on="unidad")
    gdf.to_file(UNIDADES / "unidades.geojson", driver="GeoJSON")

    a_poly = poly.to_crs("+proj=laea +lat_0=-33.7 +lon_0=-70.1 +datum=WGS84").area.sum() / 1e6
    z_med = float((tab["z_media_m"] * tab["area_km2"]).sum() / a_total)
    chequeos = [
        ("suma de áreas de unidades vs área del polígono", a_total, a_poly, abs(a_total / a_poly - 1) < 0.005),
        ("área del polígono vs área CAMELS-CL", a_poly, AREA_KM2, abs(a_poly / AREA_KM2 - 1) < 0.01),
        ("elevación media ponderada vs ficha Tarea 1", z_med, Z_MEDIA_M, abs(z_med - Z_MEDIA_M) < 20),
    ]
    lineas = ["Verificaciones de 02_unidades_espaciales.py", ""]
    for txt, a, b, ok in chequeos:
        lineas.append(f"{'OK   ' if ok else 'FALLA'} {txt}: {a:.2f} frente a {b:.2f}")
    lineas += ["", tab.to_string(index=False, float_format=lambda x: f"{x:.3f}")]
    (UNIDADES / "verificaciones_unidades.txt").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    if not all(c[-1] for c in chequeos):
        sys.exit("Alguna verificación FALLÓ")


if __name__ == "__main__":
    main()
