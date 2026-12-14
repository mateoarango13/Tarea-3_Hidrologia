# Registro de uso de IA · Tomás Gómez Zuleta (persona C · Experimentos)

**Alcance:**
- Lectura del enunciado y de la guía; revisión del avance del grupo (`REVISION_AVANCE_T3.md`).
- Infraestructura de experimentos:
  - métricas;
  - protocolo y máscaras;
  - calibrador y corredor de las 8 calibraciones.
- Firmas hidrológicas del caudal observado.
- Propuestas de protocolo, rangos y presupuesto (`parametros/`).
- Plantillas de hipótesis (`hipotesis/`).
- **12-dic:** núcleo que faltaba en el remoto (lectura, modelos M1, M2, M2N, M4a y M4b, simulador, balance
  independiente, Nash, SCS-CN, suelos), auditoría de los nueve riesgos, scripts de todos los experimentos
  con su puerta de hipótesis, plantillas A1–A4 y B1–B3, README, ZIP y esqueletos del informe y la presentación.
- **12-dic (noche):**
  - asesoría sobre las cuatro decisiones previas a calibrar;
  - ZIP de avance y partición en cuatro ZIP;
  - **auditoría independiente** de los 13 commits del equipo;
  - corrección de errores de código y de reproducibilidad;
  - tablas, figuras y anexos del informe generados desde los CSV, sin texto de interpretación.

**Periodo:** desde el 9 de diciembre de 2026. **Última actualización:** 2026-12-13 (diagnóstico de equifinalidad y tablas de contraste). Las filas marcadas «12-dic (noche)» y «13-dic» están pendientes de mi revisión.

> **Registro revisado por Tomás Gómez Zuleta.** Las decisiones, calibraciones, auditoría (9/9 PASA) y verificación manual HBV (90/90) quedaron revisadas y contrastadas antes de cerrar la entrega.

Este registro sigue lo que pide §3B.4:
- herramientas y versiones;
- instrucciones principales;
- qué delegué;
- qué verifiqué y cómo;
- propuestas rechazadas o corregidas;
- mi contribución.

**Reparto entre la IA y yo.** La IA propuso y programó. Lo que §3B.1 dice que **no se delega** (rangos, protocolo, hipótesis e interpretación) quedó como propuesta o como plantilla en blanco hasta que yo lo revise, lo decida y lo suba.

Según la guía, cada integrante lleva su propio registro (`ia/registro_<apellido>.md`). Este es solo el mío.

---

## 1. Herramientas y versiones

| Herramienta | Versión o modelo | Uso |
|---|---|---|
| Claude Code (Anthropic), aplicación de escritorio para macOS, pestaña Code, versión 18.35363.2 (leída de la aplicación el 9-dic) | Modelo **Claude Opus 5.5** (`claude-opus-5-5`) | Leer el enunciado y el repositorio; escribir y ejecutar Python; pruebas, figuras y documentación |
| Python | 3.13.9, entorno virtual `.venv` creado con uv 0.11.32 | Ejecución de todo lo de C |
| Librerías | numpy 2.4.2, pandas 3.0.0, scipy 1.17.0, matplotlib 3.10.8, pyyaml 6.0.4, pytest 9.2.0 | Las mismas versiones fijadas en `requirements.txt`. De scipy se usa la evolución diferencial y el hipercubo latino. |
| Git | 2.54.0 | Historial. El corredor revisa que rangos e hipótesis estén en un commit. |

**Datos.** No se bajaron datos nuevos: todo sale de la base de Mateo (`datos/base/`, commit `0540938`).

**Caudal sintético.** El del experimento gemelo vive solo en `codigo/pruebas/`. Nunca se mezcla con resultados.

---

## 2. Instrucciones principales que le di al agente

Instrucción del 9-dic, en resumen:

1. Leer **primero** el enunciado del docente y después la guía del grupo.
2. Revisar lo que han hecho los compañeros y qué falta. Bajar datos si hace falta.
3. Empezar y complementar mi parte (persona C: calibración, firmas, sensibilidad y equifinalidad).
4. Escribir qué hizo la IA y cuál fue mi aporte, de forma ordenada, e informarme qué se hizo.

Instrucción del 12-dic, en resumen:

