# Guía de trabajo · Tarea 3 (Modelación hidrológica) · Hidrología 202602

> **Documento interno.** Sirve para planear y repartir el trabajo. **No va en el ZIP.**
> Escrito el 2026-12-03 y **replanteado el 2026-12-11 para 3 integrantes**. **Entrega: domingo 13-dic-2026, 11:59 p. m.** (Classroom). Los días que aparecen en los títulos de las fases son los del plan original: **el calendario vigente es el de la sección 5**.
> Los números entre paréntesis (§3.2, §6.0A…) remiten a secciones del enunciado (`Tarea 3 _ Hidrología 202602.pdf`).

---

## 0. Decisiones

| # | Decisión | Propuesta | Por qué |
|---|---|---|---|
| D0 | **Integrantes** | **3: Arango, Gómez y Salazar** (Santiago Ortega se retiró). El ZIP se llama `T3_202602_G02_Arango_Gomez_Salazar`. | Es el máximo del enunciado: el permiso para 4 ya no hace falta. Conviene avisarle al profesor del cambio. |
| D1 | **Módulos** | **B (suelos y flujo subsuperficial) + C (SCS-CN y tormentas de diseño)**. **Sin bono M5.** | El enunciado pide **dos módulos** a los equipos de 3, así que el alcance no baja. B comparte datos con M4b; C reutiliza la IDF y el CN de la T2. A (Sacramento) exige código externo y una calibración más. |
| D2 | **Rutina de nieve** | **Sí: grado-día por banda de elevación** en M2, M4a y M4b | En el Maipo, el **71 % de la precipitación cae como nieve** (`frac_snow` de CAMELS-CL) y el 7 % del área es glaciar. Sin nieve, el modelo pone el agua del invierno en el río en el momento equivocado y los parámetros compensan sin sentido físico (§3.2 lo advierte). |
| D3 | **Regulación** | Declararla y discutirla, sin "corregirla" | `dam_index = 1` (embalse El Yeso) y derechos consuntivos ≈ 24 m³/s (IAI ≈ 20 % del caudal medio). Hay que explicar qué efecto se espera en la recesión y en el estiaje. |
| D4 | **Período común** | Calentamiento 1980; bloques A y B de ≈ 18 años cada uno (por ejemplo A = 1981–1998 y B = 1999–2016) | La ETp Hargreaves de CAMELS termina en 2016. La ETo FAO-56 de la T2 llega hasta 2020-04. Si se usa la ETo, se puede extender B hasta 2019 e incluir la megasequía (2010–), muy útil para discutir V3 y V4. |
| D5 | **ETp** | ETo FAO-56 diaria, ya en `datos/base/` (cuenca y por unidad) + multiplicador calibrable opcional | Lo pide el enunciado (§2). Hay que distinguir ETo, ETp del modelo y ET real. |
| D6 | **Unidades de M4** | **Resuelta:** 5 bandas de elevación (<2000, 2000–3000, 3000–3500, 3500–4000 y >4000 m), en `datos/unidades/` | Tiene sentido físico para la nieve. |
| D7 | **Lluvia por unidad** | **Resuelta:** CR2MET v2.5 por unidad, en `datos/base/unidades_diario.csv` | P y T propias de cada unidad; ver `datos/METADATOS.md`. |

**Pista física para el informe:** el coeficiente de escorrentía es **≈ 0.90 con CR2MET v2.0** y **≈ 0.70 con v2.5** (la oficial de la base). P − q pasa de ≈ 80 a ≈ 310 mm/año, frente a una ET de ≈ 310 mm/año según GLEAM (T2): v2.5 cierra mucho mejor el balance. Aun así, el aporte glaciar, el embalse y los derechos de agua deben discutirse (§2).

---

## 1. Preparación (día 1, todos)

