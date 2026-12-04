# Guía de trabajo · Tarea 3 (Modelación hidrológica) · Hidrología 202602

> **Documento interno.** Sirve para planear y repartir el trabajo. **No va en el ZIP.**
> Escrito el 2026-12-03. **Entrega: domingo 13-dic-2026, 11:59 p. m.** (Classroom). Quedan **10 días**: la ruta de 14 días del enunciado se comprime.
> Los números entre paréntesis (§3.2, §6.0A…) remiten a secciones del enunciado (`Tarea 3 _ Hidrología 202602.pdf`).

---

## 0. Decisiones que hay que tomar HOY (antes de escribir código)

| # | Decisión | Propuesta | Por qué |
|---|---|---|---|
| D0 | **Integrantes** | **4: Arango, Gómez, Ortega y Salazar**, con permiso del profesor. Hay que declararlo en el README, como en la T2. El ZIP se llama `T3_202602_G02_Arango_Gomez_Ortega_Salazar` y debe pasar la prueba de nombre. | El enunciado fija equipos de 1 a 3. |
| D1 | **Módulos** | **B (suelos y flujo subsuperficial) + C (SCS-CN y tormentas de diseño)**. Hay que **confirmar con el profesor** si con 4 personas sigue siendo 2 módulos. Si sobra tiempo, el **bono M5** (+0.3 sobre el informe) es lo único adicional que suma nota. | B comparte datos con M4b y con las actividades 1 y 4 del núcleo (HiHydroSoil ya está descargado en la T2). C reutiliza la IDF y la microcuenca con CN de la T2. A (Sacramento) obliga a instalar y entender código externo (Fortran o R) y suma una novena calibración. |
| D2 | **Rutina de nieve** | **Sí: grado-día por banda de elevación** en M2, M4a y M4b | En el Maipo, el **71 % de la precipitación cae como nieve** (`frac_snow` de CAMELS-CL) y el 7 % del área es glaciar. Sin nieve, el modelo pone el agua del invierno en el río en el momento equivocado y los parámetros compensan sin sentido físico (§3.2 lo advierte). |
| D3 | **Regulación** | Declararla y discutirla, sin "corregirla" | `dam_index = 1` (embalse El Yeso) y derechos consuntivos ≈ 24 m³/s (IAI ≈ 20 % del caudal medio). Hay que explicar qué efecto se espera en la recesión y en el estiaje. |
| D4 | **Período común** | Calentamiento 1980; bloques A y B de ≈ 18 años cada uno (por ejemplo A = 1981–1998 y B = 1999–2016) | La ETp Hargreaves de CAMELS termina en 2016. La ETo FAO-56 de la T2 llega hasta 2020-04. Si se usa la ETo, se puede extender B hasta 2019 e incluir la megasequía (2010–), muy útil para discutir V3 y V4. |
| D5 | **ETp** | ETo FAO-56 diaria de la T2 (`Tarea2/productos/punto1/demanda/eto_fao56_diaria.csv`) + multiplicador calibrable opcional | Lo pide el enunciado (§2). Hay que distinguir ETo, ETp del modelo y ET real. |
| D6 | **Unidades de M4** | 4 o 5 unidades formadas con las **bandas de elevación** (`Tarea2/datos/punto1/opcionales_gee/bandas_elevacion_area.csv`), por ejemplo <2000, 2000–3000, 3000–3500, 3500–4000 y >4000 m | Tiene sentido físico para la nieve. Las áreas deben sumar 4839 km². |
| D7 | **Lluvia por unidad** | Bajar **CR2MET o ERA5-Land diario por banda** con GEE (los scripts de la T2 ya agregan por banda) | Hoy solo tenemos la P **promedio de la cuenca**. Si no se consigue por unidad, M4a ≈ M2 en lluvia, pero no en nieve, porque la T cambia con la banda (gradiente térmico). Hay que documentarlo. |

**Pista física para el informe:** con CR2MET, el coeficiente de escorrentía es **≈ 0.90**. Eso da P − q ≈ 90 mm/año, frente a una ET de ≈ 310 mm/año según GLEAM (T2). O CR2MET subestima la P de alta montaña, o el glaciar aporta agua que no viene de la lluvia del período, o ambas cosas. Esto debe aparecer en el balance de largo plazo (§2) y en la interpretación de los parámetros: un modelo sin ese aporte "inventará" agua con β, FC o la ETp.

---

## 1. Preparación (día 1, todos)

