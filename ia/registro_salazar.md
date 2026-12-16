# Registro de uso de IA · Bryan Salazar (persona B · Suelos y M4)

**Periodo:** del 12 al 14 de diciembre de 2026.

## 1. Herramientas

| Herramienta | Modelo o versión | Uso |
|---|---|---|
| Copilot SDK en Visual Studio Code | No anoté el identificador del modelo | Explicaciones, revisión del avance, comprobaciones puntuales y guía para el cuaderno |
| Claude Code (Anthropic), en sesiones del equipo | Claude Opus 5.5 | Apoyo en revisión de scripts, auditoría y borradores de secciones B |
| Python / NumPy / pandas / SciPy | Entorno `.venv` / `requirements.txt` | Revisión de `codigo/modelos.py`, `auditoria/balance_independiente.csv` y CSV de suelos |

## 2. Instrucciones principales

- Pedí explicaciones de M4a, M4b, AWC y conceptos de suelos, revisión del avance, pruebas seleccionadas, comprobación de ecuaciones y tablas, y guía para guardar respuestas en el cuaderno.
- En el trabajo del equipo se formularon y revisaron las predicciones B1–B3 (`hipotesis/B1_comparacion_M2_M4a_M4b.md`, `hipotesis/B2_analisis_profundo_M4b.md`, `hipotesis/B3_actividades_suelos.md`) antes de contrastarlas con resultados.
- El 13 y 14 de diciembre se contrastó M4a/M4b frente a M2, se revisó la caída del NSE en validación y se prepararon borradores de las secciones 3.3 (M4b), 3.8 (B1), 3.9 (B3) y de la revisión cruzada de los riesgos 1, 4, 5 y 6.

## 3. Qué delegué y qué no

Se delegaron borradores para inspeccionar CSV, verificar el balance y estructurar contenido en LaTeX. En mis sesiones con Copilot, el asistente recalculó valores de AWC por unidad y ejecutó las pruebas seleccionadas que le pedí; yo contrasté los valores, revisé algunas ecuaciones y tablas, y elegí personalmente las respuestas del cuaderno. En esas sesiones no se modificaron archivos de código del proyecto.

Las ideas físicas de B1–B3 y la declaración de transparencia sobre el orden de subida de B1 no se delegaron. Las hipótesis B1–B3 se subieron desde la cuenta de Tomás Gómez en el commit `20915f3`; no existen commits en Git firmados desde mi cuenta. No atribuyo a mi autoría el código escrito por otros integrantes o agentes.

## 4. Qué verifiqué

- Revisé los valores de AWC por unidad que el asistente calculó de forma independiente y los contrasté con la tabla existente. Para 0–1 m: U1: 266.34, U2: 270.40, U3: 274.41, U4: 278.12 y U5: 288.09 mm.
- Riesgo 1: simulador independiente de `q` observado, sin cambios al permutarlo o ponerlo en `NaN`.
- Riesgo 4: 17 operaciones `max`/`min`/`where` de `auditoria/inventario_recortes.csv` contrastadas con `codigo/modelos.py`.
- Riesgo 5: cierre del balance en M4a y M4b (`cierra = True`, residual diario máximo de `9.53e-13` mm) en `auditoria/balance_independiente.csv`.
- Riesgo 6: correspondencia de ecuaciones y laboratorios en `auditoria/tabla_proceso_ecuacion_codigo.md`.
- A petición mía, el asistente ejecutó pruebas seleccionadas: una ejecución reportó 12 aprobadas y otra 6 aprobadas. Esto no equivale a una ejecución mía de la suite completa.
- Respondí personalmente las autoverificaciones de las secciones 1, 2, 3, 3A y 3B. El cuaderno de la página todavía no está completo ni exportado; actualizaré este registro cuando lo termine.

## 5. Propuestas de la IA que rechacé o corregí

| Propuesta | Problema | Cómo lo detecté | Qué cambió |
|---|---|---|---|
| Asumir que M4a superaría a M2 en NSE | M4a validó con 0.790 frente a 0.797 de M2 | Comparación con `resultados/tabla_final/parametros_metricas.csv` | Se reportó la mejora en KGE (0.867), PBIAS (0.0 %) y ET (331 mm/año) sin forzar el NSE |
| Tratar PERC como conductividad hidráulica | PERC (5–10 mm/d) es un tope conceptual, no $K_s$ (171–227 mm/d) | Contraste con `resultados/suelos/` y `resultados/actividades_suelos/` | Se separó el efecto de FC sobre el balance del traslado de flujos por PERC |

Durante las autoverificaciones también corregí dos ideas iniciales: el caudal es una salida del modelo, no un forzamiento; y $P-q$ no es necesariamente igual a la evapotranspiración si cambia el almacenamiento o existen otros intercambios. No recuerdo haber rechazado una propuesta concreta de código en mis sesiones; tampoco se cambió código del proyecto en ellas.

## 6. Mi contribución y transparencia sobre B1

Mi aporte fue principalmente el trabajo del módulo B (M4a, M4b, suelos y actividades 2, 3, 4 y 6), la revisión de los riesgos 1, 4, 5 y 6, y pedir explicaciones y verificar e interpretar tareas asignadas al asistente. Las decisiones y conclusiones finales deben revisarse y expresarse con mis propias palabras.

B1 aparece en el historial a las 22:07, nueve minutos después de las calibraciones V1 de M4a y M4b a las 21:58 (`13ade25`). **No recuerdo si ya había visto esas métricas al escribir B1 y no puedo confirmar que fuera una predicción ciega.** No presento esa incertidumbre como evidencia de que las hubiera visto o no; la dejo declarada para que el equipo la refleje con transparencia.
