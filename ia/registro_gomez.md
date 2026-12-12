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

**Periodo:** desde el 9 de diciembre de 2026. **Última actualización:** 2026-12-09.

> **Borrador escrito con la IA.** Tomás lo revisa y lo confirma al final (sección 7) antes de entregarlo.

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

---

## 3. Qué delegué y qué no (§3B.1)

| Delegado a la IA, con verificación posterior | No delegado: lo hago yo (la IA solo dejó propuestas o plantillas) |
|---|---|
| Estructura del código de C, funciones y pruebas automatizadas | Justificación física de los rangos. `parametros/rangos.yaml` es una propuesta. |
| Máscaras, terciles y verificaciones del protocolo | Calentamiento, bloques A y B y clasificación de años. `parametros/protocolo.yaml` es una propuesta. |
| Calibrador y corredor de las 8 calibraciones | Hipótesis de V1–V4, sensibilidad y equifinalidad. Las plantillas están en blanco. |
| Firmas del caudal observado, con sus figuras y tablas | Interpretación física y conclusiones |
| Revisión del repositorio y de la base de datos de los compañeros | Revisión de la auditoría. La auditoría del código de C la hace Santiago (es cruzada). |

**Lo que la IA no hizo, a propósito:**
- No escribió ninguna predicción en `hipotesis/`.
- No corrió calibraciones con el caudal observado, porque rangos e hipótesis todavía no están en un commit.
- No modificó código de los compañeros. Solo tocó un archivo compartido: agregó `pyyaml` a `requirements.txt`.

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

Los ítems 1 y 2 son los que cuentan para §3B.3 (al menos dos errores del agente detectados y corregidos). Los dos se detectaron con pruebas automatizadas que fallaron. El 1 era el más peligroso: el código corría y la calibración habría terminado con un óptimo aparentemente válido.

---

## 7. Contribución del integrante

**Decisiones que me tocan.** La IA dejó propuestas. Siguen pendientes hasta que las revise, las justifique y las suba en un commit **antes** de calibrar. Detalle en la sección 5 de `REVISION_AVANCE_T3.md`.

1. Protocolo: calentamiento, bloques A y B y terciles (P1 y P2).
2. Rangos de M1, M2 y nieve, con su justificación física (P3 y P4).
3. Multiplicador de ETp, presupuesto, semillas y criterio de equifinalidad (P5–P7).
4. Mis hipótesis de V1–V4 (C1) y de sensibilidad y equifinalidad (C2), con mis palabras.

**Coordinación pendiente:**
- con Mateo, el contrato `simulador_para(modelo)` y el tiempo por simulación;
- con Bryan, las calibraciones de M4a y M4b;
- con Santiago, la auditoría cruzada del código de C.

### Confirmación del integrante (completar a mano antes de entregar)

- [ ] Revisé este registro y es correcto y completo.
- [ ] Revisé, cambié si hacía falta y subí el protocolo, los rangos y el presupuesto en un commit anterior a la primera calibración.
- [ ] Escribí mis hipótesis con mis palabras y las subí antes de los resultados.
- [ ] Puedo explicar sin apoyo cada función de `metricas.py`, `protocolo.py`, `calibrar.py` y `firmas.py`, y rastrear cada cifra hasta su script y su archivo.
- [ ] Versión de la aplicación Claude confirmada: 18.35363.2