1. **Entorno (cada uno en su computador).** Python 3.13, igual que en la T2: no mezclar versiones, porque los resultados de la calibración deben reproducirse. Git en la terminal: GitHub Desktop sirve para hacer commits, pero el informe pide el historial y las pruebas desde la línea de comandos. Crear un entorno virtual y un `requirements.txt` con versiones fijas: numpy, pandas, scipy, matplotlib, pytest y, si se recortan rásteres, geopandas y rasterio.
2. **Repo:** `https://github.com/mateoarango13/Tarea-3_Hidrologia` (rama `main`). Mateo debe dar acceso de colaborador a Bryan y a Tomás. Cada uno lo clona y se crea la estructura obligatoria (§7.1):
   ```
   codigo/  datos/  parametros/  hipotesis/  auditoria/  ia/  resultados/  figuras/  informe/
   README.md  requirements.txt
   ```
3. **Primer commit de `parametros/rangos.yaml`** con los rangos de §3.1 y §3.2 (más los de nieve y Nash) **antes de calibrar nada**. La auditoría §3B.3 lo exige: el historial de Git debe mostrar el orden.
4. **Regla de oro de Git (§3B.2 y §3B.4):** cada hipótesis va en `hipotesis/` en un commit **anterior** al de sus resultados. Nunca se compacta el historial (no se hace squash).
5. **Laboratorios y cuaderno de predicciones:** página interactiva en https://carlosdhoyos.github.io/cursos/hidrologia/tarea-3-202602.html
   - El botón **"Cuaderno"** (abajo a la derecha) guarda cada predicción y cada autoverificación **solo en ese navegador**. Si se borran los datos del navegador o se cambia de computador, se pierde.
   - Cada uno hace los 12 laboratorios y las autoverificaciones **en su propio navegador, antes de ver los resultados** de la tarea. Debe escribir "G02 · Arango, Gómez, Salazar" en el campo del grupo y su nombre al principio. Luego descarga el cuaderno en **.md y .json** y lo sube a `anexos/cuadernos/cuaderno_<apellido>.md` y `.json`.
   - En la sustentación el profesor puede abrir cualquier laboratorio y pedirle a cualquiera que prediga.

---

## 2. Arquitectura del código (contrato entre integrantes)

Siguiendo §3A.1: el paso diario va separado de la simulación, la simulación de la calibración y la calibración de las gráficas.

| Archivo | Contenido | Responsable |
|---|---|---|
| `codigo/lectura.py` | Lee `datos/base/` y aplica la máscara `q_valido`; **no rellena caudales**. (No se llama `datos.py` porque chocaría con la carpeta `codigo/datos/`.) | A |
| `codigo/modelos.py` | `paso_m1(S, P, ETp, par)`, `paso_nieve(...)` y `paso_hbv(estados, P, ETp, par)`. Cada uno devuelve **estados nuevos + diccionario con todos los flujos internos**. **No reciben Q observado.** | A |
| `codigo/simular.py` | `simular(modelo, forzamientos, par, estados0)` → DataFrame con todos los estados y flujos diarios. M4a y M4b reutilizan `paso_hbv` por unidad y ponderan por Aᵢ/A. | A (M1, M2) y B (M4) |
| `codigo/balance.py` | Residual **independiente** P − E − q − ΔS por compartimento y total, a partir de las series guardadas, con tolerancia explícita (§3.6) | B |
| `codigo/metricas.py` | NSE, KGE, PBIAS, MAE y logNSE con un ε común | C |
| `codigo/calibrar.py` | Evolución diferencial (SciPy) con semilla, presupuesto y criterio de convergencia; **llama al mismo `simular`** que la validación | C |
| `codigo/nash.py` | Pesos integrados wⱼ, truncamiento y normalización; convolución solo de q_r | A |
| `codigo/pruebas/` | Las 6 pruebas de §3A.4 automatizadas (pytest) | A escribe, B revisa |
| `codigo/scs_cn.py` | Módulo C | A |
| `auditoria/` | Una prueba por cada riesgo de §3B.3 | Cruzada: ver sección 4 |

---

## 3. Paso a paso (lo que exige el enunciado, en orden)