1. **Entorno (cada uno en su computador).** Python 3.13, igual que en la T2: no mezclar versiones, porque los resultados de la calibración deben reproducirse. Git en la terminal: GitHub Desktop sirve para hacer commits, pero el informe pide el historial y las pruebas desde la línea de comandos. Crear un entorno virtual y un `requirements.txt` con versiones fijas: numpy, pandas, scipy, matplotlib, pytest y, si se recortan rásteres, geopandas y rasterio.
2. **Repo:** `https://github.com/mateoarango13/Tarea-3_Hidrologia` (rama `main`). Mateo debe dar acceso de colaborador a los otros tres. Cada uno lo clona y se crea la estructura obligatoria (§7.1):
   ```
   codigo/  datos/  parametros/  hipotesis/  auditoria/  ia/  resultados/  figuras/  informe/
   README.md  requirements.txt
   ```
3. **Primer commit de `parametros/rangos.yaml`** con los rangos de §3.1 y §3.2 (más los de nieve y Nash) **antes de calibrar nada**. La auditoría §3B.3 lo exige: el historial de Git debe mostrar el orden.
4. **Regla de oro de Git (§3B.2 y §3B.4):** cada hipótesis va en `hipotesis/` en un commit **anterior** al de sus resultados. Nunca se compacta el historial (no se hace squash).
5. **Laboratorios y cuaderno de predicciones:** página interactiva en https://carlosdhoyos.github.io/cursos/hidrologia/tarea-3-202602.html
   - El botón **"Cuaderno"** (abajo a la derecha) guarda cada predicción y cada autoverificación **solo en ese navegador**. Si se borran los datos del navegador o se cambia de computador, se pierde.
   - Cada uno hace los 12 laboratorios y las autoverificaciones **en su propio navegador, antes de ver los resultados** de la tarea. Debe escribir "G02 · Arango, Gómez, Ortega, Salazar" en el campo del grupo y su nombre al principio. Luego descarga el cuaderno en **.md y .json** y lo sube a `anexos/cuadernos/cuaderno_<apellido>.md` y `.json`.
   - En la sustentación el profesor puede abrir cualquier laboratorio y pedirle a cualquiera que prediga.

---

## 2. Arquitectura del código (contrato entre integrantes)

Siguiendo §3A.1: el paso diario va separado de la simulación, la simulación de la calibración y la calibración de las gráficas.

| Archivo | Contenido | Responsable |
|---|---|---|
| `codigo/datos.py` | Lee P, T, ETp y Q, convierte q = 86.4·Q/A, aplica la máscara de válidos y **no rellena caudales** | A |
| `codigo/modelos.py` | `paso_m1(S, P, ETp, par)`, `paso_nieve(...)` y `paso_hbv(estados, P, ETp, par)`. Cada uno devuelve **estados nuevos + diccionario con todos los flujos internos**. **No reciben Q observado.** | A |
| `codigo/simular.py` | `simular(modelo, forzamientos, par, estados0)` → DataFrame con todos los estados y flujos diarios. M4a y M4b reutilizan `paso_hbv` por unidad y ponderan por Aᵢ/A. | A (M1, M2) y B (M4) |
| `codigo/balance.py` | Residual **independiente** P − E − q − ΔS por compartimento y total, a partir de las series guardadas, con tolerancia explícita (§3.6) | D |
| `codigo/metricas.py` | NSE, KGE, PBIAS, MAE y logNSE con un ε común | C |
| `codigo/calibrar.py` | Evolución diferencial (SciPy) con semilla, presupuesto y criterio de convergencia; **llama al mismo `simular`** que la validación | C |
| `codigo/nash.py` | Pesos integrados wⱼ, truncamiento y normalización; convolución solo de q_r | A |
| `codigo/pruebas/` | Las 6 pruebas de §3A.4 automatizadas (pytest o un script) | A escribe, D revisa |
| `codigo/scs_cn.py` | Módulo C | D |
| `auditoria/` | Una prueba por cada riesgo de §3B.3 | D |

---

## 3. Paso a paso (lo que exige el enunciado, en orden)

### Fase 1 · Datos y balance de largo plazo (§2), días 1 y 2
- Reutilizar `Tarea2/datos/punto1/base/base_diaria_punto1.csv`, que tiene P CR2MET, T, Q en m³/s y en mm, ERA5-Land, PET Hargreaves y SWE de CAMELS.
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

## 4. Reparto (4 personas)

Cada rol tiene un bloque propio de código y análisis. Las tareas compartidas están al final. **En la sustentación, sin IA, cualquiera puede tener que explicar o modificar en vivo cualquier rutina**: el reparto es para producir, no para estudiar solo lo propio.