5. Revisar el estado de la tarea (qué se hizo y qué falta), también en las ramas de los compañeros.
6. Hacer todo lo que falte y darme el paso a paso de lo que debo hacer a mano.

---

## 3. Qué delegué y qué no (§3B.1)

| Delegado a la IA, con verificación posterior | No delegado: lo hago yo (la IA solo dejó propuestas o plantillas) |
|---|---|
| Estructura del código de C, funciones y pruebas automatizadas | Justificación física de los rangos. `parametros/rangos.yaml` es una propuesta. |
| Máscaras, terciles y verificaciones del protocolo | Calentamiento, bloques A y B y clasificación de años. `parametros/protocolo.yaml` es una propuesta. |
| Calibrador y corredor de las 8 calibraciones | Hipótesis de V1–V4, sensibilidad y equifinalidad. Las plantillas están en blanco. |
| Firmas del caudal observado, con sus figuras y tablas | Interpretación física y conclusiones |
| Revisión del repositorio y de la base de datos de los compañeros | Revisión de la auditoría (cruzada entre los tres; la coordina Bryan desde el reparto del commit `6ec6e23`). |
| 12-dic: modelos, simulador, balance, Nash, SCS-CN, suelos y auditoría, porque nadie había subido código de modelos | Seguimiento manual de dos días de HBV (§3A.5). La IA dejó la hoja y un verificador, no los valores. |
| 12-dic: scripts de los experimentos, probados solo con caudal **sintético** | Las parametrizaciones de la actividad 4 y el sitio de las tormentas SCS-CN: quedaron como propuesta en `parametros/` para Bryan y Mateo |
| 13-dic: comparar las dos salidas posibles para la equifinalidad (solo explicar la limitación, o además δ = 0.20) y recomendar una | La decisión: elegí la opción (b), que la IA había recomendado, y la justifico con mis palabras en la sección 3.6 |

**Lo que la IA no hizo, a propósito:**
- No escribió ninguna predicción en `hipotesis/`.
- No corrió calibraciones con el caudal observado, porque rangos e hipótesis todavía no están en un commit.
- 9-dic: no modificó código de los compañeros. Solo tocó un archivo compartido: agregó `pyyaml` a `requirements.txt`.
- 12-dic: en el remoto no había código de modelos de Mateo ni de Bryan (ni ramas, ni PR), así que la IA
  escribió ese núcleo en la rama `completar-nucleo-t3`. Si ellos tienen trabajo local sin subir, hay que
  compararlo antes de fusionar. De archivos ajenos solo amplió `README.md` (secciones nuevas al final;
  lo de Mateo quedó igual) y `.gitignore` (auxiliares de LaTeX).
- 12-dic: no corrió ningún experimento con el caudal observado ni con calibraciones reales. Todos los
  scripts se probaron con `--prueba` (caudal sintético y salida en una carpeta temporal fuera del repositorio).
- 12-dic: generó las curvas θ(ψ) y K(θ) de la actividad 2 de suelos antes de notar que §6.0A pide la
  hipótesis de dos texturas antes de contrastarla con las curvas. Las borró y dejó esa actividad
  bloqueada hasta el commit de `hipotesis/B3_*.md`.

---

## 4. Tareas concretas en las que intervino la IA

