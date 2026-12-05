# Metadatos de la base de datos · Tarea 3 (Río Maipo en El Manzano)

Cuenca: Río Maipo en El Manzano, estación DGA 5710001 (CAMELS-CL). Área 4839.047 km², elevación
media 3181 m. Periodo de trabajo: 1980-01-01 a 2020-04-30 (14 731 días). Todo se regenera con los
scripts de `codigo/datos/` en este orden: 01 → 02 → 03 → 04 → 05 (ver README).

## 1. Archivos que usan los modelos (`datos/base/`)

| Archivo | Qué es | Usado por |
|---|---|---|
| `cuenca_diario.csv` | Serie diaria agregada de la cuenca (M1, M2, balance) | A, B, D |
| `unidades_diario.csv` | Serie diaria por unidad de elevación (formato largo: fecha, unidad) | M4a, M4b |
| `suelos_unidades.csv` | Suelo resumido por unidad (AWC, θ, Ks, textura) | λ·AWC_i en M4b, módulo de suelos |
| `suelos_unidades_por_capa.csv` | Las 6 capas de HiHydroSoil + OpenLandMap por unidad | laboratorio de suelos |
| `nieve_modis_unidades_mensual.csv` | Fracción de nieve MOD10A1 mensual por unidad | validación de la rutina de nieve |
| `glaciares_unidades.csv` | Área glaciar GLIMS por unidad | discusión del balance |
| `verificaciones_base.txt` | Resultado de todos los chequeos de 05 | auditoría |

### Columnas de `cuenca_diario.csv`

| Columna | Unidad | Fuente |
|---|---|---|
| `P_mm` | mm/d | **Precipitación oficial de la tarea**: CR2MET v2.5 (si 04 se corrió), si no CR2MET v2.0 |
| `P_cr2met_v20_mm`, `P_cr2met_v25_mm` | mm/d | las dos versiones, para comparar |
| `Tmax_C`, `Tmin_C`, `Tmed_C` | °C | CR2MET v2.5 si hay `txn`, si no v2.0 (CAMELS-CL); Tmed = (Tmax+Tmin)/2 |
| `ETo_fao56_mm` = `ETp_mm` | mm/d | ETo FAO-56 Penman-Monteith de la Tarea 2 (decisión D5) |
| `PET_harg_camels_mm` | mm/d | Hargreaves de CAMELS-CL, solo comparación |
| `Q_m3s` | m³/s | caudal observado DGA (CAMELS-CL) |
| `q_mm` | mm/d | 86.4·Q/A, A = 4839.047 km² |
| `q_valido` | 0/1 | 1 si hay caudal observado ese día |
| `SWE_camels_mm` | mm | SWE de CAMELS-CL (reanálisis de Cortés), solo comparación |
| `ET_era5_mm`, `ws10_era5_ms` | mm/d, m/s | ERA5-Land, de la Tarea 2 |

### Columnas de `unidades_diario.csv`

`P_mm` (CR2MET v2.5 por unidad), `Tmax_C`, `Tmin_C`, `Tmed_C`, `ETo_mm` (FAO-56 por unidad),
`P_era5_mm`, `SWE_era5_mm`, `nevada_era5_mm`, `ET_era5_mm` (ERA5-Land, comparación).
La columna `fuente_T` dice qué temperatura se usó (ver D-T abajo) y `nombre` da el rango de la unidad.

### Unidades de elevación (decisión D6, `datos/unidades/`)

| Unidad | Rango (m) | Área (km²) | Fracción | z media (m) |
|---|---|---|---|---|
| U1 | < 2000 | 518.9 | 0.107 | 1603 |
| U2 | 2000–3000 | 1409.7 | 0.291 | 2570 |
| U3 | 3000–3500 | 1149.5 | 0.237 | 3255 |
| U4 | 3500–4000 | 963.6 | 0.199 | 3731 |
| U5 | > 4000 | 801.7 | 0.166 | 4498 |

Hechas con el DEM ASTER GDEM v3 (30 m) de la Tarea 1, enmascarado con el polígono de CAMELS-CL.
Suma 4843.4 km² (polígono 4841.7 km²; CAMELS 4839.0 km²); z media 3179 m (CAMELS 3181 m).
Las mismas unidades rehechas en GEE con Copernicus GLO-30 difieren en menos de 1 % de área
(`areas_glo30_gee.csv`).

## 2. Fuentes

| Producto | Versión / DOI | Resolución | Licencia | Cómo se obtuvo |
|---|---|---|---|---|
| CAMELS-CL | Alvarez-Garreton et al. (2018), doi:10.5194/hess-22-5817-2018 | diario, cuenca | CC BY 4.0 | copiado de Tarea 1/2 |
| CR2MET v2.0 | Boisier et al. (2018), vía CAMELS-CL | 0.05°, diario | CC BY 4.0 | copiado de Tarea 2 |
| CR2MET v2.5 | Zenodo doi:10.5281/zenodo.7529682 | 0.05°, diario, 1960–2021 | CC BY 4.0 | descargado de Zenodo (md5 abajo) |
| ERA5-Land diario | Muñoz-Sabater et al. (2021), `ECMWF/ERA5_LAND/DAILY_AGGR` | 0.1°, diario | Copernicus | Google Earth Engine |
| IMERG V07 | Huffman et al., `NASA/GPM_L3/IMERG_MONTHLY_V07` | 0.1°, mensual | NASA, libre | Google Earth Engine |
| ASTER GDEM v3 | NASA/METI | 30 m | libre | copiado de Tarea 1 |
| Copernicus DEM GLO-30 | `COPERNICUS/DEM/GLO30` | 30 m | Copernicus | GEE (solo control de áreas) |
| HiHydroSoil v2.0 | Simons et al. (2020), FutureWater Report 213 | 250 m, 6 capas 0–200 cm | CC BY 4.0 | GEE `projects/sat-io/open-datasets/HiHydroSoilv2_0` |
| OpenLandMap | Hengl (2018), arena, arcilla, CO, densidad | 250 m, 6 profundidades | CC BY-SA 4.0 | GEE |
| ESA WorldCover v200 | Zanaga et al. (2022) | 10 m | CC BY 4.0 | GEE |
| MODIS MOD10A1 | Hall & Riggs, v6.1 | 500 m | NASA, libre | copiado de Tarea 2 |
| GLIMS | glaciares de Chile central | polígonos | libre | copiado de Tarea 2 |
| Carsel & Parrish (1988) | Water Resour. Res. 24(5):755–769 | 12 clases USDA | — | tabla `suelos/carsel_parrish_1988_van_genuchten.csv` |