### Fase 1 · Datos y balance de largo plazo (§2), días 1 y 2
- **Datos listos:** usar `datos/base/` (ver `datos/METADATOS.md`). Falta el balance de largo plazo y su discusión.
- Verificar la conversión q = 86.4·Q/A **a mano con un día** (auditoría).
- Calcular P y q medias anuales, coeficiente de escorrentía y P − q, y comparar con la ETp, la ET real y Budyko–Fu de la T2. Discutir el ΔS (glaciar y embalse) y los intercambios externos (derechos de agua).
- Registrar la fuente, la fecha y el **hash** de cada archivo copiado (auditoría §3B.3).

### Fase 2 · M1 y M2 con nieve (§3.1, §3.2, §3A), días 2 y 3
- M1: las ecuaciones **en el orden exacto** del enunciado. Debe reproducir el **laboratorio 4** (S = 40, P = 30, ETp = 4, k = 0.2, Sc = 100 → E = 2.8, q = 13.44, S = 53.76).
- M2: las ecuaciones de §3.2 **sin cambiar su orden**, con k₂ < k₁ impuesto.
- Nieve grado-día (umbral TT, factor CFMAX y, si hace falta, retención y recongelamiento) aplicada **antes** del suelo. Hay que justificarla e incluirla en el conteo de parámetros.
- **Pruebas §3A.4:** sin lluvia, ET ni almacenamiento no aparece agua; el vaciado sin ET sale del almacenamiento; una ETp muy alta no deja estados negativos; un pulso sobre suelo seco frente a húmedo; PERC = 0; unidades idénticas = M2.
- **Prohibido** usar `max(0, …)` o `clip` para tapar errores de masa: cada recorte se justifica o se elimina.

### Fase 3 · Unidades, suelos y M4a/M4b (§3.4, §6.0A act. 1), días 2 a 5
- Mapa y áreas de las unidades, con forzamientos por unidad (D7) y T por unidad con un gradiente justificado.
- AWCᵢ = Σ(θ_FC − θ_WP)·Δz con HiHydroSoil (`suelo_hihydrosoil.csv`, valores × 10 000). Justificar la profundidad radicular. FCᵢ = λ·AWCᵢ.
- M4a: 6 parámetros comunes. M4b: FCᵢ físicos + factores globales (6–8 parámetros). **No calibrar por unidad.**
- Comparación previa (§6.4): M4b físico frente a una versión homogénea con FC = promedio ponderado de los FCᵢ.

### Fase 4 · Protocolo de calibración y validación (§5), días 3 a 7
- Máscaras de calentamiento, A, B, años húmedos y secos (terciles de la P anual; el tercil medio se excluye de las métricas, no de la simulación). Probar que no se superponen.
- Verificar con dos estados iniciales contrastantes que 365 días de calentamiento bastan. En los Andes con nieve y glaciar puede no bastar.
- **8 calibraciones con NSE:** V1 (M1, M2, M4a, M4b), V2, V3 y V4 (M2), más M2 calibrado con KGE en A y evaluado en B.
- Para cada configuración y período: tabla de parámetros y métricas (NSE, KGE, PBIAS, MAE y logNSE), costo computacional y balance.

### Fase 5 · Nash aplicado a M2 (§4.1), días 4 y 5
- Estimar n y k desde t_p = (n − 1)k y el tiempo medio n·k de crecientes observadas, o calibrar solo n y k en A con HBV fijo.
- M2 con y sin tránsito, **sin recalibrar HBV**. Discutir la redundancia entre el reservorio U y el tránsito.

### Fase 6 · Análisis profundo de almacenamientos (§6.0), días 6 a 8
- **M2 y M4b**: series sincronizadas de P, ETp, ET real, SWE, SM, SM/FC, U, L, flujos internos y q en todo el período de validación.
- **Tres episodios**: una creciente, una recesión prolongada y una transición seca–húmeda. En el Maipo, por ejemplo, el deshielo de un verano húmedo, el estiaje de un año de megasequía y el primer invierno lluvioso después de la sequía.
- Tabla de balances por compartimento y por episodio. Responder las 6 preguntas guía de §6.0, incluido τ = −1/ln(1 − k).

