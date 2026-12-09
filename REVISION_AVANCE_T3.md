# Revisión del avance · Tarea 3 · estado al 9-dic-2026

> **Documento interno. No va en el ZIP.** Lo preparó Tomás Gómez (persona C) con Claude Code; el registro está en `ia/registro_gomez.md`.
> Fuentes revisadas: el enunciado (`Tarea 3 _ Hidrología 202602.pdf`), `GUIA_TAREA3.md` y el repositorio remoto (`origin/main`, consultado el 9-dic a las 17:40).
> **Entrega: domingo 13-dic, 11:59 p. m. Quedan 4 días.** Los números entre paréntesis (§5, §6.3…) remiten al enunciado.

---

## 0. En pocas palabras

1. **No hay que bajar más datos.** La base de Mateo (commit `0540938`, 4-dic) cubre el núcleo y los módulos B y C (sección 2).
2. **El remoto solo tiene la base de datos.** No hay modelos, `simular.py`, `balance.py`, `auditoria/`, hipótesis ni rangos en el historial. De Bryan y Santiago no hay nada subido; si tienen trabajo local, conviene subirlo hoy. Según el calendario de la guía, hoy (día 7) ya deberían estar las 8 calibraciones: **vamos unos 4 días atrasados.**
3. **La ruta crítica es `codigo/simular.py` (persona A).** Sin M1 y M2 no se puede:
   - calibrar ni verificar si el calentamiento alcanza;
   - hacer sensibilidad, equifinalidad ni Nash;
   - hacer el análisis profundo ni el balance;
   - auditar el simulador.
4. **La parte de C quedó lista para correr apenas exista el simulador:**
   - métricas;
   - protocolo y máscaras;
   - calibrador y corredor de las 8 calibraciones;
   - firmas observadas.

   Las 38 pruebas pasan. Nada está en un commit todavía.
5. **Antes de calibrar hay que decidir y subir el protocolo, los rangos y las hipótesis** (§3B.2 y §3B.3). Las propuestas están en `parametros/`. Las hipótesis de C están en `hipotesis/` como plantillas en blanco, porque las predicciones las escribe el integrante, no la IA.

---

## 1. Estado por sección del enunciado

**Estados:**
- **Hecho:** terminado y verificado.
- **Parcial:** empezado.
- **Falta:** sin empezar, sin bloqueo.
- **Bloqueado:** depende de otra pieza que no existe.

