# Auditoría del agente (§3B.3) · Tarea 3 · G02

Generado por `python auditoria/correr_auditoria.py` el 2026-12-12 22:16, commit `5153fa4`.

PENDIENTE = depende de las calibraciones; vuelva a correr el script después de calibrar.

| # | Riesgo | Prueba | Resultado |
|---|---|---|---|
| 1 | El simulador usa caudales observados | Simular con q reemplazado por NaN o permutado | **PASA** |
| 2 | Calibración y validación usan simuladores distintos | Recalcular la métrica de calibración desde la validación | **PASA** |
| 3 | Datos de validación al calibrar | Máscaras de calibración, validación y calentamiento sin superposición | **PASA** |
| 4 | Recortes silenciosos de estados | Inventario de max/min/clip con justificación + balance | **PASA** |
| 5 | Balance de masa tautológico | Balance independiente con las series guardadas | **PASA** |
| 6 | Ecuaciones modificadas | Laboratorio 4 y transcripción literal del enunciado | **PASA** |
| 7 | Datos sintéticos o rellenados | Hashes, fuentes y faltantes contra la Tarea 1 | **PASA** |
| 8 | Rangos o semillas a conveniencia | Commit de rangos anterior a la calibración y todas las semillas | **PASA** |
| 9 | Errores de unidades | q = 86.4·Q/A a mano y ETp frente a la Tarea 2 | **PASA** |

## Detalle

### 1. El simulador usa caudales observados — PASA

Simulación con q original, con q = NaN y con q permutado (semilla 2026): M1: idéntica; M2: idéntica; M2N: idéntica; M4a: idéntica; M4b: idéntica. Menciones a columnas de caudal en los archivos del modelo: ['codigo/lectura.py:7', 'codigo/lectura.py:110', 'codigo/lectura.py:114', 'codigo/lectura.py:115'] (solo se permiten en lectura.leer_caudal, que no usa el simulador).

### 2. Calibración y validación usan simuladores distintos — PASA

V1_M1_s2026.json: NSE DE = -0.060876436150, recalculado = -0.060876436150 (igual); V1_M2N_s2026.json: NSE DE = 0.819182296455, recalculado = 0.819182296455 (igual); V1_M2_KGE_s2026.json: KGE DE = 0.904199665441, recalculado = 0.904199665441 (igual); V1_M2_s2026.json: NSE DE = 0.819182383648, recalculado = 0.819182383648 (igual); V1_M2_s2027.json: NSE DE = 0.820825492264, recalculado = 0.820825492264 (igual); V1_M2_s2028.json: NSE DE = 0.820837393309, recalculado = 0.820837393309 (igual); V1_M4a_s2026.json: NSE DE = 0.828108708496, recalculado = 0.828108708496 (igual); V1_M4b_s2026.json: NSE DE = 0.827962801709, recalculado = 0.827962801709 (igual); V2_M2_s2026.json: NSE DE = 0.822810954106, recalculado = 0.822810954106 (igual); V3_M2_s2026.json: NSE DE = 0.822127755006, recalculado = 0.822127755006 (igual); V4_M2_s2026.json: NSE DE = 0.596505222268, recalculado = 0.596505222268 (igual)

### 3. Datos de validación al calibrar — PASA

V1: cal∩val = 0 d, cal∩calentamiento = 0 d, val∩calentamiento = 0 d (cal 6595 d, val 7012 d); V2: cal∩val = 0 d, cal∩calentamiento = 0 d, val∩calentamiento = 0 d (cal 7012 d, val 6595 d); V3: cal∩val = 0 d, cal∩calentamiento = 0 d, val∩calentamiento = 0 d (cal 4490 d, val 4633 d); V4: cal∩val = 0 d, cal∩calentamiento = 0 d, val∩calentamiento = 0 d (cal 4633 d, val 4490 d). Verificaciones del protocolo: 25/25 pasan. calibrar.py evalúa el objetivo solo con la máscara de calibración: True.

### 4. Recortes silenciosos de estados — PASA

17 operaciones max/min/where/clip en codigo/modelos.py, codigo/simular.py, codigo/nash.py, codigo/scs_cn.py; sin justificar: 0. No hay np.clip ni recortes de estados: todas son parte de las ecuaciones. El balance independiente cierra (riesgo 5): True. Inventario: auditoria/inventario_recortes.csv

### 5. Balance de masa tautológico — PASA

ΔS = Σentradas − Σsalidas por compartimento y total, con las series guardadas (codigo/balance.py, sin usar W, U*, L* del paso). Tolerancia: 1e-09 mm/día y 1e-06 mm acumulado. Peor residual diario: 1.43e-12 mm en 74 filas (16 corridas). Tabla: auditoria/balance_independiente.csv

### 6. Ecuaciones modificadas — PASA

Laboratorio 4 con paso_m1: E = 2.8, q = 13.44, S = 53.76 (esperado 2.8, 13.44, 53.76). Laboratorio 2: R = 20.00 (esperado 20.00). Nash n = 3, k = 1: t_p = 2.00 d, media = 3.00 d. Paso de M1 y de HBV frente a una transcripción literal del enunciado en 2000 casos aleatorios: máxima diferencia 0.0e+00 (M1) y 0.0e+00 mm (HBV). Tabla proceso–ecuación–código: auditoria/tabla_proceso_ecuacion_codigo.md (la revisa el equipo contra el enunciado).