Archivos de CR2MET v2.5 (fuera del repositorio, en `T3_CRUDOS`, por defecto `~/datos_crudos_t3/cr2met`):

| Archivo | Bytes | md5 publicado en Zenodo |
|---|---|---|
| `CR2MET_pr_v2.5.zip` | 2 542 740 551 | 9592734a22764e2ed4ad9dc2cd839ed3 |
| `CR2MET_txn_v2.5.zip` | 6 780 991 369 | 4f97387b92dd1bed8a9c5c7ffdbf9eb0 |

04 comprueba el md5 antes de descomprimir. Al repositorio solo suben los recortes pequeños
(`forzamientos/cr2met_v25_recorte_<var>.nc`) y los pesos por celda, que bastan para verificar la
agregación sin bajar los 9 GB.

Todos los insumos copiados de las tareas anteriores están en `insumos/manifiesto_insumos.csv` con
su ruta de origen, md5 y para qué se usan.

## 3. Decisiones de procesamiento

- **D-P · Precipitación.** La oficial es CR2MET v2.5. Es el mismo producto que la Tarea 1 (v2.0 en
  CAMELS-CL), en su versión más reciente, y permite tener lluvia por unidad. La serie de la cuenca
  es la suma de las unidades ponderada por área, así que M2 (cuenca) y M4 (unidades) ven la misma
  lluvia total. 05 reporta la correlación y la diferencia anual v2.5 vs v2.0.
  **Ojo:** v2.5 da 1054 mm/año (1980–2019) y v2.0 da 820 mm/año: +29 %, con r anual = 0.98 y
  r diaria = 0.97. Con caudal q ≈ 732 mm/año, el coeficiente de escorrentía pasa de 0.90 (v2.0) a
  0.70 (v2.5). Con v2.0 quedan ~80 mm/año para ET, frente a una ETo de ~890 mm, lo que sugiere
  que v2.0 subestima la lluvia de alta montaña. Esto va en la discusión del balance y del
  cierre de masa (§ balance independiente). No se corrige ninguna de las dos.
- **Ponderación espacial.** Cada celda de CR2MET pesa según el área ASTER de la unidad que cae dentro
  de ella (píxeles con área esférica exacta). Los pesos de cada unidad suman 1
  (`forzamientos/cr2met_v25_pesos_celdas.csv`).
- **D-T · Temperatura por unidad.** Si está `CR2MET_txn_v2.5.zip`, se usa CR2MET v2.5 por unidad.
  Si no, se usa T de la cuenca (CR2MET) más la anomalía espacial de ERA5-Land de cada unidad
  respecto a la media de la cuenca. Así el promedio ponderado reproduce exactamente la T de la
  cuenca, y el gradiente con la altura viene de ERA5-Land. `verificaciones_base.txt` dice cuál se
  usó.
- **ETo por unidad.** FAO-56 con el mismo `fao56.py` de la Tarea 2: T por unidad, Td, radiación y
  presión de ERA5-Land por unidad. El viento por unidad se escala con el factor
  ws10 cuenca (T2) / |v̄| cuenca, para que no se pierda el viento medio que usó la Tarea 2.
  Chequeo: la ETo ponderada queda dentro de ±15 % de la ETo de la Tarea 2.
- **HiHydroSoil.** Los valores guardados en el asset vienen multiplicados por 10⁴; se usan × 0.0001.
  AWC = (θ_FC(pF2) − θ_WP(pF4.2))·espesor. Ks es la media geométrica ponderada por espesor.
- **Caudal.** No se rellena. Los 644 días sin dato quedan vacíos y `q_valido = 0`; las métricas de
  calibración y validación se calculan solo con `q_valido = 1`.
- **Regulación.** El caudal en El Manzano está influido por el embalse El Yeso y por extracciones
  (derechos de agua en `insumos/camels_cl/cons_*_wr_year.csv`). La base no "naturaliza" el caudal:
  esto se discute como limitación (decisión D3 de la guía).
- **Glaciares.** GLIMS da 392 km² (8.1 %) y CAMELS-CL dice 7.2 %. La diferencia viene de usar el
  contorno más reciente de cada glaciar. Ningún modelo simula glaciares; el dato sirve para
  interpretar el coeficiente de escorrentía ≈ 0.9.

## 4. Resultados de los chequeos

Ver `base/verificaciones_base.txt` y `unidades/verificaciones_unidades.txt`. 05 termina con error
si cualquier chequeo falla, así que si el archivo existe y no dice FALLA, la base pasó todo.