### Persona A · "Motor del modelo": datos, M1, M2 + nieve y Nash
- Fase 1 completa (datos, unidades, balance de largo plazo y Budyko).
- `datos.py`, `modelos.py`, `simular.py` (M1 y M2) y `nash.py`.
- Pruebas de §3A.4 y reproducción del laboratorio 4.
- Tabla proceso–ecuación–código de M1 y M2 y **seguimiento manual de 2 días de HBV** (uno lluvioso y uno seco).
- Análisis profundo de **M2** (§6.0): 3 episodios y tabla de balances.
- Redacta: Datos y métodos (modelos), §2 de Resultados y Nash.

### Persona B · "Espacio y suelos": M4a, M4b y módulo B
- Unidades espaciales, forzamientos por unidad (descarga por GEE si se decide en D7) y mapas.
- Actividad 1 (AWC) y actividad 4 de §6.0A (dos parametrizaciones de HBV, perturbaciones de FC frente a PERC).
- M4a y M4b sobre el `paso_hbv` de A. Prueba de unidades idénticas = M2. Comparación de M4b físico con el homogéneo equivalente.
- Análisis profundo de **M4b** (la "otra configuración" de §6.0).
- **Módulo B**: actividades 2, 3 y 6.
- Comparaciones M2–M4a (transferencia sin reajuste) y M4a–M4b.
- Redacta: unidades, suelos, módulo B y esas dos comparaciones.

### Persona C · "Experimentos": calibración, firmas, sensibilidad y equifinalidad
- `metricas.py` y `calibrar.py`, con máscaras (calentamiento, A, B, terciles húmedos y secos) y prueba de suficiencia del calentamiento.
- Las **8 calibraciones** (V1–V4 + KGE): corre las de M1 y M2 en cuanto A las entregue y las de M4 cuando B las tenga.
- Firmas (§6.1), sensibilidad (§6.2), equifinalidad (§6.3) y comparación M1–M2.
- Tabla final de parámetros y métricas por configuración y período, con el costo computacional.
- Redacta: protocolo, calibración y validación, firmas, sensibilidad y equifinalidad.

### Persona D · "Verificación, eventos y entrega": balance, auditoría, módulo C y ZIP
- `balance.py`: residual **independiente** por compartimento y total para todos los modelos (§3.6), con tolerancia explícita. Distingue error numérico de pérdida física.
- **Auditoría §3B.3 completa**, una prueba por riesgo en `auditoria/`. Es cruzada: D no escribió el código que audita. Revisa además las pruebas de A y documenta los ≥ 2 errores del agente.
- **Módulo C**: SCS-CN, tres tormentas por bloques alternos con la IDF de la T2, hidrograma triangular, CN I/II/III y verificación del volumen.
- Coordina `hipotesis/`: revisa que cada hipótesis quede en un commit anterior al de sus resultados (`git log` como evidencia).
- Consolida `ia/` y los 4 cuadernos de predicciones. Escribe el README (integrantes, módulos, comandos, semillas, fuentes) y `correr_todo.py`. **Arma el ZIP y lo prueba desde cero.**
- Editor del informe: integra las secciones, cuida el límite de 35 páginas y arma los anexos.
- Redacta: verificación y auditoría, módulo C y uso de IA.
- *Opcional, solo si todo lo anterior está cerrado el día 8:* el bono M5.

### Propuesta de asignación (ajústenla entre ustedes)
| Rol | Propuesta | Razón |
|---|---|---|
| A · Motor del modelo | Mateo Arango | Hizo los datos y la ETo del punto 1 de la T2, que son la entrada de M1 y M2 |
| B · Espacio y suelos | Bryan Salazar | Bloque independiente, centrado en datos espaciales y física de suelos |
| C · Experimentos | Tomás Gómez | Bloque de cómputo pesado y análisis estadístico |
| D · Verificación, eventos y entrega | Santiago Ortega | Construyó la IDF de la T2, que es la entrada del módulo C, y ya llevó la auditoría del punto 2 |

