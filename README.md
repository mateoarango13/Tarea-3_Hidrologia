# Tarea 3 · Hidrología 202602 · Grupo G02

Modelación hidrológica de la cuenca del Río Maipo en El Manzano (DGA 5710001, CAMELS-CL).
Curso del profesor Carlos David Hoyos, Universidad Nacional de Colombia, sede Medellín.

**Integrantes:** Mateo Arango, Tomás Gómez y Bryan Salazar.

**Módulos de profundización:** B (suelos y flujo subsuperficial) y C (eventos de diseño).

- Plan de trabajo, decisiones y reparto: [GUIA_TAREA3.md](GUIA_TAREA3.md)
- Descripción de la base de datos, fuentes y licencias: [datos/METADATOS.md](datos/METADATOS.md)

## Entorno

Python 3.13. Cree el entorno **fuera de OneDrive** para que no sincronice miles de archivos:

```powershell
python -m venv $HOME\venvs\hidro_t3
& $HOME\venvs\hidro_t3\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Base de datos

La base ya está construida en `datos/base/`. Para trabajar en los modelos **no hace falta
volver a correr nada**: lea `datos/base/cuenca_diario.csv` y `datos/base/unidades_diario.csv`.

Para regenerarla desde cero, corra en orden (desde la raíz del repositorio):

| Paso | Script | Qué hace | Necesita |
|---|---|---|---|
| 1 | `codigo/datos/01_copiar_insumos.py` | Copia los insumos de la Tarea 1 y la Tarea 2 con control md5 | carpetas `../Tarea 1` y `../Tarea2` |
| 2 | `codigo/datos/02_unidades_espaciales.py` | Unidades de elevación U1–U5 desde el DEM ASTER | — |
| 3 | `codigo/datos/03_descargar_gee_unidades.py --project <proyecto-gee>` | ERA5-Land, IMERG, suelos y coberturas por unidad | cuenta de Earth Engine |
| 4 | `codigo/datos/04_cr2met_unidades.py` | CR2MET v2.5 en malla → series por unidad | zips de Zenodo en `T3_CRUDOS` |
| 5 | `codigo/datos/05_construir_base.py` | Base final y verificaciones | pasos 1–4 |

Los zips de CR2MET v2.5 (~9 GB) no van al repositorio. Se guardan en la carpeta de la variable de
entorno `T3_CRUDOS` (por defecto `~\datos_crudos_t3`), en la subcarpeta `cr2met`:

```powershell
$env:T3_CRUDOS = "$HOME\datos_crudos_t3"
```

Los enlaces de descarga y los md5 están en `datos/METADATOS.md`. El paso 5 termina con error si
algún chequeo falla; el resultado queda en `datos/base/verificaciones_base.txt`.