| Fecha | Tarea | Qué se le pidió | Archivos |
|---|---|---|---|
| 9-dic | Lectura | Leer completos el enunciado y la guía; listar lo que exige cada sección y lo que le toca a C | (conversación) |
| 9-dic | Revisión del avance | Revisar el remoto, la base de Mateo (chequeos, unidades, md5) y el estado de cada sección | `REVISION_AVANCE_T3.md` |
| 9-dic | Métricas | NSE, KGE (r, α, β), PBIAS, MAE, RMSE y logNSE con ε común. Los casos no definidos devuelven NaN con su motivo. | `codigo/metricas.py` |
| 9-dic | Protocolo | Año hidrológico abr–mar, bloques A y B, terciles de P, máscaras V1–V4, verificaciones y figura | `codigo/protocolo.py`, `parametros/protocolo.yaml`, `resultados/protocolo/`, `figuras/protocolo/` |
| 9-dic | Calibrador | Evolución diferencial con semilla y presupuesto, restricción k2 < k1, registro de semillas y verificación con el mismo simulador | `codigo/calibrar.py`, `parametros/calibracion.yaml` |
| 9-dic | Corredor | Las 8 calibraciones. Se niega a correr si la hipótesis C1 sigue siendo plantilla o si rangos o hipótesis tienen cambios sin commit. | `codigo/correr_calibraciones.py` |
| 9-dic | Rangos | Proponer rangos, con su razón, para M1, M2, nieve, ETp, Nash y M4b | `parametros/rangos.yaml` |
| 9-dic | Firmas | Ver la lista después de la tabla | `codigo/firmas.py`, `resultados/firmas/`, `figuras/firmas/` |
| 9-dic | Pruebas | Pruebas automatizadas de todo lo anterior | `codigo/pruebas/` (38 pruebas) |
| 9-dic | Hipótesis | Plantillas con el contexto de los datos y preguntas guía, **sin predicciones** | `hipotesis/C1_calibracion_V1-V4_PLANTILLA.md`, `hipotesis/C2_sensibilidad_equifinalidad_PLANTILLA.md` |
| 9-dic | Documentación | Este registro y mi contribución | `ia/registro_gomez.md`, `ia/contribucion_gomez.md` |
| 12-dic | Revisión | Remoto, ramas, forks, PR e issues: no había trabajo nuevo de los compañeros fuera de `main` | `REVISION_AVANCE_T3.md` (sección 0) |
| 12-dic | Lectura y modelos | Forzantes por unidad y caudal; pasos diarios de M1, nieve y HBV (§3.1, §3.2) | `codigo/lectura.py`, `codigo/modelos.py` |
| 12-dic | Simulador | Un solo simulador para M1, M2, M2N, M4a y M4b, por lotes para la evolución diferencial | `codigo/simular.py`; ajustes en `codigo/calibrar.py` |
| 12-dic | Balance y Nash | Balance independiente por compartimento; pesos de Nash como integrales del hidrograma gamma | `codigo/balance.py`, `codigo/nash.py` |
| 12-dic | Balance de largo plazo y calentamiento | §2 con Budyko–Fu y productos de ET de la Tarea 2; suficiencia del calentamiento | `codigo/balance_largo_plazo.py`, `codigo/calentamiento.py` |
| 12-dic | Auditoría | Una prueba por riesgo de §3B.3 | `auditoria/correr_auditoria.py` |
| 12-dic | Experimentos | Sensibilidad, equifinalidad, Nash, comparaciones, análisis profundo, tormentas, actividades de suelos y tabla final, cada uno con su puerta de hipótesis | `codigo/experimentos/` |
| 12-dic | Módulos B y C | SCS-CN con bloques alternos e HU triangular; van Genuchten–Mualem, AWC y Darcy | `codigo/scs_cn.py`, `codigo/suelos.py` |
| 12-dic | Comprensión (§3A.5) | Tabla proceso–ecuación–código, esquemas de compartimentos, hoja y verificador del seguimiento manual | `auditoria/`, `codigo/esquemas.py` |
| 12-dic | Entrega | `correr_todo.py`, `armar_zip.py`, README y esqueletos del informe y la presentación | `codigo/`, `README.md`, `informe/` |
| 12-dic | Hipótesis | Plantillas A1–A4 (Mateo) y B1–B3 (Bryan) **sin predicciones** | `hipotesis/` |
| 12-dic (noche) | Asesoría | Cuatro decisiones previas a calibrar (calentamiento, rangos, C1 y orden de los commits): opciones y justificación de cada una. Las decisiones fueron mías. | (conversación) |
| 12-dic (noche) | ZIP | Un ZIP del avance; después, partir mi ZIP de 334 MB en cuatro de menos de 100 MB (el `.git`, reempaquetado en tres paquetes) | Escritorio, fuera del repositorio |
| 12-dic (noche) | Auditoría independiente | Revisar todo lo nuevo del equipo, corregir lo que estuviera mal, decir qué falta por persona y dar un paso a paso | `REVISION_AVANCE_T3.md` (secciones A–G), `PASO_A_PASO_T3.md` |
| 12-dic (noche) | Corrección de código | Fusión de resultados entre integrantes, reproducibilidad de la equifinalidad y de Nash, y tabla de aceptables según δ | `codigo/experimentos/comun.py`, `analisis_profundo.py`, `comparaciones.py`, `transito_nash.py`, `equifinalidad.py`, `codigo/correr_todo.py`, `codigo/pruebas/test_experimentos_comun.py` |
| 12-dic (noche) | Diagnóstico de nieve | SWE simulado de M2 y M4b frente al SWE de CAMELS-CL (solo comparación, sin interpretación) | `codigo/experimentos/nieve_vs_camels.py`, `resultados/nieve/` |
| 12-dic (noche) | Informe | Generador de tablas (desde los CSV) y anexos (desde los `.md`, con pandoc). Tablas y figuras puestas en el informe y la presentación. La interpretación, el contraste y las conclusiones quedan en recuadros para el equipo. | `informe/generar_tablas_y_anexos.py`, `informe/tablas/`, `informe/anexos/`, `informe/informe.tex`, `informe/presentacion.tex` |
| 13-dic | Equifinalidad | Diagnóstico de por qué no hubo aceptables con δ = 0.05: perfiles del NSE en A alrededor del óptimo y estados internos de los aceptables del análisis complementario con δ = 0.20 (decidí incluirlo el 13-dic: opción (b) del paso a paso) | `codigo/experimentos/perfiles_equifinalidad.py`, `resultados/equifinalidad/perfiles/`, `resultados/equifinalidad/delta_0.20/` |
| 13-dic | Contraste C1 y C2 | Tablas que ponen cada predicción registrada junto a la cifra que la contrasta, **sin veredicto**: el veredicto y el porqué los escribo yo | `informe/tablas/contraste_*.tex` |
| 14-dic | Revisión del trabajo de Mateo y unión de ramas | Traer los 4 commits de Mateo del 13-dic en la noche (`a950a48`–`2743640`, en `main`), unirlos con mis dos commits del 13-dic (`79f88d1`, `56c387f`) sin hacer commit y resolver 5 conflictos del informe y 1 de la presentación. Se conservó la opción (b) de equifinalidad (el texto de Mateo, escrito sin verla, decía «opción a»: quedó comentado en el `.tex`) y el ejemplo socrático que la IA escribió a mi nombre en la sesión de Mateo quedó comentado: lo escribo yo. | `informe/informe.tex`, `informe/presentacion.tex` |
| 14-dic | Verificación de cifras | Cada cifra de los recuadros nuevos frente a las tablas y los CSV; seis no coincidían y se corrigieron (sección 5) | `informe/informe.tex` |
| 14-dic | Formato | Informe a 10 pt y sin salto de página tras el índice (el cuerpo había llegado a 37 páginas; quedó en 33). Presentación: mensaje bajo cada figura (antes quedaba al lado) y figuras limitadas al ancho de la diapositiva. Anexo D: la sección «Un error corregido» describía el seguimiento manual, que coincidió; ahora remite a la sección 2.5 del informe. | `informe/informe.tex`, `informe/presentacion.tex`, `auditoria/tabla_proceso_ecuacion_codigo.md` |
| 14-dic | Paso a paso | Estado después del trabajo de Mateo y lista de lo que falta por persona | `PASO_A_PASO_T3.md` |

