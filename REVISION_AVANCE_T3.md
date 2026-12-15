# Revisión del avance · Tarea 3 · auditoría independiente del 12-dic (noche)

> Revisión independiente que Tomás le pidió a la IA después de los cambios manuales del equipo (los 13
> commits de `c91a107` a `1719b5f`). Debajo siguen, como registro histórico, el estado del 12-dic por la
> tarde y la revisión del 9-dic.
> **Lo que falta, paso a paso y por persona: [PASO_A_PASO_T3.md](PASO_A_PASO_T3.md).**

## A. Veredicto

El núcleo numérico está bien y se reproduce. Las calibraciones, la auditoría (9 de 9 PASA) y el
seguimiento manual (90 de 90) resistieron la revisión. Hubo **un error real de código**: dos scripts
borraban los resultados de otro integrante. Ya está corregido y verificado. Lo que falta es, sobre todo,
la redacción que solo puede hacer el equipo, más **cinco requisitos formales que hoy costarían nota**:

1. el registro de IA de Mateo y de Bryan;
2. el cuaderno de predicciones;
3. «un error corregido» (§3A.5);
4. los dos ejemplos socráticos;
5. los PDF con su nombre final.

## B. Qué se revisó y cómo

| Revisión | Resultado |
|---|---|
| Diferencias de cada commit desde `8604111` | Hallazgos en las secciones D y E |
| `pytest` | 101 pasan (99 anteriores y 2 nuevas de regresión) |
| `python codigo/correr_todo.py` completo (2 min 20 s) | Todos los pasos OK. Destapó E2 y E3. Tras corregirlos, las salidas numéricas coinciden con las del commit, salvo los tres CSV que E1 había dejado incompletos. |
| M1 · V1 y M2 · V1 (semillas 2026, 2027 y 2028) repetidas en un clon limpio con `requirements.txt` (SciPy 1.17.0; el equipo calibró con SciPy 1.16.3 de Anaconda) | Parámetros y NSE idénticos |
| Equifinalidad con 50 000 conjuntos desde cero | Muestra idéntica a la del commit |
| Métricas de las 11 soluciones recalculadas desde validación | Iguales (riesgo 2) |
| Orden hipótesis → resultados en `git log` | Cada hipótesis tiene un solo commit y nunca se editó después. Excepción a declarar: F5. |
| Historial del seguimiento manual | Orden esperado. Primero se verificó con la hoja vacía (`8a68799`, 90 falsos), después se llenó la hoja (`fb4de1e`) y la verificación dio 90 de 90 (`1719b5f`). 21 de los 90 valores difieren del valor del código redondeado, hasta en 2e−4 mm: lo esperable al calcular a mano con redondeos intermedios. |
| Cada cifra del borrador del informe frente a su CSV | El borrador ahora se arma desde los CSV (E5) |

## C. Estado por sección del enunciado

| § | Qué pide | Estado | Falta (quién) |
|---|---|---|---|
| 2 | Balance de largo plazo | Hecho; tabla y figura en el informe | Interpretación |
| 3.1–3.6 | Modelos y balance de masa | Hechos y probados | Saber explicarlos en el oral (todos) |
| 3A.4 | Pruebas físicas | 101 pruebas pasan | — |
| 3A.5 | Tabla proceso–ecuación–código | Hecha; anexo D del informe | — |
| 3A.5 | Seguimiento manual de dos días de HBV | `a_mano.csv` lleno; 90 de 90 coinciden; anexo E | — |
| 3A.5 | Un error o hipótesis corregido | **No cumple** (F3) | Escribirlo (Tomás) |
| 3A.6 | Dos ejemplos de diálogo socrático | **Falta** | Dos integrantes, uno cada uno |
| 3B.2 | Hipótesis antes de cada experimento | 9 de 9 en orden | Declarar F5 (Bryan) y F6 (Tomás) |
| 3B.2 | Cuaderno de predicciones exportado y anexado | **Falta** | Los tres (anexo B del informe) |
| 3B.3 | Auditoría del agente | 9 de 9 PASA (corrida en `5153fa4`) | Firmar con nombres y repetir sobre el commit final (F8) |
| 3B.4 | Declaración de IA | Solo la de Tomás | **Mateo y Bryan** (F1) |
| 3B.4 | Historial de Git | Completo, sin squash | Decir en `ia/` quién hizo cada commit (F2) |
| 4.1 | Nash | Resultados listos | Contraste con A1 (Mateo) |
| 4.2 | SCS-CN y tormentas (módulo C) | Resultados listos | Contraste con A3 (Mateo) |
| 5 | Calibración V1–V4 | 11 soluciones; tabla de parámetros y métricas | Contraste con C1 (Tomás) |
| 6.0 | Análisis profundo de M2 y M4b | Series, tres episodios, balances y τ | Contraste con A4 (Mateo) y B2 (Bryan) |
| 6.0A | Suelos: actividades 1 y 4 (núcleo); 2, 3 y 6 (módulo B) | Todas con resultados | Contraste con B3 (Bryan) |
| 6.1 | Firmas | Observadas y simuladas | Interpretación |
| 6.2 | Sensibilidad | M2 y M1 | Contraste con C2 (Tomás) |
| 6.3 | Equifinalidad | 0 aceptables con δ = 0.05 | **Decisión de Tomás** (F7) |
| 6.4 | Comparación de modelos | M1–M2 y M2–M4a–M4b, con costo y balance | Contraste con A2 (Mateo) y B1 (Bryan) |
| 7.1 | Informe | Borrador: 24 páginas más anexos, con todas las tablas y figuras | Recuadros naranjas (todos) |
| 7.1 | Presentación | Borrador de 16 diapositivas con figuras | El mensaje de cada una (todos) |
| 7.1 | PDF con nombre final y ZIP | **Falta** | Tomás, al cierre |