| § | Qué pide | Estado | Quién | Nota |
|---|---|---|---|---|
| 2 | Datos y control de calidad | **Hecho** | A (Mateo) | Base del 1980-01-01 al 2020-04-30 (14 731 días). Los 16 chequeos de `datos/base/verificaciones_base.txt` dan OK, incluidos q = 86.4·Q/A a mano y "caudal no rellenado" (644 días vacíos). |
| 2 | Balance de largo plazo y Budyko | Parcial | A | Los insumos de la T2 están en `datos/insumos/tarea2_balance/`. Falta rehacerlo con la P v2.5 (hallazgo 3.2). |
| 3.1 | M1 (reservorio lineal) | Falta | A | Debe reproducir el laboratorio 4. Las pruebas de C usan una copia literal del M1 de §3A.2 solo como andamio del calibrador; **no reemplaza al M1 de A**. |
| 3.2 | M2 (HBV) + nieve (decisión D2) | Falta | A | Bloquea casi todo lo demás. |
| 3.4 | Unidades y forzamientos por unidad | **Hecho** | A (Mateo) | U1–U5 con P CR2MET v2.5, T y ETo por unidad. La suma ponderada reproduce la serie de la cuenca. |
| 3.4 | M4a y M4b | Falta | B | La AWC por unidad (0–1 m y 0–2 m) ya está en `datos/base/suelos_unidades.csv`. |
| 3.6 | Balance de masa independiente | Falta | D | `codigo/balance.py` |
| 3A.4 | 6 pruebas del modelo | Falta | A escribe, D revisa | |
| 3A.5 | Tabla proceso–ecuación–código y seguimiento manual de 2 días de HBV | Falta | A | |
| 3A.6 | 2 ejemplos de diálogo socrático | Falta | A y B | |
| 3B.2 | Hipótesis antes de cada experimento | Parcial | Todos | Las plantillas de C (V1–V4; sensibilidad y equifinalidad) están listas, sin predicciones. Faltan las de §6.0, Nash, M4, módulo B, SCS-CN y §6.4. |
| 3B.3 | Auditoría (9 riesgos), una prueba por riesgo en `auditoria/` | Falta | D | Ya hay insumos (detalle después de la tabla). |
| 3B.4 | Declaración de IA en `ia/` | Parcial | Todos | El registro de Tomás está listo para su revisión. Faltan los de Mateo, Bryan y Santiago. |
| 4.1 | Nash con y sin tránsito | Falta | A | |
| 4.2 | Módulo C: SCS-CN, tres tormentas e hidrograma triangular | Falta | D | Los insumos están en `datos/insumos/modulo_c/`: IDF, microcuenca, coberturas y tc. |
| 5 | Protocolo: máscaras, bloques, terciles y ε | **Hecho (propuesta)** | C | Falta aprobarlo y subirlo (sección 5). |
| 5 | Suficiencia del calentamiento (dos estados iniciales) | Bloqueado | C | Necesita M2. |
| 5 | 8 calibraciones (V1–V4 + KGE) | Bloqueado | C; las de M4 con B | El corredor está listo y probado con un modelo sintético. |
| 6.0 | Análisis profundo de M2 y M4b (3 episodios) | Falta | A (M2), B (M4b) | |
| 6.0A | Actividades 1 (AWC) y 4 del núcleo | Parcial | B | La AWC está calculada en la base. Falta justificar la profundidad radicular y hacer la actividad 4. |
| 6.0A | Actividades 2, 3 y 6 (módulo B) | Falta | B | Los parámetros de van Genuchten de Carsel y Parrish (1988) están en `datos/suelos/`. |
| 6.1 | Firmas hidrológicas | Parcial | C | Las observadas están hechas y contrastadas con CAMELS-CL. Faltan las simuladas. |
| 6.2 | Sensibilidad | Bloqueado | C | El script no está escrito. Se puede escribir y probar con el M1 de andamio mientras llega M2. |
| 6.3 | Equifinalidad | Bloqueado | C | Configuración lista: hipercubo latino de 5000 conjuntos con semilla 2026. El script no está escrito. |
| 6.4 | Comparación científica | Bloqueado | C (M1–M2), B (M2–M4a y M4a–M4b), A (Nash) | |
| 7.1 | Informe, presentación, README y ZIP | Falta | D edita; todos escriben | Faltan las carpetas `auditoria/` e `informe/`. `ia/` se crea con este registro. |
| — | Cuaderno de predicciones (12 laboratorios) | Sin información | Cada uno | Se exporta en `.md` y `.json`. Hay que hacerlo **antes** de ver los resultados de la tarea. |

**Insumos que ya existen para la auditoría (§3B.3).** D los usa, pero la auditoría sigue siendo de D y es cruzada.

- **De Mateo:**
  - conversión de unidades a mano;
  - caudal sin rellenar;
  - áreas de las unidades;
  - md5 de los insumos, con la salvedad del hallazgo 3.1.
- **De C:**
  - máscaras sin superposición;
  - la métrica de calibración se recalcula con el mismo simulador al validar;
  - simulación idéntica con caudal permutado o faltante (hoy probado con el M1 de andamio);
  - rangos y semillas vigilados por Git antes de calibrar.

---

## 2. Datos: ¿hay que bajar algo?

**No.** Revisé lo que piden el núcleo y los módulos B y C contra lo que hay en `datos/`:

| Lo que se necesita | Dónde está |
|---|---|
| P, T, ETo FAO-56 y caudal diarios de la cuenca | `datos/base/cuenca_diario.csv`. La P oficial es CR2MET v2.5 (`P_mm`); la ETp es la ETo de la T2 (`ETp_mm`) |
| Lo mismo por unidad de elevación (M4a y M4b) | `datos/base/unidades_diario.csv` |
| Suelos por unidad: AWC, θ, Ks y textura | `datos/base/suelos_unidades.csv` y `suelos_unidades_por_capa.csv` |
| Parámetros de van Genuchten (módulo B) | `datos/suelos/carsel_parrish_1988_van_genuchten.csv` |
| Nieve y glaciares, para validar la rutina de nieve y discutir el balance | `nieve_modis_unidades_mensual.csv`, `glaciares_unidades.csv`, `SWE_camels_mm` |
| IDF, microcuenca y CN de la T2 (módulo C) | `datos/insumos/modulo_c/` |
| Firmas de referencia de CAMELS-CL | `datos/insumos/cuenca/catchment_attributes.csv` |