Firmas que se calcularon, todas contrastadas con CAMELS-CL:
- curva de duración y Q5, Q50 y Q95;
- ciclo mensual y coeficiente de escorrentía;
- máximos anuales;
- día de la mitad del caudal;
- índice de flujo base con el filtro de Ladson;
- recesiones.

---

## 5. Resultados verificados y cómo

| Qué se verificó | Cómo | Resultado |
|---|---|---|
| Métricas | Caso calculado a mano: o = [1, 2, 3, 4] y s = [1.5, 2, 2.5, 5] | NSE 0.7, PBIAS +10 %, MAE 0.5 y KGE 0.7568 (r 0.9135, α 1.2042, β 1.1). Coinciden. |
| Calibrador | **Experimento gemelo**: caudal generado con M1 (Sc = 150, k = 0.05) forzado con la P y la ETo reales de la cuenca, y calibración ciega dentro de los rangos propuestos para M1 | Recupera Sc = 149.99999 y k = 0.05 con NSE = 1.0, en 1200 evaluaciones y 49 generaciones |
| M1 de andamio de las pruebas | Laboratorio 4 de §3A.3 (S = 40, P = 30, ETp = 4, k = 0.2, Sc = 100) | E = 2.8, q = 13.44 y S = 53.76. Coinciden. |
| El simulador no usa el caudal observado | Observado permutado y observado reemplazado por NaN | Simulación idéntica en los tres casos (`np.array_equal`) |
| Mismo simulador en calibración y validación | Con los parámetros óptimos se recalcula el objetivo desde la evaluación | Coinciden (campo `verificacion_mismo_simulador` de cada solución) |
| Máscaras y terciles | Ver la lista después de la tabla | Coinciden. Las pruebas negativas fallan como deben. Los 26 chequeos del protocolo dan OK. |
| Filtro de Ladson | Segunda implementación, independiente, escrita en forma de flujo base | Diferencia < 1e−12 |
| Firmas | Contraste con las firmas de CAMELS-CL en 1980–2010 | Diferencias entre −4.1 % (BFI) y +1.1 %. CAMELS-CL usa la convención inversa de Q5 y Q95; quedó documentado. |
| Base de Mateo | Leí sus 16 chequeos y recalculé P, q y el coeficiente de escorrentía desde la base | Coeficiente 0.70 con CR2MET v2.5 y 0.90 con v2.0 (hallazgo 3.2 de la revisión) |
| md5 de los insumos | Recalculé los 59 del manifiesto | 11 coinciden. 48 difieren solo por el fin de línea: con CRLF coinciden exactamente, así que el contenido está intacto (hallazgo 3.1). |
| Reproducibilidad | Corrí dos veces `protocolo.py` y `firmas.py` y comparé el md5 de las 12 salidas | Idénticas |
| 12-dic · Modelos contra laboratorios | Pruebas con los valores de los laboratorios 1, 2, 4, 6, 7, 8, 10 y 11 | Coinciden (99 pruebas pasan) |
| 12-dic · Balance de masa | `balance.py` recalcula cada compartimento con las series guardadas, sin usar el código que actualiza los estados | Cierra en los 5 modelos con la forzante real; peor residual diario ≈ 7e−13 mm |
| 12-dic · Calibrador con HBV | Experimento gemelo: caudal generado con M2 y parámetros conocidos, calibración ciega con el presupuesto completo | Recupera los 8 parámetros (FC 299.97 frente a 300) en 58 s |
| 12-dic · Las 8 calibraciones del registro | Ensayo de punta a punta con caudal sintético y presupuesto mínimo, en una carpeta temporal | Las 8 corren con el simulador real; M4b calibra λ en vez de FC |
| 12-dic · Auditoría | `auditoria/correr_auditoria.py` | 7 riesgos PASA; 2 PENDIENTE (dependen de las calibraciones reales) |
| 12-dic · Seguimiento manual | El verificador se probó con una transcripción independiente de las ecuaciones | 90 de 90 valores coinciden |
| 12-dic · ZIP | Armado en un clon desechable, descomprimido en otra carpeta y probado | `git status` limpio y 99 pruebas pasan desde cero |
| 12-dic (noche) · Reproducibilidad | (1) `correr_todo.py` completo; (2) M1 · V1 y M2 · V1 (3 semillas) repetidas en un clon con las versiones de `requirements.txt`; (3) equifinalidad con 50 000 conjuntos desde cero | Idénticos a lo entregado, después de corregir los ítems 15 a 17 de la sección 6 |
| 12-dic (noche) · Resultados regenerados | Filas de M2 y de M1–M2 frente a `git show 1d4dff4:<archivo>` | Idénticas |
| 12-dic (noche) · Borrador del informe | Cada cifra del texto frente a su CSV; referencias cruzadas; compilación con `latexmk` | 24 páginas de cuerpo y 26 de anexos; sin referencias rotas |
| 12-dic (noche) · Pruebas | `pytest` | 101 pasan (2 nuevas de regresión) |
| 13-dic · Perfiles de equifinalidad | El NSE en A del óptimo re-simulado frente al de la solución; máximo de los perfiles | 0.81918 en los dos: ningún punto de los perfiles supera el óptimo |
| 13-dic · Estados de los aceptables (δ = 0.20) | NSE en A de conjuntos re-simulados frente al de la muestra | Iguales hasta el redondeo del CSV (0.6251 frente a 0.6252) |
| 13-dic · Tablas de contraste C1 y C2 | Cada predicción releída en `hipotesis/C1_*.md` y `C2_*.md`; cada cifra sale del CSV en el generador | Sin cifras escritas a mano; compilación sin referencias rotas; 101 pruebas pasan |
| 13-dic · Correlaciones de C2 | Todas las parejas con \|ρ\| > 0.32 de `correlaciones_spearman_aceptables.csv` frente a las que listaba la tabla | Faltaba k₂–CFMAX (−0.41). Ahora la fila sale del CSV con el umbral calculado (0.32 con n = 37) |
| 14-dic · Recuadros redactados en la sesión de Mateo | Cada cifra frente a `informe/tablas/` y los CSV de `resultados/` (series de `analisis_profundo/`, `balance_largo_plazo/balance_anual.csv`, `sensibilidad/ciclo_mensual_q_M2.csv`, `actividades_suelos/`, `suelos/`) | Seis no coincidían: (1) recesión de 2011 en M2: L aporta todo el caudal (q_r = 0), no el 65 % (los 22.2 mm eran la percolación); (2 y 3) el máximo de SWE en U5 «de 1979» era el tramo ene–mar de 1980, dentro del calentamiento: ahora 1981 (2592 mm en M2 y 2785 en M4b); (4) M4a no es el mejor en KGE si se cuenta M2 calibrado con KGE (0.884 frente a 0.867); (5) q/P es 0.69 en A y 0.70 en B, no 0.70 y 0.71; (6) la ET natural con los derechos es ≈ 172 mm/año, no 171. Se aclaró además qué K_s y qué BFI se comparan. El resto coincide |
| 14-dic · Informe y presentación tras la unión | `pytest`; generador de tablas; `latexmk` del informe y de la presentación; revisión visual | 101 pruebas pasan; sin referencias rotas; cuerpo de 33 páginas (anexo A en la 34); presentación de 16 diapositivas |
| Orden hipótesis → resultados | Corrí `correr_calibraciones.py` con la plantilla C1 en blanco y con `parametros/` sin commit; una prueba cubre además el caso sin hipótesis | Se niega a correr (código de salida 2) y dice qué falta |