## D. Errores encontrados y corregidos en esta revisión

**E1 · Error real: dos scripts borraban los resultados de otro integrante.**
- `analisis_profundo.py --modelo M4b` reescribía `balance_por_episodio.csv` y `tiempos_de_vaciado.csv` solo con M4b.
- `comparaciones.py --parte M2_M4` reescribía `comparaciones.csv` solo con su parte.
- Lo mismo pasaba con `procedencia.json`.
- Evidencia en git: en `1d4dff4` (Mateo) esos CSV tenían 20 filas de M2 y 2 de M1–M2. Desde `5153fa4` (Bryan) solo quedaban las de M4b y M2–M4.
- Consecuencia: en `1719b5f` faltaba la evidencia numérica de A4 (balances y τ de M2) y de A2 (M1–M2).
- Corrección: `guardar_fusionando()` y `escribir_procedencia(..., fusionar=True)` en `codigo/experimentos/comun.py`. Cada parte reemplaza solo sus filas.
- Verificación:
  - se regeneraron los resultados, y las filas de M2 y de M1–M2 son idénticas a las de `1d4dff4`;
  - dos pruebas nuevas en `codigo/pruebas/test_experimentos_comun.py`.

**E2 · `correr_todo.py` no reproducía la equifinalidad entregada.** Corría con 5000 conjuntos, el valor
por defecto, pero los resultados del commit son de 50 000 (`234c15a`). Correr el pipeline los reemplazaba
en silencio. Ahora pasa `--n 50000`.

**E3 · `transito_nash.py` recalibraba en cada corrida** y agregaba una fila repetida al registro de
corridas. Ya había pasado una vez: el commit `4874361` («sdfsd») agregó una segunda fila de V1_M2N a
`registro_corridas.csv` (22:16:45), con parámetros y métricas idénticos a la primera. Es inofensiva y se
deja, porque el registro es histórico. Ahora el script reutiliza `parametros/soluciones/V1_M2N_s2026.json`
si existe; para recalibrar, `--recalibrar`.

**E4 · La equifinalidad no dejaba rastro para decidir.**
- Nuevo `resultados/equifinalidad/aceptables_segun_delta.csv`: cuántos conjuntos serían aceptables con δ de 0.05 a 0.30, sin volver a simular.
- Nueva opción `--delta`, que escribe en una subcarpeta aparte y no toca el análisis principal.

**E5 · El informe era un esqueleto.**
- Citaba una carpeta que no existe (`tabla_calibraciones/` en lugar de `tabla_final/`).
- Ahora `informe/generar_tablas_y_anexos.py` arma todas las tablas desde los CSV (`informe/tablas/`).
- También convierte con pandoc los anexos desde los `.md` (`informe/anexos/`).
- Ninguna cifra de resultados está copiada a mano.
- Compila: 24 páginas de cuerpo (límite 35) y 26 de anexos.

**Nota.** Al regenerar, las figuras cambian en bytes con matplotlib 3.10.8 frente a la 3.10.6 que usó el
equipo, pero no en contenido. Se dejaron las del commit.

## E. Lo que el equipo debe resolver (la IA no puede ni debe hacerlo, §3B.1)