### Fase 7 · Firmas, sensibilidad y equifinalidad (§6.1–6.3), días 6 a 8
- Firmas: curvas de duración, ciclo mensual, Q5/Q50/Q95, recesiones, máximos e índice de flujo base (filtro de Ladson, como CAMELS) frente al flujo lento simulado.
- Sensibilidad con M2 calibrado: FC ±25/50 %; ETp y P ±10/20 %; PERC, k₁ y k₂ ±50 %; SM inicial 10/50/90 %. Calcular elasticidades. Repetir el calentamiento en las perturbaciones permanentes. M1 solo frente a ETp y P.
- Equifinalidad: **hipercubo latino con ≥ 2000 conjuntos** (semilla reportada) y ≥ 20 conjuntos aceptables (NSE dentro de 0.05 del óptimo). Distribuciones, correlaciones y envolventes de q, ET y SM en validación.

### Fase 8 · Comparación científica (§6.4), día 8
- M1–M2, M2–M4a (con parámetros de M2 **sin reajustar**), M4a–M4b y M2 con y sin Nash. Explicar incluso si el modelo simple gana.

### Fase 9 · Módulos B y C, días 6 a 9
- **B (§6.0A act. 2, 3 y 6):**
  - Curvas θ(ψ) y K(θ) de van Genuchten–Mualem para ≥ 2 perfiles de la cuenca.
  - Un ejemplo de Darcy saturado con dos cargas y el ΔV de un acuífero libre.
  - Hipótesis sobre los mecanismos de escorrentía: Horton frente a saturación, flujo preferencial y caudal sin lluvia (en el Maipo: el deshielo y el agua subterránea sostienen el estiaje).
- **C (§4.2):**
  - Tres tormentas por bloques alternos con la IDF de la T2. Es de San Juan (PR), así que se presenta como **tormenta ilustrativa y se discute**. Aplicar a una **subcuenca pequeña** o a la microcuenca de la T2, con el CN de `Tarea2/productos/punto2/problema_a/`.
  - Condiciones secas y húmedas (CN I y CN III) y verificación del volumen.

### Fase 10 · Auditoría del agente (§3B.3), en continuo; cierre el día 9
- Hay **una prueba en `auditoria/` por cada fila** de la tabla de riesgos:
  - Q observado permutado: la simulación debe dar idéntica.
  - Métrica de calibración recalculada desde el script de validación.
  - Máscaras sin superposición.
  - Inventario de recortes.
  - Balance independiente.
  - Laboratorio 4 reproducido.
  - Hashes de los datos.
  - Rangos fijados antes de calibrar y todas las semillas reportadas.
  - Unidades verificadas a mano.
- Documentar **≥ 2 errores o propuestas del agente** que se detectaron y corrigieron.
- **La auditoría es cruzada**: nadie audita su propio código.

### Fase 11 · Informe, presentación y ZIP (§7), días 9 a 11
- Informe en PDF de ≤ 35 páginas: introducción (módulos elegidos, hipótesis), datos y métodos, resultados y discusión física, conclusiones y uso de IA, con los 2 ejemplos de razonamiento socrático de §3A.6.
- Anexos: hipótesis, cuaderno de predicciones, auditoría y tablas proceso–ecuación–código (§3A.5) con el seguimiento manual de 2 días de HBV.
- ZIP `T3_202602_G02_<Apellido1>_<Apellido2>_<Apellido3>/`. **Descomprimirlo en otra carpeta y correrlo desde cero** antes de subirlo.

---

## 4. Reparto (3 personas)

Cada rol tiene un bloque propio de código y análisis. **En la sustentación, sin IA, cualquiera puede tener que explicar o modificar en vivo cualquier rutina** (y la sustentación vale más que el informe: 13 % frente a 12 %).

| Rol | Responsable | En una frase | Del antiguo rol D recibe |
|---|---|---|---|
| **A · Motor y eventos** | Mateo Arango | M1, M2 + nieve, Nash y módulo C | Módulo C, README, `correr_todo.py` y ZIP |
| **B · Espacio, suelos y balance** | Bryan Salazar | M4a, M4b, módulo B y balance de masa | `balance.py` y coordinación de `auditoria/` |
| **C · Experimentos e informe** | Tomás Gómez | Calibración, firmas, sensibilidad y equifinalidad | Integración del informe, `ia/` y anexos |