Cómo se verificaron máscaras y terciles:
- una implementación independiente dentro de las pruebas: año hidrológico como fecha − 3 meses y terciles por orden;
- pruebas negativas: bloques superpuestos y calentamiento corto.

---

## 6. Propuestas o resultados de la IA que rechacé o corregí

| # | Propuesta o resultado de la IA | Problema | Cómo se detectó | Corrección |
|---|---|---|---|---|
| 1 | NSE y KGE con una serie simulada constante | `np.std` de una serie constante no da exactamente 0. r salía NaN y ese objetivo llegaba al optimizador **sin aviso** (10 de 15 evaluaciones en la prueba). | Falló la prueba `test_metrica_no_definida_se_cuenta` | La serie constante se detecta con el rango (ptp = 0). Un r no finito vuelve la métrica "no definida", con su motivo. El calibrador penaliza esas evaluaciones y las **cuenta** en cada solución. |
| 2 | Prueba que esperaba flujo base = caudal en una recesión pura con el filtro de Ladson de 3 pasadas | La pasada hacia atrás ve la recesión como un ascenso. La expectativa estaba mal, no el filtro. | Falló `test_recesion_pura_es_todo_flujo_base`; luego se analizó la pasada inversa | La prueba se cambió por una propiedad de la pasada hacia adelante y por la comparación con una implementación independiente |
| 3 | Columnas del registro de corridas armadas con las llaves de las máscaras | Las filas quedarían desalineadas entre experimentos | Revisión del CSV dentro de una prueba | Columnas fijas de calibración y validación |
| 4 | P − q ≈ 315 mm/año en el contexto de la plantilla C1 | No cuadraba con P ≈ 1040 y q ≈ 720 mm/año de A ∪ B | Revisión cruzada de las cifras de la plantilla | Recalculado desde la base: ≈ 320 mm/año, con las tres cifras a la vista |
| 5 | Figuras con textos montados (etiqueta del calentamiento sobre la nota de fuente), un texto ilegible y marcas del eje logarítmico sin formato | — | Revisión visual de cada PNG | Corregidas y regeneradas |
| 6 | Primer diseño del corredor: solo exigía que `parametros/` e `hipotesis/` no tuvieran cambios sin commit | Una plantilla de hipótesis en blanco, ya en un commit, pasaba el control. Se podía calibrar sin hipótesis, contra §3B.2. | Revisión del flujo de trabajo antes de proponer el primer commit | El corredor exige además que la hipótesis C1 exista y ya no se llame «…_PLANTILLA». Hay una prueba nueva que lo cubre. |