**F1 · Falta la declaración de IA de Mateo y de Bryan (§3B.4).** En `ia/` solo están los archivos de
Tomás. §3B.4 pide, por integrante:
- herramientas y versiones;
- instrucciones principales;
- qué delegó;
- qué verificó y cómo;
- propuestas rechazadas o corregidas;
- su contribución.

**F2 · Historial de Git.**
- Los 13 commits salen como `togomezz1`.
- Varios mensajes no dicen nada: «das», «sdfsd», «asda», «csdcsdcsdcsdcsdc» y «dsada».
- No se debe reescribir el historial, porque §3B.4 lo pide completo.
- Hay que explicarlo: una tabla commit → integrante → qué contiene, en `ia/` y en el informe.

**F3 · «Un error corregido» (§3A.5) no describe ningún error.** La sección de
`auditoria/tabla_proceso_ecuacion_codigo.md` cuenta el seguimiento manual, que coincidió. Hay casos
reales y documentados para elegir; el equipo escoge uno que entienda y lo cuenta con sus palabras.
1. Calentamiento: primero se atribuyó a k₂ y la medición mostró que era FC (`ia/registro_gomez.md`, 12-dic).
2. E1 de esta revisión.
3. Hidrograma triangular con 0.988 mm por mm de lluvia efectiva, corregido a 1.000 (`codigo/scs_cn.py`).

**F4 · Faltan los dos ejemplos socráticos (§3A.6).** Cada uno necesita:
- la hipótesis inicial;
- la evidencia que la cuestionó;
- la conclusión.

Tienen que ser diálogos reales del equipo.

**F5 · Orden de B1 (§3B.2).**
- B1 se subió a las 22:07 (`20915f3`).
- Eso fue 9 minutos después de las calibraciones V1 de M4a y M4b (`13ade25`, 21:58), que ya mostraban su NSE de validación.
- El informe debe decir si Bryan las había visto.
- Lo demás está en orden: C1 y A1–A4 son anteriores a toda calibración, y ninguna hipótesis se editó después de su commit (`informe/tablas/orden_hipotesis.tex`).

**F6 · C2 dice «5000 muestras LHS».** El resultado usa 50 000, porque con 5000 hubo 0 aceptables y §6.3
pide ampliar el muestreo. No se edita la hipótesis; se declara en el informe.

**F7 · Equifinalidad: decisión de Tomás.**
- Con δ = 0.05 no hubo aceptables entre 42 804 conjuntos válidos.
- El mejor NSE en A de la muestra es 0.760; el umbral es 0.769.
- Sin aceptables no hay envolventes, y §7.1 las lista como contenido mínimo.
- Conjuntos aceptables según δ: 2 con 0.10, 14 con 0.15, 37 con 0.20, 90 con 0.25 y 177 con 0.30.
- Opciones:
  - (a) explicar solo la limitación;
  - (b) explicar la limitación y añadir un análisis complementario con δ = 0.20, el menor de la tabla con al menos 20 conjuntos, declarado como elegido después de ver la muestra.
- La opción (b) da envolventes y correlaciones sin tocar el análisis principal.

**F8 · Auditoría.**
- La revisión cruzada está firmada como «Integrante A, B, C». Hay que poner los nombres (A = Mateo, B = Bryan, C = Tomás).
- Los resultados son de `5153fa4`. Hay que repetirla sobre el commit final y subir el resultado.

**F9 · Cuaderno de predicciones.** No está en el repositorio. Cada integrante lo exporta desde la
página de la tarea.

**F10 · PDF finales.** `codigo/armar_zip.py` exige `informe/T3_202602_G01_informe.pdf` e
`informe/T3_202602_G01_presentacion.pdf` en el commit.

## F. Hechos que la discusión física no puede omitir

Son datos, sin interpretación; la interpretación es del equipo.