Solo el bono M5 (distribuido con tránsito) podría pedir datos nuevos, y no está planeado.

---

## 3. Hallazgos de la revisión

### 3.1 Manifiesto md5 de los insumos: 48 de 59 archivos "no coinciden", pero solo por el fin de línea

Recalculé el md5 de los 59 archivos de `datos/insumos/manifiesto_insumos.csv`:

- **11 coinciden.** Son binarios: shapefile, tif, gz.
- **48 de texto difieren solo por el fin de línea.** El manifiesto se calculó en Windows (CRLF). Git guarda LF y en macOS se descargan con LF.
  - Al volver a poner CRLF, los 48 md5 coinciden exactamente.
  - **El contenido está intacto.**
- **Problema:** la prueba de hashes de la auditoría fallaría en cualquier computador que no sea el de Mateo.
- **Propuesta para Mateo y Santiago:**
  - calcular el md5 sobre el texto normalizado a LF; o
  - agregar un `.gitattributes` y regenerar el manifiesto.

  En los dos casos, hay que contarlo en la auditoría.

### 3.2 Con la P v2.5 cambia la "pista física" de la guía

La guía dice que el coeficiente de escorrentía es ≈ 0.90 y que P − q ≈ 90 mm/año no alcanza para la ET de ≈ 310 mm/año. Eso era con CR2MET **v2.0**. La base usa **v2.5** (`P_mm`).

| Variable (años hidrológicos 1981/82–2019/20) | Valor |
|---|---|
| P CR2MET v2.5 | 1040 mm/año (v2.0: 813) |
| q observado | 720 mm/año |
| Coeficiente de escorrentía | **0.70** (v2.0: 0.90) |
| P − q | **≈ 320 mm/año**, frente a una ET de 279 (ERA5-Land), 310 (GLEAM) y 325 mm/año (TerraClimate) |
| ETo FAO-56 | 895 mm/año |

**Consecuencias:**
- Con v2.5, la paradoja casi desaparece: el balance cierra con la ET de los productos.
- La discusión del informe (§2) y las hipótesis deben partir de v2.5 y mostrar v2.0 como sensibilidad.
- Cuatro años cambian de tercil si se usa v2.0: 1985, 1992, 1993 y 2012.

### 3.3 Periodo de trabajo: se puede usar hasta 2020

- **Lo que proponía la guía (D4):** A = 1981–1998 y B = 1999–2016, porque la ETp de Hargreaves de CAMELS termina en 2016.
- **Por qué se puede extender:** la base usa la ETo FAO-56 de la T2, que llega a 2020-04.
- **Propuesta (en `parametros/protocolo.yaml`):**

  | Tramo | Periodo | Años | P media | q media |
  |---|---|---|---|---|
  | Calentamiento | 1980-01-01 a 1981-03-31 | 456 días | — | — |
  | A | 1981/82–1999/00 | 19 | 1134 mm/año | 2.12 mm/d |
  | B | 2000/01–2019/20 | 20 | 950 mm/año | 1.83 mm/d |

- **La megasequía queda en B:** 9 de los 13 años secos caen ahí.
  - V1 (calibrar en A y validar en B) se vuelve una prueba exigente de transferencia a clima seco.
  - Es material directo para discutir V3 y V4.

### 3.4 Archivos compartidos que toqué

- **`requirements.txt`:** agregué `pyyaml==6.0.4`, que los scripts de C usan para leer `parametros/*.yaml`. Hay que avisar al grupo (regla 2 de la guía).
- **README:** cuando se suba lo de C, hay que agregar sus comandos (sección 6 de este documento).

---

## 4. Ruta crítica: lo que C necesita de A

`codigo/correr_calibraciones.py` llama a `simulador_para(modelo)` de `codigo/simular.py`. **Contrato propuesto (hay que acordarlo con Mateo):**

```python
def simulador_para(modelo: str):        # "M1", "M2", "M4a", "M4b"
    """Arma forzamientos (datos/base) y estados iniciales por dentro; NUNCA recibe caudal observado."""
    def simular(par: dict) -> pd.DataFrame:
        ...                             # 14 731 filas, 1980-01-01 a 2020-04-30
        return df                       # columna 'q' (mm/d) + todos los estados y flujos
    return simular
```

