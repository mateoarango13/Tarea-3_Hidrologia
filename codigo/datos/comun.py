"""Rutas y constantes comunes de la preparación de datos de la Tarea 3.

Todas las rutas son relativas a la raíz del repositorio (RAIZ). Los insumos de las Tareas 1 y 2
se buscan en carpetas hermanas del repositorio (../Tarea 1 y ../Tarea2), pero solo los usa
01_copiar_insumos.py: el resto de scripts lee únicamente lo que ya está dentro de datos/.

Los archivos crudos pesados (CR2MET v2.5 en malla, ~9 GB) no van al repositorio: se guardan en
DIR_CRUDOS (por defecto fuera de OneDrive) y solo se conservan los recortes y las series
agregadas por unidad.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DATOS = RAIZ / "datos"
INSUMOS = DATOS / "insumos"            # copias congeladas de las Tareas 1 y 2
UNIDADES = DATOS / "unidades"          # unidades espaciales de M4 (polígonos, áreas, raster)
FORZ = DATOS / "forzamientos"          # series diarias de cuenca y por unidad
SUELOS = DATOS / "suelos"              # propiedades de suelo por unidad y tablas de referencia
BASE = DATOS / "base"                  # base final lista para los modelos

T1 = RAIZ.parent / "Tarea 1"
T2 = RAIZ.parent / "Tarea2"
DIR_CRUDOS = Path(os.environ.get("T3_CRUDOS", Path.home() / "datos_crudos_t3"))

# Cuenca: Río Maipo en El Manzano (DGA 5710001, CAMELS-CL)
AREA_KM2 = 4839.047            # área con la que CAMELS-CL convierte Q a lámina (ficha Tarea 1)
Z_MEDIA_M = 3181.0             # elevación media ASTER GDEM v3 (ficha Tarea 1)
LAT_CENTROIDE = -33.693        # centroide aproximado del polígono (ficha Tarea 1)
INICIO, FIN = "1980-01-01", "2020-04-30"   # periodo común de la Tarea 1 y la Tarea 2

# Unidades espaciales de M4 (decisión D6 de la guía): bandas de elevación agrupadas [m]
LIMITES_UNIDADES = [0, 2000, 3000, 3500, 4000, 7000]
NOMBRES_UNIDADES = ["U1_<2000", "U2_2000-3000", "U3_3000-3500", "U4_3500-4000", "U5_>4000"]


def md5(ruta: Path, bloque: int = 1 << 20) -> str:
    h = hashlib.md5()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(bloque), b""):
            h.update(trozo)
    return h.hexdigest()