### Persona A · "Motor y eventos" (Mateo)
- `lectura.py`, `modelos.py`, `simular.py` (M1 y M2 con nieve) y `nash.py`. **Es la ruta crítica: M1 y M2 deben estar en GitHub hoy a las 3 p. m.**
- Pruebas de §3A.4, laboratorio 4, tabla proceso–ecuación–código y seguimiento manual de 2 días de HBV.
- Balance de largo plazo (§2) y análisis profundo de **M2** (§6.0). Comparación M1–M2 (antes de C).
- **Módulo C**: SCS-CN, tres tormentas con la IDF de la T2, hidrograma triangular y CN I/II/III. La IDF la construyó Santiago en la T2: hay que estudiarla para poder defenderla.
- README, `correr_todo.py` y **ZIP probado desde cero**.
- Redacta: datos y métodos (modelos), balance de largo plazo, análisis de M2, Nash y módulo C.

### Persona B · "Espacio, suelos y balance" (Bryan)
- M4a y M4b sobre el `paso_hbv` de A (los datos por unidad ya están). Prueba de unidades idénticas = M2. Mapa de unidades.
- Actividades 1 (AWC) y 4 de §6.0A. Análisis profundo de **M4b**. Comparaciones M2–M4a y M4a–M4b.
- **Módulo B**: actividades 2, 3 y 6.
- `balance.py` para todos los modelos. Coordina `auditoria/` y verifica que no quede ningún riesgo sin prueba.
- Redacta: unidades y suelos, análisis de M4b, módulo B, balance y auditoría.

### Persona C · "Experimentos e informe" (Tomás)
- `metricas.py` y `calibrar.py`, máscaras (calentamiento, A, B, terciles) y prueba de calentamiento.
- Las **8 calibraciones** (V1–V4 + KGE). Las de M4 las lanza C con el código de B.
- Firmas (§6.1), sensibilidad (§6.2), equifinalidad (§6.3) y tabla final de parámetros y métricas.
- **Integra el informe** (≤ 35 páginas) y los anexos. Consolida `ia/` y los 3 cuadernos.
- Redacta: protocolo, calibración y validación, firmas, sensibilidad, equifinalidad y uso de IA.

### Auditoría cruzada (§3B.3): nadie audita su propio código
| Quién audita | Código de | Riesgos de la tabla del enunciado |
|---|---|---|
| **B** (Bryan) | A (motor) | Q observado permutado, recortes silenciosos, balance independiente, ecuaciones contra el laboratorio 4 |
| **A** (Mateo) | C (calibración) | Mismo simulador en calibración y validación, máscaras sin superposición, rangos y semillas (con `git log`) |
| **C** (Tomás) | B (M4 y balance), datos y módulo C | Hashes y faltantes de los datos, unidades calculadas a mano, áreas = 4839 km², balance con sumas propias, volumen de las tormentas |

Cada uno documenta al menos un error del agente que haya detectado (el mínimo del equipo son 2).

### Tareas compartidas
| Tarea | Cómo |
|---|---|
| **Hipótesis** (§3B.2) | Commit **antes** de cada experimento. C: V1–V4, sensibilidad, equifinalidad. A: Nash, M1–M2 y tormentas. B: M2–M4a y M4a–M4b. Las escribe la persona, no el agente. |
| Rangos (`parametros/rangos.yaml`) | Los propone A y los aprueban los tres. **Primer commit de hoy**, antes de calibrar. |
| Cuaderno de predicciones | Cada uno hace los 12 laboratorios **hoy, antes de ver resultados**, y exporta el suyo (ver §1.5). |
| Declaración de IA | Cada uno lleva `ia/registro_<apellido>.md`. C los consolida. Los insumos de la T2 se reconocen al equipo de esa tarea, incluido Santiago. |
| 2 ejemplos de razonamiento socrático (§3A.6) | Uno de A (orden entre ET y descarga) y uno de B ("¿más almacenamiento implica menos escorrentía?"). |
| Introducción y conclusiones | Los tres, el domingo en la mañana. |
| Presentación (10 min) | ≈ 3 min por persona. **El PDF va dentro del ZIP**, así que también es para el domingo. |

