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

## Estructura

| Carpeta | Contenido |
|---|---|
| `codigo/` | Lectura (`lectura.py`), pasos diarios (`modelos.py`), simulador (`simular.py`), Nash (`nash.py`), balance independiente (`balance.py`), métricas, protocolo, calibración, firmas, SCS-CN (`scs_cn.py`), suelos (`suelos.py`) |
| `codigo/experimentos/` | Un script por experimento (§4, §6); cada uno exige su hipótesis con commit |
| `codigo/pruebas/` | Pruebas con `pytest`: laboratorios 1, 2, 4, 6, 7, 8, 10 y 11, conservación de masa, casos límite (§3A.4) |
| `parametros/` | Rangos y protocolo (fijados antes de calibrar), configuración de calibración, tormentas y parametrizaciones; `soluciones/` con los JSON calibrados |
| `hipotesis/` | Predicciones escritas por el equipo antes de cada experimento (§3B.2) |
| `auditoria/` | Auditoría del agente (§3B.3), tabla proceso–ecuación–código y hoja del seguimiento manual de HBV (§3A.5) |
| `ia/` | Registro y declaración de uso de IA de cada integrante (§3B.4) |
| `resultados/`, `figuras/` | Salidas de los scripts (cada carpeta de experimento trae `procedencia.json` con commit, hipótesis y soluciones usadas) |
| `informe/` | Informe y presentación en PDF |

## Modelos

| Modelo | Qué es | Dónde |
|---|---|---|
| M1 | Reservorio con ET limitada por almacenamiento (§3.1) | `modelos.paso_m1` |
| M2 | HBV agregado: nieve grado-día por banda de elevación, un suelo y dos reservorios (§3.2) | `modelos.paso_nieve`, `modelos.paso_hbv` |
| M2N | M2 con tránsito de Nash de la descarga rápida (§4.1) | `nash.py` |
| M4a | HBV por unidad de elevación con parámetros comunes (§3.4) | mismo paso diario con arreglos por unidad |
| M4b | M4a con FCᵢ = λ·AWCᵢ (§3.4) | ídem |

Todos se corren con `simular.simulador_para(modelo)`, el mismo simulador en calibración, validación
y experimentos. Tabla proceso–ecuación–código: [auditoria/tabla_proceso_ecuacion_codigo.md](auditoria/tabla_proceso_ecuacion_codigo.md).

## Cómo correr todo

Desde la raíz del repositorio, con el entorno activado (en macOS o Linux, `python3` y rutas con `/`):

```powershell
python codigo/correr_todo.py --lista     # pasos, en orden, y la hipótesis que exige cada uno
python codigo/correr_todo.py             # corre todo lo que ya tiene su hipótesis con commit
```

Orden: pruebas → protocolo → balance de largo plazo → firmas observadas → suelos → calibraciones
(exige C1) → calentamiento → auditoría → tabla de calibraciones (C1) → sensibilidad y equifinalidad
(C2), con su análisis complementario (δ = 0.20) y los perfiles del NSE → Nash (A1) → M1–M2 (A2) → tormentas SCS-CN (A3) → análisis profundo de M2 (A4) → M2–M4 (B1)
→ análisis profundo de M4b (B2) → diagnóstico de nieve frente a CAMELS-CL → actividades de suelos (B3).
Un experimento sin hipótesis con
commit se detiene y queda PENDIENTE; los demás siguen. Las 8 calibraciones tardan unos 10 minutos.

Cada script también corre solo, por ejemplo `python codigo/experimentos/sensibilidad.py`. Con
`--prueba --salida <carpeta temporal>` corren con un caudal **sintético** y fuera de `resultados/`:
sirven para revisar que el código funciona sin adelantar ningún resultado.