| Hecho | Dónde está |
|---|---|
| **Parámetros en el borde del rango:** LP en 1.0 en las 9 calibraciones de HBV; β en 0.5 en las 7 de M2 (0.69 en M4a y M4b); PERC en 10 mm/d en M4a y M4b; FC cerca de 800 mm con las semillas 2027 y 2028 y en V4; S_c en 1000 mm en M1 | `resultados/tabla_final/parametros_metricas.csv`; marca † en la tabla de parámetros |
| **ET simulada mayor que la de cierre:** M2 366 mm/año; ET de cierre 312; productos 279–330 | `resultados/tabla_final/et_largo_plazo.csv` |
| **Nieve que pasa de un año a otro**, según el SWE de CAMELS-CL de 1984 a 2015: (1) en U5 el SWE simulado llega a 3988 mm en M2 y a 4664 mm en M4b; (2) mediana del mínimo anual de cuenca: 150 mm en M2 y 383 en M4b, frente a 2 mm en CAMELS-CL; (3) mediana del máximo anual: 834 y 1019 mm, frente a 417; (4) correlación diaria 0.86; (5) en el bloque B el SWE de cuenca baja 166 mm en M2 y 406 en M4b | `resultados/nieve/swe_vs_camels_*.csv` (nuevo, `codigo/experimentos/nieve_vs_camels.py`); filas «B completo» del balance por episodio |
| **El tránsito de Nash colapsa:** k = 0.101 d (borde inferior), n = 1.03 y NSE idéntico al de M2; con eventos, n = 1.26 y k = 3.86 d | `resultados/nash/comparacion_con_sin_nash.csv` |
| **NSE de M1:** −0.06 en A y en B | Tabla de calibraciones |
| **Transferencia entre años secos y húmedos:** V3 (húmedos → secos), NSE de validación 0.37; V4 (secos → húmedos), 0.79 | Tabla de calibraciones |
| **La semilla 2026** convergió a un NSE algo menor (0.819 frente a 0.821), con TT y CFMAX distintos (1.78 y 3.71 frente a 2.59 y 5.91) | Tabla de parámetros |

## G. Archivos que cambió o creó la IA en esta revisión (sin commit)

| Tipo | Archivos |
|---|---|
| Código | `codigo/experimentos/comun.py`, `analisis_profundo.py`, `comparaciones.py`, `transito_nash.py`, `equifinalidad.py`, `codigo/correr_todo.py` |
| Código nuevo | `codigo/experimentos/nieve_vs_camels.py`, `codigo/pruebas/test_experimentos_comun.py`, `informe/generar_tablas_y_anexos.py` |
| Resultados regenerados | `resultados/analisis_profundo/{balance_por_episodio,tiempos_de_vaciado}.csv`, `resultados/comparaciones/comparaciones.csv` y las `procedencia.json` |
| Resultados nuevos | `resultados/equifinalidad/aceptables_segun_delta.csv`, `resultados/nieve/` |
| Informe | `informe/informe.tex`, `informe/presentacion.tex`, `informe/tablas/`, `informe/anexos/` |
| Documentos | este archivo, `PASO_A_PASO_T3.md`, `README.md`, `ia/registro_gomez.md` |

No se tocaron:
- `parametros/rangos.yaml`, `protocolo.yaml` ni `calibracion.yaml` (riesgo 8);
- las soluciones;
- las hipótesis;
- la revisión del equipo en la auditoría.

---

# Estado del 12-dic por la tarde (histórico)

## 0. Estado al 12-dic (tarde)

**Remoto (consultado el 12-dic).** `origin/main` está en `08d4b7f`: la base de datos de Mateo, el PR #1
de Tomás (persona C) y el reparto para 3 integrantes (`6ec6e23`, Mateo). La única otra rama,
`persona-c-experimentos`, ya está fusionada. No hay forks, PR abiertos ni issues. **Mateo y Bryan no
han subido código de modelos.** Si tienen algo local, hay que compararlo con la rama nueva antes de fusionar.

**Lo que se hizo el 12-dic** en la rama `completar-nucleo-t3`, todavía sin commit. Lo escribió la IA
con Tomás; el detalle está en `ia/registro_gomez.md`:

| Pieza | Archivos | Verificación |
|---|---|---|
| Lectura de forzantes y caudal | `codigo/lectura.py` | Nunca lee q al simular (riesgo 1 de la auditoría) |
| Modelos M1, nieve y HBV | `codigo/modelos.py` | Laboratorios 1, 2 y 4; transcripción literal del enunciado (riesgo 6) |
| Simulador único M1, M2, M2N, M4a y M4b | `codigo/simular.py` | Lote = corrida individual (diferencia < 1e−15); experimento gemelo de M2 recupera los 8 parámetros |
| Balance independiente | `codigo/balance.py` | Cierra en los 5 modelos (≈ 7e−13 mm por día) |
| Tránsito de Nash | `codigo/nash.py` | Pesos = integrales del hidrograma gamma; volumen conservado; laboratorio 6 |
| Balance de largo plazo (§2) | `codigo/balance_largo_plazo.py`, `resultados/balance_largo_plazo/` | C = 0.70; ET de cierre 312 mm/año frente a 279–330 de los productos de la Tarea 2 |
| Calentamiento (§5.1) | `codigo/calentamiento.py`, `resultados/calentamiento/` | Hallazgo: 24–28 % de los conjuntos de HBV no se estabilizan sin ciclos previos (decisión de Tomás) |
| SCS-CN y tormentas (módulo C) | `codigo/scs_cn.py`, `codigo/experimentos/tormentas_scs.py`, `parametros/tormentas_scs.yaml` | Laboratorios 7 y 8 exactos; volumen = 1.000 |
| Suelos (§6.0A) | `codigo/suelos.py`, `codigo/experimentos/actividades_suelos.py`, `parametros/parametrizaciones_hbv.yaml` | Laboratorios 10 y 11; actividades 1 y 3 hechas; la 2, la 4 y la 6 esperan la hipótesis B3 |
| Experimentos §4 y §6 | `codigo/experimentos/` (8 scripts) | Probados solo con caudal **sintético** (`--prueba`); cada uno exige su hipótesis con commit |
| Auditoría (§3B.3) | `auditoria/correr_auditoria.py` | 7 PASA y 2 PENDIENTE (los riesgos 2 y 8 necesitan las calibraciones reales) |
| Evidencias de comprensión (§3A.5) | `auditoria/tabla_proceso_ecuacion_codigo.md`, `auditoria/seguimiento_hbv.py`, `figuras/esquemas/` | El verificador del seguimiento manual acepta un cálculo independiente (90/90) |
| Hipótesis | `hipotesis/A1…A4`, `B1…B3` (plantillas **sin predicciones**) | — |
| Entrega | `codigo/correr_todo.py`, `codigo/armar_zip.py`, `README.md`, `informe/*.tex` | ZIP de prueba: descomprimido, `git status` limpio y 99 pruebas pasan desde cero |

**Estado por sección del enunciado:**

| § | Qué pide | Estado al 12-dic | Falta (quién) |
|---|---|---|---|
| 2 | Balance de largo plazo | Calculado y graficado | Interpretación (todos) |
| 3.1–3.4, 3.6 | Modelos y balance de masa | Hechos y probados | Que cada uno pueda explicarlos (todos) |
| 3A.4 | Pruebas físicas | 99 pruebas pasan | — |
| 3A.5 | Tabla proceso–ecuación–código; seguimiento manual de dos días de HBV; un error corregido | Tabla y hoja listas | Revisar la tabla, hacer el seguimiento a mano y escribir el error (todos) |
| 3A.6 | Dos ejemplos de diálogo socrático | — | Todos |
| 3B.2 | Hipótesis antes de cada experimento | 9 plantillas | C1, C2 (Tomás); A1–A4 (Mateo); B1–B3 (Bryan) |
| 3B.3 | Auditoría del agente | 7 PASA, 2 PENDIENTE | Volver a correr tras calibrar; revisión cruzada (Bryan coordina) |
| 3B.4 | Declaración de IA | Registro de Tomás por confirmar | Registros de Mateo y Bryan |
| 4.1 | Nash | Script listo | A1 (Mateo) |
| 4.2 | SCS-CN y tormentas | Script y configuración propuesta | Sitio y A3 (Mateo) |
| 5 | Calibración V1–V4 | Lista para correr (≈ 10 min) | Decisiones de calentamiento y rangos, y C1 (Tomás) |
| 6.0 | Análisis profundo de M2 y M4b | Script listo | A4 (Mateo), B2 (Bryan) |
| 6.0A | Física de suelos | Actividades 1 y 3 hechas | Actividades 2, 4 y 6 con B3 (Bryan) |
| 6.1 | Firmas | Observadas hechas; simuladas, script listo | Calibraciones |
| 6.2–6.3 | Sensibilidad y equifinalidad | Scripts listos | C2 (Tomás) |
| 6.4 | Comparación de modelos | Scripts listos | A2 (Mateo), B1 (Bryan) |
| 7.1 | Informe, presentación y ZIP | Esqueletos en LaTeX; `armar_zip.py` probado | Redacción (todos); congelar el domingo a las 4 p. m. |

**Riesgos para el fin de semana:**
1. Todo depende de que Tomás decida el calentamiento y los rangos y suba C1 **hoy**; sin eso nadie
   puede correr experimentos.
2. Si Mateo o Bryan tienen modelos propios sin subir, hay que elegir una sola versión antes de calibrar.
3. Las hipótesis tienen que quedar en un commit antes de cada corrida. Los scripts lo exigen, así que
   una hipótesis tardía retrasa el resultado, no lo invalida.

---

# Revisión del 9-dic (histórico)

> **Documento interno del equipo** (queda en el historial de Git, así que también viaja en el ZIP). Lo preparó Tomás Gómez (persona C) con Claude Code; el registro está en `ia/registro_gomez.md`.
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