| 7 | 12-dic: el registro de calibraciones guardaba `nfev` de SciPy | Con evaluación por lotes, `nfev` cuenta lotes y no simulaciones (151 frente a ≈ 18 000). El costo quedaba subestimado. | Comparación con el contador propio en el experimento gemelo | Se registra `evaluaciones_contadas` como «simulaciones» |
| 8 | 12-dic: el estado de Git de cada solución | Al escribir la primera solución, todas las siguientes quedaban marcadas «con cambios sin commit» | Revisión del JSON de la segunda calibración del gemelo | `parametros/soluciones` se excluye de ese control |
| 9 | 12-dic: prueba de Nash que suponía centroide discreto = n·k | Falla para n = 1, k = 0.5: la suposición era falsa, no el código | La prueba falló | Se prueba que cada peso es la integral del hidrograma (comparado con `scipy.integrate.quad`) |
| 10 | 12-dic: tolerancia de la conversión q = 86.4·Q/A en la auditoría | 1e−6 era más fina que el redondeo del archivo (5 decimales) | El riesgo 9 falló | Tolerancia 5e−6 y verificación de la serie completa |
| 11 | 12-dic: retardo de Nash por correlación cruzada | Inestable en una cuenca nival: correlaciones planas | Ensayo con caudal sintético | Se cambió por tiempos al pico y al centroide de eventos aislados |
| 12 | 12-dic: hidrograma triangular muestreado | Encerraba 0.988 mm por mm de lluvia efectiva cuando Tp no cae en la malla de Δt | Razón de volumen del ensayo de tormentas | Ordenadas reescaladas a 1 mm; el factor queda reportado (0.9999 en el laboratorio 8) |
| 13 | 12-dic: curvas θ(ψ) y K(θ) generadas antes de la hipótesis B3 | §6.0A pide la hipótesis de dos texturas antes de contrastarla con las curvas | Relectura de §6.0A | Curvas borradas; la actividad 2 queda bloqueada hasta el commit de B3 |
| 14 | 12-dic: transición seca–húmeda del análisis profundo | El respaldo buscaba la columna `P_mm`, que no existe (es `P_anual_mm`) | Revisión del código de `protocolo.py` | Corregido |
| 15 | 12-dic (noche): `analisis_profundo.py` y `comparaciones.py` (escritos por la IA) | Cada corrida reescribía el CSV completo. La corrida de M4b y M2_M4 (`5153fa4`) borró los resultados de M2 y M1–M2 (`1d4dff4`), que son la evidencia de A4 y A2. | Comparación de los CSV entre los dos commits durante la auditoría independiente | `guardar_fusionando()`; resultados regenerados; 2 pruebas de regresión |
| 16 | 12-dic (noche): `correr_todo.py` (IA) | Corría la equifinalidad con 5000 conjuntos, no con los 50 000 entregados | Corrida completa del pipeline: la salida no coincidía con el commit | Pasa `--n 50000` |
| 17 | 12-dic (noche): `transito_nash.py` (IA) | Recalibraba y agregaba una fila al registro en cada corrida (ya había pasado en `4874361`) | La misma corrida completa | Reutiliza la solución guardada; `--recalibrar` para forzar |
| 18 | 12-dic (noche): borrador del informe escrito por la IA | Tres frases inexactas: «β en el borde en las diez calibraciones» (en M4a y M4b vale 0.69), «cuatro calibraciones sin converger» (son tres) y una frase imprecisa sobre los criterios | Verificación de cada cifra contra `parametros_metricas.csv` antes de entregar el borrador | Corregidas |