Notas de reproducibilidad:
- `transito_nash.py` reutiliza `parametros/soluciones/V1_M2N_s2026.json` si existe. Para recalibrar, use `--recalibrar`.
- `equifinalidad.py --n 50000` es la corrida entregada. `correr_todo.py` ya pasa ese valor; el valor por defecto es 5000.
- `equifinalidad.py --delta <δ>` hace un análisis complementario con otro umbral y lo escribe aparte, en `resultados/equifinalidad/delta_<δ>/`.
- `aceptables_segun_delta.csv` dice cuántos conjuntos serían aceptables con cada δ, de 0.05 a 0.30.
- `perfiles_equifinalidad.py` mueve cada parámetro de M2 por todo su rango con los demás en el óptimo de V1 (diagnóstico de por qué no hubo aceptables con δ = 0.05). Si existe `delta_0.20/`, también resume los estados internos (ET, SM, L, SWE) de esos aceptables. Escribe en `resultados/equifinalidad/perfiles/`. Dibuja además la figura de puntos que usa el informe (`figuras/equifinalidad/puntos_nse_dos_umbrales.png`), con los umbrales de δ = 0.05 y δ = 0.20 y el óptimo de V1.
- Cuando dos integrantes escriben en el mismo CSV (`analisis_profundo.py` con M2 y M4b; `comparaciones.py` con M1_M2 y M2_M4), cada corrida reemplaza solo sus filas.

| Semilla | Uso |
|---|---|
| 2026 | Todas las calibraciones de referencia, el hipercubo latino de equifinalidad (50 000 conjuntos: con 5000 no hubo aceptables) y de calentamiento (500), el caudal sintético del modo prueba |
| 2027, 2028 | Repeticiones de V1_M2 para la robustez de la calibración |

Evolución diferencial de SciPy (`best1bin`, población 15 × n parámetros, 150 generaciones,
tol 10⁻⁴, sin pulido), evaluada por lotes (`vectorized=True`, `updating="deferred"`). Las soluciones
entregadas se calcularon con SciPy 1.16.3, NumPy 2.3.5 y pandas 2.3.3 (Anaconda). Con las versiones de
`requirements.txt` (SciPy 1.17.0, NumPy 2.4.2 y pandas 3.0.0), M1 · V1 y las tres semillas de M2 · V1
dan los mismos parámetros y métricas. Las figuras cambian en bytes entre matplotlib 3.10.6 y 3.10.8,
pero no en contenido. Ver
[parametros/calibracion.yaml](parametros/calibracion.yaml) y [parametros/protocolo.yaml](parametros/protocolo.yaml).

## Pruebas, auditoría y entrega

```powershell
python -m pytest -q codigo/pruebas        # pruebas físicas y de laboratorio
python auditoria/correr_auditoria.py      # nueve riesgos de §3B.3 → auditoria/resultados_auditoria.md
python auditoria/seguimiento_hbv.py       # hoja del seguimiento manual de dos días de HBV (§3A.5)
python codigo/armar_zip.py                # ZIP desde el último commit, descomprimido y probado desde cero
```

Informe y presentación (las tablas salen de los CSV; los anexos se convierten desde los `.md` con pandoc):

```powershell
python informe/generar_tablas_y_anexos.py   # informe/tablas/*.tex e informe/anexos/*.tex; no editarlos a mano
cd informe; latexmk -pdf informe.tex; latexmk -pdf presentacion.tex
```

`armar_zip.py` exige el árbol de trabajo limpio y deja `T3_202602_G02_Arango_Gomez_Salazar.zip`
en la carpeta de arriba del repositorio, con `.git` completo.

## Fuentes de datos

CAMELS-CL (Alvarez-Garreton et al., 2018) para caudal y atributos; CR2MET v2.5 (Zenodo
10.5281/zenodo.7529682) para P y T por unidad; ETo FAO-56 de la Tarea 2; ASTER GDEM v3 para las
unidades de elevación; HiHydroSoil v2.0 (Simons et al., 2020) y OpenLandMap (Hengl, 2018) para
suelos; Carsel y Parrish (1988) para los parámetros de van Genuchten por clase; ERA5-Land, GLEAM,
TerraClimate y MOD16 (Tarea 2) para contrastar la ET de largo plazo. Detalle, licencias y md5 en
[datos/METADATOS.md](datos/METADATOS.md).