### 7. Datos sintéticos o rellenados — PASA

SHA-256 de 123 archivos en auditoria/hashes_datos.csv. Insumos copiados de T1/T2 contra el md5 del manifiesto: 11 idénticos, 48 idénticos tras normalizar el fin de línea (CRLF/LF de Git), 0 distintos. Días sin caudal: T3 = 644, Tarea 1 = 644; días con q_valido = 0 y caudal relleno: 0. Faltantes en P, T y ETp de la cuenca: 0.

### 8. Rangos o semillas a conveniencia — PASA

Último commit de rangos/protocolo/calibración: ae3e30c 2026-12-12T21:00:29-05:00; primer commit con soluciones: 13ade25 2026-12-12T21:58:05-05:00. Rangos en un ancestro del commit de cada calibración: True. Calibraciones sin cambios pendientes en código/parámetros/datos: True. Semillas registradas por calibración: {'V1_M1': [2026], 'V1_M2': [2026, 2027, 2028], 'V1_M2N': [2026], 'V1_M2_KGE': [2026], 'V1_M4a': [2026], 'V1_M4b': [2026], 'V2_M2': [2026], 'V3_M2': [2026], 'V4_M2': [2026]}. Registro completo: parametros/soluciones/registro_corridas.csv

### 9. Errores de unidades — PASA

q = 86.4·Q/A (A = 4839.047 km², CAMELS-CL): 1985-07-15: Q = 57.300 m³/s → 86.4 × 57.300 / 4839.047 = 1.0231 mm/d (archivo: 1.0231); 1999-12-01: Q = 154.000 m³/s → 86.4 × 154.000 / 4839.047 = 2.7496 mm/d (archivo: 2.7496); 2010-10-20: Q = 92.200 m³/s → 86.4 × 92.200 / 4839.047 = 1.6462 mm/d (archivo: 1.6462); serie completa: máxima |86.4·Q/A − q_mm| = 5.0e-06 mm/d en 14087 días (redondeo a 5 decimales del archivo). ETp del modelo = ETo FAO-56 de la Tarea 2: máxima diferencia diaria 0.0e+00 mm/d en 14731 días; media 896 mm/año (Tarea 2: 894 mm/año en 1980–2020, años hidrológicos).

## Revisión del equipo (la escriben las personas, §3B.1)

Cruce acordado: B revisa el motor de A (riesgos 1, 4, 5, 6); A revisa a C (riesgos 2, 3, 8); C revisa a B y los datos (riesgos 5 en M4, 7, 9).

- Riesgos 1, 4, 5, 6 · revisó: Bryan Salazar, integrante B (revisión cruzada del motor) · ¿qué miró y qué encontró?: Revisó que el simulador no dependiera de caudales observados (riesgo 1: simulaciones idénticas con `q` original, `NaN` o permutado), que las 17 operaciones `max`/`min`/`where` en `codigo/modelos.py`, `codigo/simular.py`, `codigo/nash.py` y `codigo/scs_cn.py` correspondieran a ecuaciones o protecciones válidas sin recortes ocultos (riesgo 4), el cierre de balance independiente en `auditoria/balance_independiente.csv` con tolerancias cumplidas y peor residual diario de `1.43e-12 mm` (riesgo 5) y la concordancia de ecuaciones y laboratorios en `codigo/modelos.py` y `auditoria/tabla_proceso_ecuacion_codigo.md` (riesgo 6); todo en **PASA**.
- Riesgos 2, 3, 8 · revisó: Mateo Arango, integrante A (revisión cruzada de calibración y protocolo) · ¿qué miró y qué encontró?: Verificó que las métricas de calibración recalculadas coincidieran exactamente con las reportadas por DE en las 11 soluciones calibradas (riesgo 2), que las máscaras de calibración, validación y calentamiento no tuvieran superposición en `V1`–`V4` con 25/25 verificaciones del protocolo aprobadas (riesgo 3) y que los rangos/protocolo quedaran fijados antes de la calibración con trazabilidad completa en `parametros/soluciones/registro_corridas.csv` (riesgo 8); todo en **PASA**.
- Riesgos 7, 9 y M4 · revisó: Tomás Gómez, integrante C (revisión cruzada de datos, unidades y M4) · ¿qué miró y qué encontró?: Contrastó los hashes SHA-256 de 123 archivos y los insumos de Tareas 1 y 2 (`0` distintos, `644` días sin caudal sin relleno artificial y `0` faltantes en `P`, `T` y `ETp` de cuenca en riesgo 7), comprobó la conversión `q = 86.4·Q/A` con `A = 4839.047 km²` y `ETp` frente a ETo FAO-56 (`14731` días con diferencia `0.0e+00 mm/d` en riesgo 9) y revisó el comportamiento y cierre de balance de `M4` (`M4a` y `M4b`) junto con el seguimiento manual HBV (`90 de 90` valores dentro de `0.01 mm`); todo en **PASA**.