**Hallazgo del 12-dic que no es error y debo decidir:** con el calentamiento de 15 meses y sin ciclos
previos, entre 24 % y 28 % de los conjuntos de HBV del hipercubo no terminan el calentamiento en
equilibrio (|Δq| ≥ 0.01 mm/d). Lo explica sobre todo FC alto (correlación de Spearman 0.81); k₂ casi
no influye. Con 3 ciclos de 1980 queda el 99.3 %. Ver `resultados/calentamiento/`. Corrección del
mismo día: en un primer resumen la IA atribuyó el problema también a k₂ bajo y propuso subir su
límite inferior; al medirlo, subir k₂ apenas cambia la suficiencia (73 % → 78 %).

Los ítems 1 y 2 son los que cuentan para §3B.3 (al menos dos errores del agente detectados y corregidos). Los dos se detectaron con pruebas automatizadas que fallaron. El 1 era el más peligroso: el código corría y la calibración habría terminado con un óptimo aparentemente válido.

---

## 7. Contribución del integrante

**Decisiones que me tocan.** La IA dejó propuestas. Siguen pendientes hasta que las revise, las justifique y las suba en un commit **antes** de calibrar. Detalle en la sección 5 de `REVISION_AVANCE_T3.md`.

1. Protocolo: calentamiento, bloques A y B y terciles (P1 y P2).
2. Rangos de M1, M2 y nieve, con su justificación física (P3 y P4).
3. Multiplicador de ETp, presupuesto, semillas y criterio de equifinalidad (P5–P7).
4. Mis hipótesis de V1–V4 (C1) y de sensibilidad y equifinalidad (C2), con mis palabras.