### Tareas compartidas
| Tarea | Cómo |
|---|---|
| **Hipótesis** (§3B.2) | Quien corre el experimento escribe la hipótesis y la sube **antes**. Los otros tres la leen y opinan en 10 minutos, sin ver resultados. |
| Laboratorios y cuaderno de predicciones | Cada uno los hace en su navegador y exporta el suyo (ver §1.5). D los consolida. |
| Declaración de IA (`ia/`) | Cada uno lleva `ia/registro_<apellido>.md`: herramienta, instrucciones, qué se delegó, qué se verificó, qué se rechazó. D lo consolida. |
| 2 ejemplos de razonamiento socrático (§3A.6) | Uno de A (por ejemplo, el orden ET y descarga) y uno de B (por ejemplo, "¿más almacenamiento implica menos escorrentía?"). |
| Introducción y conclusiones | Se escriben juntos el día 8. |
| Presentación (10 min para 4 personas) | Unos 2.5 minutos por persona. Ensayo con preguntas cruzadas: cada uno debe poder modificar en vivo el `paso_hbv` (por ejemplo, invertir ET y descarga) y predecir el efecto. |

---

## 5. Calendario

| Día | Fecha | A · Motor | B · Espacio y suelos | C · Experimentos | D · Verificación y entrega |
|---|---|---|---|---|---|
| 1 | jue 3-dic | Reunión: decisiones D0–D7, repo, entorno, `parametros/rangos.yaml` (commit) | ídem | ídem | ídem; escribe al profesor por D1 (módulos con 4 personas) |
| 2 | vie 4 | Datos, balance largo plazo, M1 + lab. 4 | Unidades, áreas, descarga de forzamientos por unidad | `metricas`, máscaras, esqueleto de `calibrar` (probado con M1) | `balance.py`; esqueleto de `auditoria/`; hashes de datos; README |
| 3 | sáb 5 | M2 + nieve, pruebas §3A.4 | AWC (act. 1), FCᵢ, hipótesis de M4 | Hipótesis V1–V4 → commit; prueba de calentamiento | Revisa las pruebas de A; hipótesis del módulo C → commit; tormentas IDF |
| 4 | dom 6 | Nash, tabla proceso–código, seguimiento manual | M4a, M4b, prueba de unidades idénticas | V1 de M1 y M2; V2–V4 y KGE de M2 | Auditoría: Q permutado, máscaras, métrica recalculada, lab. 4 |
| 5 | lun 7 | Hipótesis 6.0 → commit; análisis profundo de M2 | Act. 4; V1 de M4a y M4b (con C) | Hipótesis de sensibilidad y equifinalidad → commit; LHS de 2000 | Módulo C: SCS-CN + hidrograma triangular, CN I/II/III |
| 6 | mar 8 | Episodios y balances de M2; Nash con y sin tránsito | Análisis profundo de M4b; módulo B (act. 2 y 3) | Sensibilidad, equifinalidad, firmas | Auditoría de M4 y de la calibración; balance de todos los modelos |
| 7 | mié 9 | Comparación M1–M2 (con C); figuras | Módulo B act. 6; comparaciones 6.4 | Envolventes y figuras | Cierre de la auditoría (≥ 2 errores del agente); `correr_todo.py` |
| 8 | jue 10 | Redacción de su parte + introducción y conclusiones (juntos) | ídem | ídem | Integra el informe |
| 9 | vie 11 | Revisión cruzada del borrador completo | ídem | ídem | Anexos, `ia/`, cuadernos |
| 10 | sáb 12 | Presentación + ensayo | ídem | ídem | **ZIP desde cero** en otra carpeta |
| — | **dom 13** | **Entrega antes de las 11:59 p. m.** (margen para imprevistos) | | | |

**Ruta crítica:** `paso_hbv` de A (día 3) → calibraciones de C, M4 de B y auditoría de D. Si A se atrasa, C prueba su calibrador con M1, B prueba M4 con un `paso_hbv` provisional sin nieve y D adelanta el módulo C, que no depende de HBV.

---

## 6. Reglas de trabajo (como en la T2)

1. `git pull` antes de empezar, commits pequeños, nunca `push --force` ni squash.
2. No editar el código de otro sin avisar. Los archivos compartidos (README, rangos) se editan después de avisar.
3. Solo rutas relativas, nombres de archivo en ASCII, semilla fija (`np.random.default_rng(2026)`). Si un dato falla, el script **se detiene con error**: nunca se inventan ni se rellenan caudales.
4. Cada script empieza con un docstring: qué hace, entradas, salidas y decisiones.
5. **Rúbrica del informe:** interpretación física e hipótesis 30 %, verificación y auditoría 20 %, calibración, firmas y equifinalidad 15 %, hidrogramas unitarios y eventos 10 %, datos y balance 10 %, reproducibilidad 10 %, comunicación e IA 5 %. **Si el profesor encuentra un error de §3B.3 que nuestra auditoría no detectó, ese criterio queda en ≤ 2.9.** Un resultado correcto sin interpretación propia no pasa de "Básico".