- **Nombres de parámetros:** los de `parametros/rangos.yaml`.
  - M1: `Sc`, `k`.
  - M2: `FC`, `beta`, `LP`, `PERC`, `k1`, `k2`, más la nieve: `TT`, `CFMAX`.
  - M4b: `lambda` en lugar de `FC`.
- **Valores no válidos:** la simulación no debe devolver NaN ni negativos. El calibrador se detiene con error si aparecen en los días evaluados; no los recorta.
- **Velocidad:** la cota del presupuesto de evolución diferencial para M2 con nieve (8 parámetros) es 151 × 15 × 8 = **18 120 simulaciones**.

  | Tiempo por simulación | Una calibración de M2 | M4 (≈ 5 veces más, por las 5 unidades) |
  |---|---|---|
  | 0.1 s | ≈ 30 min | ≈ 2.5 h |
  | 1 s | ≈ 5 h | ≈ 25 h |

  Las 8 calibraciones más las 2 semillas de robustez suman unas 167 600 simulaciones como máximo. **Pido a Mateo que mida el tiempo de una corrida de 40 años apenas tenga M2.** Si pasa de ~0.2 s, hay dos salidas:
  - acelerar el paso diario (numba o arreglos de numpy), sin cambiar el orden de las ecuaciones;
  - bajar `popsize` y `maxiter` en `parametros/calibracion.yaml` **antes** de calibrar.

**Si A se atrasa más:** C sigue probando con el M1 de andamio, pero ninguna cifra con caudal observado debe salir de ese andamio.

---

## 5. Decisiones pendientes (antes de la primera calibración)

Lo que §3B.1 dice que **no se delega**:
- la elección y justificación física de los rangos;
- el calentamiento, los bloques y la clasificación de años;
- las hipótesis.

Por eso todo lo de esta tabla es una **propuesta**: el equipo la revisa, la cambia si hace falta y la sube en un commit propio.

| # | Decisión | Propuesta | Decide | Archivo |
|---|---|---|---|---|
| P1 | Calentamiento y bloques | 456 días (1980-01-01 a 1981-03-31); A = 1981/82–1999/00 y B = 2000/01–2019/20. Alternativa: 2 años de calentamiento, A = 1982/83–2000/01 y B = 2001/02–2019/20. El calentamiento se ratifica con la prueba de los dos estados iniciales. | Tomás + equipo | `parametros/protocolo.yaml` |
| P2 | Clasificación de años | Terciles de la P anual CR2MET v2.5 en los 39 años: 13 secos, 13 medios y 13 húmedos. El tercil medio no entra en las métricas de V3 y V4. | Tomás + equipo | `parametros/protocolo.yaml` |
| P3 | Rangos de M1 y M2 | M1: Sc [10, 1000] mm, k [0.001, 0.99]. M2: FC [20, 800], β [0.5, 6], LP [0.1, 1], PERC [0, 10] mm/d, k1 [0.01, 0.99], k2 [0.001, 0.3], con k2 < k1. **Hay que justificarlos físicamente** (por ejemplo, FC frente a la AWC de 266–535 mm de U1). | Tomás con Mateo | `parametros/rangos.yaml` |
| P4 | Parámetros de nieve | TT [−2, 3] °C y CFMAX [1, 10] mm/(°C·d). ¿SFCF? ¿Retención y recongelamiento? Depende de la rutina que implemente A. | Mateo (rutina) y Tomás (rangos) | `parametros/rangos.yaml` |
| P5 | Multiplicador de ETp (`fETp`) | Rango [0.5, 1.5] definido, pero **no** se calibra en la propuesta: cada parámetro extra encarece la calibración y la equifinalidad. | Equipo | `parametros/calibracion.yaml` |
| P6 | Presupuesto y semillas | Evolución diferencial best1bin, popsize 15, maxiter 150, tol 1e−4, sin pulido. Semilla 2026 en todas; V1 de M2 también con 2027 y 2028, y se reportan las tres. | Tomás | `parametros/calibracion.yaml` |
| P7 | Equifinalidad | Hipercubo latino de 5000 conjuntos (el mínimo es 2000), semilla 2026. Aceptables: NSE en A ≥ NSE óptimo − 0.05, con al menos 20. | Tomás | `parametros/calibracion.yaml` |
| P8 | `pyyaml` en `requirements.txt` | Agregado (6.0.4) | Equipo | `requirements.txt` |
| P9 | Módulos B + C con 4 integrantes (D1 de la guía) | Confirmar con el profesor | Santiago | Correo |

