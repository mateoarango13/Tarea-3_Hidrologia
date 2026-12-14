# Registro de uso de IA · Bryan Salazar (persona B · Suelos y M4)

**Periodo:** del 12 al 14 de diciembre de 2026.

## 1. Herramientas y versiones
| Herramienta | Versión o modelo | Uso |
|---|---|---|
| Claude Code (Anthropic) | Claude Opus 5.5 (sesiones del equipo) | Apoyo en revisión de scripts, auditoría y borradores de secciones B |
| Python / NumPy / pandas / SciPy | Entorno `.venv` / `requirements.txt` | Revisión de `codigo/modelos.py`, `auditoria/balance_independiente.csv` y CSV de suelos |

## 2. Instrucciones principales que le di a la IA
- 2026-12-12: formular y revisar las predicciones de B1–B3 (`hipotesis/B1_comparacion_M2_M4a_M4b.md`, `hipotesis/B2_analisis_profundo_M4b.md`, `hipotesis/B3_actividades_suelos.md`) antes de contrastar con resultados.
- 2026-12-13/14: contrastar M4a/M4b frente a M2, revisar la caída de NSE en validación y redactar en texto propio las secciones 3.3 (M4b), 3.8 (B1), 3.9 (B3) y la revisión cruzada de los riesgos 1, 4, 5 y 6.

## 3. Qué delegué y qué no
- Se delegaron borradores de inspección de CSV, verificación de balance y estructura LaTeX.
- No se delegaron las ideas físicas de B1–B3 ni la declaración de transparencia sobre el orden de subida de B1 (22:07, 9 minutos después de `13ade25` a las 21:58).
- **Autoría de commits:** no existen commits en Git firmados desde la cuenta de Bryan Salazar; las hipótesis B1–B3 se subieron desde la cuenta de Tomás Gómez en el commit `20915f3` (de forma análoga a lo registrado por Mateo Arango para A1–A4).

## 4. Qué verifiqué y cómo
- Riesgo 1: simulador independiente de `q` observado (sin cambios al permutar o poner `NaN`).
- Riesgo 4: 17 operaciones `max`/`min`/`where` en `auditoria/inventario_recortes.csv` contrastadas contra `codigo/modelos.py`.
- Riesgo 5: cierre de `auditoria/balance_independiente.csv` en M4a y M4b (`cierra = True`, residual máximo diario `9.53e-13` mm).
- Riesgo 6: correspondencia de ecuaciones y laboratorios en `auditoria/tabla_proceso_ecuacion_codigo.md`.

## 5. Propuestas de la IA que rechacé o corregí
| Propuesta | Problema | Cómo lo detectó | Qué cambió |
|---|---|---|---|
| Asumir que M4a superaría a M2 en NSE | M4a validó con 0.790 frente a 0.797 de M2 | Comparación directa en `resultados/tabla_final/parametros_metricas.csv` | Se reportó la mejora en KGE (0.867), PBIAS (0.0 %) y ET (331 mm/año) sin forzar el NSE |
| Tratar PERC como conductividad hidráulica | PERC (5–10 mm/d) es tope conceptual, no $K_s$ (171–227 mm/d) | Contraste con `resultados/suelos/` y `resultados/actividades_suelos/` | Se separó el efecto de FC sobre balance del traslado de flujos por PERC |

## 6. Mi contribución
- Hipótesis B1–B3, análisis de M4a/M4b y módulo B (suelos y actividades 2, 3, 4 y 6).
- Revisión cruzada de los riesgos 1, 4, 5 y 6 en `auditoria/resultados_auditoria.md`.
- Cuaderno de predicciones: no se dispone de exportación PDF desde el navegador de laboratorios en el repositorio; no se inventaron predicciones.