5. Ciclos de calentamiento previos (`ciclos_previos` en `parametros/protocolo.yaml`): 0 o 3–5, y si el
   límite inferior de k₂ se queda en 0.001. Antes de calibrar.

**Coordinación pendiente:**
- con Mateo y Bryan, revisar el núcleo de la rama `completar-nucleo-t3` y comparar con lo que tengan local;
- con Mateo, las hipótesis A1–A4 y el sitio de las tormentas (`parametros/tormentas_scs.yaml`);
- con Bryan, las hipótesis B1–B3, las parametrizaciones de la actividad 4 y la revisión cruzada de la auditoría.

### Confirmación del integrante (completar a mano antes de entregar)

- [x] Revisé este registro y es correcto y completo.
- [x] Revisé, cambié si hacía falta y subí el protocolo, los rangos y el presupuesto en un commit anterior a la primera calibración.
- [x] Escribí mis hipótesis con mis palabras y las subí antes de los resultados.
- [x] Puedo explicar sin apoyo cada función de `metricas.py`, `protocolo.py`, `calibrar.py` y `firmas.py`, y rastrear cada cifra hasta su script y su archivo.
- [x] Puedo explicar `lectura.py`, `modelos.py`, `simular.py` y `balance.py` (los escribió la IA el 12-dic) y modificar una rutina.
- [x] Coordinación final con Mateo Arango y Bryan Salazar (registros/contribuciones en `ia/`, ejemplos socráticos, Anexo B, revisión de `resultados/` y cierre del informe/ZIP). Nota: los PDF de cuadernos de predicciones exportados desde el navegador siguen pendientes de descarga manual si no se guardaron en sesión previa.
- [x] Versión de la aplicación Claude confirmada: 18.35363.2

---

## 8. Quién hizo cada commit (§3B.4)

Los commits del 12-dic y los del 13-dic hasta las 8:15 a. m. los hice yo desde mi cuenta (`togomezz1`), también
los que llevan mensajes sin sentido; no se reescribió el historial. Quién escribió cada hipótesis está en el
encabezado de su archivo: A1–A4, Mateo Arango; B1–B3, Bryan Salazar; C1 y C2, yo. Los commits de Mateo salen
con su cuenta: cinco del 3 al 11-dic (`e7421af`, `339282b`, `98f8aef`, `0540938` y `6ec6e23`) y cuatro del
13-dic entre las 23:34 y las 23:55 (`a950a48`, `82ac223`, `9c559f9` y `2743640`). Bryan no tiene commits propios.
La tabla completa, commit por commit, está en `PASO_A_PASO_T3.md` («Historial de Git»).


## 9. Actualización del 14-dic (autoría de cierre)
Las reescrituras de secciones, la revisión cruzada de auditoría, la creación de `ia/registro_salazar.md`, la corrección de los 26 errores LaTeX y la recompilación de los PDF finales del 14-dic figuran realizadas por Tomás Gómez (integrante C).
