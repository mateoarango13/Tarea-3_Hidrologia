"""Copia congelada de los insumos de las Tareas 1 y 2 que usa la Tarea 3 (§2 del enunciado).

Qué hace
  Copia a datos/insumos/ los archivos de las entregas anteriores que la Tarea 3 reutiliza, sin
  modificarlos, y escribe datos/insumos/manifiesto_insumos.csv con origen, destino, tamaño y
  md5 de cada archivo (auditoría §3B.3: "registren fuente, fecha y suma de verificación").
  Comprueba que el md5 de la copia sea igual al del original; si un archivo falta, se detiene
  con error (no se reemplaza por nada).

Entradas  ../Tarea 1/ y ../Tarea2/ (carpetas hermanas del repositorio).
Salidas   datos/insumos/<grupo>/..., datos/insumos/manifiesto_insumos.csv

Uso       python codigo/datos/01_copiar_insumos.py
Solo hace falta correrlo una vez: el ZIP de la entrega ya lleva las copias.
"""
from __future__ import annotations

import csv
import shutil
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import INSUMOS, RAIZ, T1, T2, md5  # noqa: E402

D2 = "datos/punto1"
P2 = "productos/punto1"
# (tarea, ruta en la tarea de origen, carpeta destino en datos/insumos, para qué se usa)
ARCHIVOS = [
    # --- Cuenca y delimitación
    ("T2", f"{D2}/tarea1/polygon/polygon.shp", "cuenca/polygon", "polígono CAMELS-CL de la cuenca"),
    ("T2", f"{D2}/tarea1/polygon/polygon.shx", "cuenca/polygon", "polígono (índice)"),
    ("T2", f"{D2}/tarea1/polygon/polygon.dbf", "cuenca/polygon", "polígono (atributos)"),
    ("T2", f"{D2}/tarea1/polygon/polygon.prj", "cuenca/polygon", "polígono (proyección)"),
    ("T2", f"{D2}/tarea1/catchment_attributes.csv", "cuenca", "atributos CAMELS-CL (área, nieve, embalse, derechos)"),
    ("T2", f"{D2}/dem/aster_gdem_v3_maipo_recorte.tif", "cuenca", "DEM ASTER GDEM v3 recortado (unidades M4)"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_1_10_ficha_cuenca.csv", "cuenca", "ficha de la cuenca (Tarea 1)"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_1_12_hipsometria.csv", "cuenca", "hipsometría (Tarea 1)"),
    # --- Series diarias de la cuenca (forzamiento y evaluación)
    ("T2", f"{D2}/base/base_diaria_punto1.csv", "tarea2_base", "base diaria integrada 1980-2020 (P, T, Q, ERA5-Land, PET, SWE)"),
    ("T2", f"{D2}/base/base_mensual_punto1.csv", "tarea2_base", "base mensual (TerraClimate, ERA5-Land CDS, GLEAM)"),
    ("T2", f"{D2}/base/diccionario_variables.csv", "tarea2_base", "diccionario de columnas"),
    ("T2", f"{D2}/base/verificaciones_base.txt", "tarea2_base", "pruebas de la base (Tarea 2)"),
    ("T2", f"{D2}/tarea1/q_m3s_day.csv", "camels_cl", "caudal diario DGA original (CAMELS-CL)"),
    ("T2", f"{D2}/tarea1/precip_cr2met_day.csv", "camels_cl", "P CR2MET v2.0 diaria original (CAMELS-CL)"),
    ("T2", f"{D2}/camels_cl_5710001/swe_day.csv", "camels_cl", "SWE diario CAMELS-CL (validación de la nieve)"),
    ("T2", f"{D2}/camels_cl_5710001/pet_hargreaves_day.csv", "camels_cl", "PET Hargreaves CAMELS-CL (alternativa de ETp)"),
    ("T1", "datos_pesados_ignorados/camels_cl_5710001/cons_sf_wr_year.csv", "camels_cl", "derechos de agua superficial por año (regulación)"),
    ("T1", "datos_pesados_ignorados/camels_cl_5710001/cons_gw_wr_year.csv", "camels_cl", "derechos de agua subterránea por año (regulación)"),
    # --- Control de calidad de la Tarea 1
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_1_3_control_calidad.csv", "referencia_tarea1", "control de calidad Tarea 1"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_1_7_disponibilidad_diaria_mensual.csv", "referencia_tarea1", "disponibilidad diaria (faltantes)"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_1_8_resumen_faltantes_diarios.csv", "referencia_tarea1", "resumen de faltantes"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_3_6_balance_anual.csv", "referencia_tarea1", "balance anual Tarea 1"),
    ("T2", f"{D2}/tablas_referencia_tarea1/tabla_3_6_balance_resumen.csv", "referencia_tarea1", "balance resumen Tarea 1"),
    # --- Demanda atmosférica (Tarea 2, 1.1)
    ("T2", f"{P2}/demanda/eto_fao56_diaria.csv", "tarea2_eto", "ETo FAO-56 diaria de la cuenca (ETp de los modelos)"),
    ("T2", f"{P2}/demanda/eto_fao56_mensual.csv", "tarea2_eto", "ETo FAO-56 mensual"),
    ("T2", f"{P2}/demanda/eto_fao56_climatologia.csv", "tarea2_eto", "ETo climatología"),
    ("T2", f"{P2}/demanda/eto_variante_t_cr2met_mensual.csv", "tarea2_eto", "ETo con T de CR2MET (banda de incertidumbre)"),
    ("T2", "codigo/punto1/fao56.py", "tarea2_eto", "módulo FAO-56 (ETo por unidad)"),
    # --- Balance, ET real y Budyko (Tarea 2, 1.2 y 1.3)
    ("T2", f"{P2}/et_real/balance_largo_plazo.csv", "tarea2_balance", "balance de largo plazo"),
    ("T2", f"{P2}/et_real/balance_anual.csv", "tarea2_balance", "balance anual"),
    ("T2", f"{P2}/et_real/productos_et_resumen.csv", "tarea2_balance", "ET real por producto"),
    ("T2", f"{P2}/et_real/productos_et_climatologia.csv", "tarea2_balance", "ET real climatología"),
    ("T2", f"{P2}/budyko/budyko_ajuste.csv", "tarea2_balance", "Budyko-Fu (omega)"),
    ("T2", f"{P2}/budyko/budyko_anual.csv", "tarea2_balance", "Budyko anual"),
    ("T2", f"{P2}/budyko/elasticidad.csv", "tarea2_balance", "elasticidad P-Q"),
    ("T2", f"{P2}/budyko/regimen_mensual.csv", "tarea2_balance", "régimen mensual"),
    ("T2", f"{D2}/gleam/gleam4.3a_maipo_mensual_1980_2020.csv", "tarea2_balance", "GLEAM v4.3a E y Ep de la cuenca"),
    ("T2", f"{D2}/terraclimate/terraclimate_maipo_mensual_1980_2020.csv", "tarea2_balance", "TerraClimate de la cuenca"),
    # --- Nieve y glaciares (Tarea 2, 1.5)
    ("T2", f"{P2}/nieve/nieve_climatologia.csv", "tarea2_nieve", "climatología de nieve"),
    ("T2", f"{P2}/nieve/nieve_por_banda.csv", "tarea2_nieve", "nieve por banda de elevación"),
    ("T2", f"{P2}/nieve/nieve_anual.csv", "tarea2_nieve", "nieve anual"),
    ("T2", f"{D2}/opcionales_gee/nieve_mod10a1_mensual.csv", "tarea2_nieve", "MODIS MOD10A1 fracción de nieve mensual"),
    ("T2", f"{D2}/opcionales_gee/nieve_mod10a1_mensual_bandas.csv", "tarea2_nieve", "MOD10A1 por banda"),
    ("T2", f"{D2}/opcionales_gee/glaciares_glims_maipo.geojson", "tarea2_nieve", "glaciares GLIMS"),
    # --- Espacio y suelos (Tarea 2, opcionales GEE)
    ("T2", f"{D2}/opcionales_gee/bandas_elevacion_area.csv", "tarea2_espacial", "área por banda de 500 m (GLO-30)"),
    ("T2", f"{D2}/opcionales_gee/cobertura_worldcover2021.csv", "tarea2_espacial", "cobertura ESA WorldCover cuenca"),
    ("T2", f"{D2}/opcionales_gee/cobertura_worldcover2021_bandas.csv", "tarea2_espacial", "cobertura por banda"),
    ("T2", f"{D2}/opcionales_gee/suelo_hihydrosoil.csv", "tarea2_espacial", "HiHydroSoil v2 media de cuenca"),
    ("T2", f"{D2}/opcionales_gee/suelo_openlandmap.csv", "tarea2_espacial", "OpenLandMap textura media de cuenca"),
    ("T2", f"{D2}/opcionales_gee/agua_jrc_resumen.csv", "tarea2_espacial", "agua superficial JRC (embalse El Yeso)"),
    # --- Módulo C: IDF y microcuenca (Tarea 2, punto 2)
    ("T2", "productos/punto2/idf/idf_parametros.json", "modulo_c", "IDF final (A', GEV)"),
    ("T2", "productos/punto2/idf/replicas_idf.csv.gz", "modulo_c", "réplicas bootstrap de la IDF"),
    ("T2", "productos/punto2/idf/idf_tabla_y_atlas14.csv", "modulo_c", "tabla IDF y Atlas 14"),
    ("T2", "codigo/punto2/idf_modelo.py", "modulo_c", "módulo de la IDF"),
    ("T2", "datos/punto2/microcuenca/microcuenca.geojson", "modulo_c", "microcuenca de 2.06 km²"),
    ("T2", "datos/punto2/microcuenca/salida.json", "modulo_c", "salida de la microcuenca"),
    ("T2", "productos/punto2/problema_a/microcuenca_resumen.json", "modulo_c", "área, pendientes, CN ponderado"),
    ("T2", "productos/punto2/problema_a/coberturas_C.csv", "modulo_c", "coberturas con CN TR-55"),
    ("T2", "productos/punto2/problema_a/tc_formulas.csv", "modulo_c", "tiempos de concentración"),
]


def main() -> None:
    raices = {"T1": T1, "T2": T2}
    faltan = [f"{t}: {raices[t] / r}" for t, r, _, _ in ARCHIVOS if not (raices[t] / r).exists()]
    if faltan:
        sys.exit("Faltan insumos (no se copia nada):\n  " + "\n  ".join(faltan))

    filas = []
    for tarea, rel, carpeta, uso in ARCHIVOS:
        src = raices[tarea] / rel
        dst = INSUMOS / carpeta / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        h_src, h_dst = md5(src), md5(dst)
        if h_src != h_dst:
            sys.exit(f"md5 distinto tras copiar {src}")
        filas.append({"tarea_origen": "Tarea 1" if tarea == "T1" else "Tarea 2",
                      "ruta_origen": rel, "ruta_destino": dst.relative_to(RAIZ).as_posix(),
                      "bytes": dst.stat().st_size, "md5": h_dst, "uso": uso,
                      "fecha_copia": date.today().isoformat()})
        print(f"OK {dst.relative_to(RAIZ).as_posix()}")

    with open(INSUMOS / "manifiesto_insumos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"\n{len(filas)} archivos copiados; manifiesto en datos/insumos/manifiesto_insumos.csv")


if __name__ == "__main__":
    main()
