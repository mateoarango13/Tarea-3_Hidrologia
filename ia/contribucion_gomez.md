# Contribución de Tomás Gómez Zuleta · Tarea 3 (G02)

**Rol:** persona C, "Experimentos": calibración, firmas, sensibilidad y equifinalidad (`GUIA_TAREA3.md`, sección 4).
**Periodo:** desde el 9 de diciembre de 2026.
**Estado al 12-dic:** lo del 9-dic está en `main` (PR #1, commit `ae8f62c`). Lo del 12-dic está en la rama
`completar-nucleo-t3`, todavía sin commit.

Este documento resume lo que hice en la Tarea 3, en orden y con los archivos que lo respaldan. Cómo usé la IA (Claude Code con Claude Opus 5.5), qué verifiqué y qué corregí está en `ia/registro_gomez.md`. El estado del grupo y las decisiones pendientes están en `REVISION_AVANCE_T3.md`.

---

## 1. Resumen

| Área | Qué hice | Dónde quedó | Estado |
|---|---|---|---|
| Revisión del avance | Estado de cada sección del enunciado, revisión de la base de datos y plan al 13-dic | `REVISION_AVANCE_T3.md` | Listo |
| Métricas | NSE, KGE (r, α, β), PBIAS, MAE, RMSE y logNSE con ε común | `codigo/metricas.py` | Listo y probado |
| Protocolo | Año hidrológico, bloques A y B, terciles y máscaras de V1–V4 | `codigo/protocolo.py`, `parametros/protocolo.yaml`, `resultados/protocolo/` | **Propuesta por aprobar** |
| Calibrador | Evolución diferencial con semilla, restricción k2 < k1 y verificación con el mismo simulador | `codigo/calibrar.py`, `parametros/calibracion.yaml` | Listo; presupuesto por aprobar |
| Corredor | Las 8 calibraciones con control del orden en Git | `codigo/correr_calibraciones.py` | Espera `simular.py` (persona A) |
| Rangos | Propuesta para M1, M2, nieve, ETp, Nash y M4b | `parametros/rangos.yaml` | **Por justificar** |
| Firmas observadas | Las firmas de §6.1 del caudal observado, contrastadas con CAMELS-CL | `codigo/firmas.py`, `resultados/firmas/`, `figuras/firmas/` | Listo |
| Hipótesis | Plantillas de V1–V4 (C1) y de sensibilidad y equifinalidad (C2) | `hipotesis/` | **Por llenar** |
| Pruebas | 38 pruebas automatizadas | `codigo/pruebas/` | Pasan |
| Uso de IA | Registro de IA | `ia/registro_gomez.md` | Por confirmar |
| 12-dic · Núcleo de modelos | M1, M2, M2N, M4a y M4b con un solo simulador; balance independiente | `codigo/lectura.py`, `modelos.py`, `simular.py`, `balance.py`, `nash.py` | Listo y probado; lo revisan Mateo y Bryan |
| 12-dic · Calentamiento | Suficiencia con estados seco y húmedo y con ciclos previos | `codigo/calentamiento.py`, `resultados/calentamiento/` | **Decisión mía antes de calibrar** |
| 12-dic · Experimentos | Un script por experimento, con puerta de hipótesis; probados solo con caudal sintético | `codigo/experimentos/` | Esperan hipótesis y calibraciones |
| 12-dic · Auditoría | Nueve riesgos de §3B.3 | `auditoria/` | 7 PASA, 2 PENDIENTE |
| 12-dic · Entrega | `correr_todo.py`, `armar_zip.py`, README y esqueletos del informe y la presentación | `codigo/`, `README.md`, `informe/` | Listos para usar |
| Pruebas (total al 12-dic) | 99 pruebas automatizadas | `codigo/pruebas/` | Pasan |

---

## 2. Revisión del avance del grupo (9-dic)

- **Lectura.** Leí el enunciado completo y la guía del grupo, y crucé lo que pide cada sección con lo que hay en el repositorio.
- **Datos.** No hay que bajar nada: la base de Mateo cubre el núcleo y los módulos B y C.
- **Hallazgos sobre la base de datos:**
  - el manifiesto md5 parece fallar en 48 archivos, pero solo por el fin de línea (CRLF en Windows y LF en Git);
  - con CR2MET v2.5, el coeficiente de escorrentía es 0.70 y no 0.90: el balance de largo plazo cierra con la ET de los productos de la T2.
- **Ruta crítica:** `codigo/simular.py` de la persona A. Propuse el contrato `simulador_para(modelo)` y estimé el costo de las calibraciones.

## 3. Protocolo de calibración y validación (§5)

| Elemento | Propuesta |
|---|---|
| Año hidrológico | De abril a marzo, como en la T1 y la T2 |
| Calentamiento | 1980-01-01 a 1981-03-31 (456 días) |
| Bloque A | 1981/82–1999/00: 19 años, 6595 días con caudal |
| Bloque B | 2000/01–2019/20: 20 años, 7012 días con caudal |
| Terciles | Por orden de la P anual CR2MET v2.5 en los 39 años (P33 = 813 y P67 = 1173 mm): 13 secos (P ≤ 811 mm), 13 medios (814–1151 mm) y 13 húmedos (P ≥ 1217 mm). B tiene 9 de los 13 años secos (megasequía). |
| V3 y V4 | 4490 días húmedos y 4633 secos. El tercil medio se simula, pero no entra en las métricas. |
| ε del logNSE | q̄/100 = 0.0197 mm/d, común a todos los modelos y periodos |

**Verificaciones.** Los 26 chequeos dan OK:
- las máscaras no se superponen;
- ningún día evaluado cae en el calentamiento;
- no hay relleno de caudal.

Están en `resultados/protocolo/verificaciones_protocolo.txt`.

## 4. Métricas y calibrador

**Métricas:**
- Una métrica que no está definida (serie constante, sin días válidos) devuelve NaN con su motivo; nunca un número inventado.
- PBIAS es positivo cuando el modelo sobreestima, como pide el enunciado.

**Calibrador:**
- Evolución diferencial de SciPy con semilla, presupuesto y criterio de convergencia declarados.
- k2 < k1 se impone con una restricción lineal, no con recortes.
- Cada solución guarda parámetros, semilla, presupuesto, evaluaciones, evaluaciones penalizadas, tiempo y métricas de calibración y validación.
- Al validar se recalcula el objetivo con el mismo simulador para comprobar que coincide.

**Corredor.** Antes de calibrar revisa dos cosas, y si alguna falla no corre:
- que la hipótesis C1 esté escrita, es decir, que ya no sea la plantilla;
- que `parametros/` e `hipotesis/` estén en un commit.

## 5. Firmas del caudal observado (§6.1)

| Firma (A ∪ B) | Valor | Contraste con CAMELS-CL (1980–2010) |
|---|---|---|
| q medio | 1.97 mm/d | −0.3 % |
| Q5 · Q50 · Q95 (excedencia) | 5.02 · 1.47 · 0.72 mm/d | ≤ 1.1 % (CAMELS-CL invierte los nombres Q5 y Q95) |
| Pendiente de la curva de duración (33–66 %) | 1.55 | +0.7 % |
| Coeficiente de escorrentía | 0.70 | — |
| Índice de flujo base (Ladson, α = 0.925, 3 pasadas) | 0.78 | −4.1 % |
| Día de la mitad del caudal | 236 días desde el 1 de abril | +0.9 % |
| Recesión de invierno (abril–septiembre) | k_r = 0.982/d, τ ≈ 56 d | — |
| Recesión de deshielo (octubre–marzo) | τ ≈ 28 d. **No se interpreta como almacenamiento**: mezcla deshielo y vaciado, y en B el exponente b sale negativo. | — |

## 6. Lo que falta de mi parte (actualizado el 12-dic)

El paso a paso completo, con comandos, está en `PASO_A_PASO_T3.md`. Lo mío, en orden:

| Pieza (§) | Depende de | Cuándo |
|---|---|---|
| Decidir los ciclos de calentamiento previos y el límite inferior de k₂ (§5.1) | `resultados/calentamiento/` | Sáb 12 |
| Revisar y justificar protocolo, rangos y presupuesto; subirlos en un commit | Yo | Sáb 12 |
| Escribir la hipótesis C1, quitar «_PLANTILLA» y subirla | Yo | Sáb 12, antes de calibrar |
| Correr las 8 calibraciones + 2 semillas (≈ 10 min) y luego la auditoría | Lo anterior | Sáb 12 |
| Tabla de calibraciones, firmas simuladas y calentamiento con las soluciones | Las calibraciones | Sáb 12 |
| Escribir la hipótesis C2, subirla y correr sensibilidad y equifinalidad | V1_M2 | Sáb 12 o dom 13 temprano |
| Redactar protocolo, calibración y validación, firmas, sensibilidad y equifinalidad; integrar el informe | Todo lo anterior | Dom 13, antes de las 4 p. m. |

## 7. Lo que debo poder explicar en el oral (sin IA)

- **Protocolo:**
  - por qué el calentamiento no entra en las métricas y cómo se prueba que alcanza;
  - por qué A y B no se superponen;
  - por qué el tercil medio queda fuera de V3 y V4;
  - qué significa que B tenga la megasequía.
- **Métricas:**
  - qué mide cada una: NSE, KGE con r, α y β, PBIAS y su signo, MAE y logNSE;
  - qué parte del hidrograma pesa cada una;
  - por qué el ε del logNSE es común.
- **Calibración:**
  - cómo funciona la evolución diferencial: población, mutación, recombinación y semilla;
  - qué es el presupuesto;
  - por qué se reportan todas las semillas;
  - cómo se impone k2 < k1 sin recortar;
  - por qué el simulador no recibe el caudal observado y cómo se prueba.
- **Firmas:**
  - la convención de excedencia frente a la de CAMELS-CL;
  - cómo funciona el filtro de Ladson;
  - qué dice un BFI de 0.78 en una cuenca nival y regulada;
  - qué significa τ ≈ 56 días en invierno;
  - por qué la recesión de deshielo no es un almacenamiento.
- **Balance:** por qué el coeficiente de escorrentía pasa de 0.90 a 0.70 entre CR2MET v2.0 y v2.5, y qué implica para la ET y para los parámetros.
- **Modelos (escritos por la IA el 12-dic):** el orden de cálculo de `paso_hbv`, por qué el balance de
  `balance.py` es independiente del código que actualiza los estados, y cómo M4 reutiliza el mismo paso diario.
- **Equifinalidad:** qué es un conjunto aceptable y qué dice una envolvente ancha de SM con una envolvente angosta de q.