---

## 6. Plan comprimido (9 al 13 de diciembre)

| Día | A · Mateo | B · Bryan | C · Tomás | D · Santiago |
|---|---|---|---|---|
| **Mié 9 (hoy)** | Subir M1 + `simular_para` y medir el tiempo por corrida | Subir lo que tenga (unidades y AWC) | Revisar y aprobar P1–P7. Escribir las hipótesis de V1–V4 → **commit**. Subir el código de C | Confirmar D1 con el profesor. Empezar `balance.py` y `auditoria/` |
| **Jue 10** | M2 + nieve, pruebas §3A.4, laboratorio 4 | M4a y M4b sobre el `paso_hbv` de A | Prueba del calentamiento. V1 de M1 y M2; V2–V4 y KGE de M2 | Módulo C (SCS-CN, tormentas, CN I/II/III). Auditoría de máscaras y métrica recalculada |
| **Vie 11** | Nash, análisis profundo de M2, tabla proceso–código, seguimiento manual | V1 de M4a y M4b (con C), análisis de M4b, módulo B | Hipótesis de sensibilidad y equifinalidad → **commit**. Sensibilidad, equifinalidad, firmas simuladas, M1–M2 | Auditoría de M4 y de la calibración; balance de todos los modelos |
| **Sáb 12** | Redacción | Redacción | Redacción: protocolo, calibración, firmas, sensibilidad, equifinalidad | Integra el informe; **ZIP desde cero en otra carpeta** |
| **Dom 13** | Presentación y ensayo | ídem | ídem | **Entrega antes de las 11:59 p. m.** |

**Si el jueves a mediodía no está M2:** las calibraciones de M4, la equifinalidad y el análisis de M4b compiten por el mismo día. Habría que priorizar el núcleo (V1–V4 de M2) y recortar el presupuesto de M4.

---

## 7. Recordatorios para todos

1. **Hipótesis antes que resultados**, cada una en su propio commit. Nunca se hace squash ni `push --force` (§3B.2 y §3B.4).
2. **La auditoría es cruzada:** D audita el código de C. Las pruebas de `codigo/pruebas/` son insumo, no la auditoría.
3. **Cuaderno de predicciones:** los 12 laboratorios, en el navegador de cada uno y antes de ver los resultados. Se exporta en `.md` y `.json`.
4. **Sustentación sin IA (§3B.5):** cualquiera puede tener que explicar o modificar en vivo cualquier rutina. Antes del sábado, cada uno debe leer el código de los demás.
5. **Comandos de C para el README:**
   ```bash
   python codigo/protocolo.py              # máscaras, terciles y ε → resultados/protocolo/
   python codigo/firmas.py                 # firmas del caudal observado → resultados/firmas/
   python codigo/correr_calibraciones.py   # 8 calibraciones (exige la hipótesis C1 escrita y todo en un commit)
   python -m pytest codigo/pruebas -q      # 38 pruebas
   ```

---

## 8. Lo que hizo C (resumen)

El detalle, con las verificaciones y lo que se corrigió, está en `ia/contribucion_gomez.md` y `ia/registro_gomez.md`.

| Pieza | Archivo | Estado |
|---|---|---|
| Métricas NSE, KGE (r, α, β), PBIAS, MAE, RMSE y logNSE con ε común | `codigo/metricas.py` | Probadas con un caso calculado a mano |
| Protocolo: año hidrológico, bloques, terciles y máscaras | `codigo/protocolo.py`, `parametros/protocolo.yaml` | 26 chequeos OK; propuesta por aprobar |
| Calibrador (evolución diferencial con restricción k2 < k1, registro de semillas y verificación con el mismo simulador) | `codigo/calibrar.py`, `parametros/calibracion.yaml` | Recupera los parámetros de un experimento gemelo |
| Corredor de las 8 calibraciones | `codigo/correr_calibraciones.py` | Probado con un modelo sintético; espera `simulador_para` |
| Firmas del caudal observado | `codigo/firmas.py` | Contrastadas con CAMELS-CL: todas las diferencias ≤ 4.1 % |
| Rangos de parámetros | `parametros/rangos.yaml` | Propuesta por justificar |
| Plantillas de hipótesis | `hipotesis/C1_…`, `hipotesis/C2_…` | En blanco: las predicciones las escribe Tomás |