---

## 5. Calendario (viernes 11 a domingo 13)

| Cuándo | A · Mateo | B · Bryan | C · Tomás |
|---|---|---|---|
| **Vie 11, hasta 12 m.** | `rangos.yaml` → commit; M1 + laboratorio 4 | `balance.py`; AWC (act. 1); hipótesis de M4 → commit | Hipótesis V1–V4, sensibilidad y equifinalidad → commit; `metricas.py` y máscaras |
| **Vie 11, 12 m. a 3 p. m.** | **M2 + nieve + pruebas → push** | Módulo B, act. 2 y 3 | `calibrar.py` probado con M1 |
| **Vie 11, 3 a 8 p. m.** | Nash (hipótesis antes); tabla proceso–código | **M4a y M4b → push**; unidades idénticas = M2 | V1 de M1 y M2; V2–V4 y KGE de M2 |
| **Vie 11, noche** | Seguimiento manual de 2 días; su cuaderno | Auditoría del motor de A; su cuaderno | **V1 de M4a y M4b corriendo de noche**; su cuaderno |
| **Sáb 12, mañana** | Análisis profundo de M2; M1–M2 | Análisis profundo de M4b; comparaciones de M4 | Sensibilidad y equifinalidad |
| **Sáb 12, tarde** | Módulo C (hipótesis antes); Nash final | Act. 4 y 6; balances de todos los modelos | Firmas; tabla final de métricas |
| **Sáb 12, noche** | Auditoría de C; **redacta** | Cierra `auditoria/`; **redacta** | Auditoría de B; **redacta** |
| **Dom 13, hasta 12 m.** | Introducción y conclusiones (juntos); `correr_todo.py` | Sus diapositivas; revisa figuras | **Integra el informe** |
| **Dom 13, 12 m. a 4 p. m.** | README y sus diapositivas | Revisión cruzada del informe | Anexos, `ia/`; **4 p. m.: se congela todo** |
| **Dom 13, 4 a 8 p. m.** | **ZIP desde cero en otra carpeta; subir a las 8 p. m.** | Corre el ZIP en su computador | Revisa los PDF finales |

Las 4 horas entre las 8 p. m. y las 11:59 p. m. son margen, no tiempo de trabajo.

**Ruta crítica:** `paso_hbv` de A → M4 de B y calibraciones de C. Si A se pasa de las 3 p. m., B y C siguen con M1 y con lo que no depende de M2.

**Si el tiempo no alcanza, se recorta en este orden:** (1) figuras adicionales y refinamientos; (2) calibrar Nash: se estiman n y k a mano; (3) profundidad del módulo C (10 % de la nota, compartido con Nash). **No se recorta:** interpretación e hipótesis (30 %) ni auditoría (20 %, y queda en ≤ 2.9 si se escapa un error).

---

## 6. Reglas de trabajo (como en la T2)

1. `git pull` antes de empezar, commits pequeños, nunca `push --force` ni squash.
2. No editar el código de otro sin avisar. Los archivos compartidos (README, rangos) se editan después de avisar.
3. Solo rutas relativas, nombres de archivo en ASCII, semilla fija (`np.random.default_rng(2026)`). Si un dato falla, el script **se detiene con error**: nunca se inventan ni se rellenan caudales.
4. Cada script empieza con un docstring: qué hace, entradas, salidas y decisiones.
5. **Rúbrica del informe:** interpretación física e hipótesis 30 %, verificación y auditoría 20 %, calibración, firmas y equifinalidad 15 %, hidrogramas unitarios y eventos 10 %, datos y balance 10 %, reproducibilidad 10 %, comunicación e IA 5 %. **Si el profesor encuentra un error de §3B.3 que nuestra auditoría no detectó, ese criterio queda en ≤ 2.9.** Un resultado correcto sin interpretación propia no pasa de "Básico".
