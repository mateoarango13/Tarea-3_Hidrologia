# Cuaderno de predicciones · Tarea 3 · Hidrología 202602

Grupo del curso y equipo: (sin indicar)
Exportado: 14/12/2026, 3:32:05 p.m.

## Autoverificación · Sección 1
_14/12/2026, 2:26:36 p.m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Autoverificación · Sección 2
_14/12/2026, 2:26:51 p.m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:30:04 p.m._

- Contexto: M1; tormenta 65 mm; humedad inicial 35 %; capacidad 120 mm; k 0.35
- Predicción: pico 22.8 mm/d el día 5; volumen 197.4 mm
- Resultado: pico 23.9 mm/d el día 5; volumen 142.4 mm; r = 0.94
- Explicación: Dibuje bastante bien en la forma y el momento del pico: el pico simulado es de 23.9 mm/d en el día 5 y la predicción quedó en 22.8 mm/d también en el día 5 (desfase de 0 días y una correlación alta, $r = 0.94$). Eso pasa porque con $k = 0.35$ el reservorio descarga el 35 % de lo disponible tras descontar $E$ en el mismo paso diario en que entra la lluvia, así que el timing y la magnitud máxima quedaron bien captados.
Donde sí me equivoqué fue en el volumen acumulado: la predicción dio 197.4 mm frente a 142.4 mm de la simulación (un error de volumen del 39 %). Al dibujar la curva, deje la cola o el nivel general de caudal un poco más alto durante los días siguientes, sumando más agua a lo largo de toda la ventana de tiempo de lo que realmente sale por $q = k(W - E)$ mientras el almacenamiento $S$ se va vaciando y parte del agua se va por evapotranspiración. 

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:35:57 p.m._

- Contexto: M2; tormenta 141 mm; humedad inicial 22 %; capacidad 190 mm; k 0.85
- Predicción: pico 59.4 mm/d el día 24; volumen 196.0 mm
- Resultado: pico 38.4 mm/d el día 24; volumen 56.7 mm; r = 0.86
- Explicación: En esta corrida de M2 acerté en el momento del pico principal: ambos ocurren en el día 24 (desfase de 0 días) y la correlación es alta ($r = 0.86$), lo que refleja que capté bien que el segundo evento genera la respuesta más fuerte tras humedecerse el suelo.
Sin embargo, fallé al sobreestimar tanto el pico como el volumen total: dibujé un pico de 59.4 mm/d frente a los 38.4 mm/d simulados, y un volumen acumulado de 196.0 mm frente a 56.7 mm (un error de volumen del 246 %). Esto ocurre porque en M2 la lluvia se reparte entre la humedad del suelo $SM$, la evapotranspiración real limitada por el umbral relativo $LP \cdot FC$, la percolación máxima $PERC = 2\text{ mm/día}$ hacia el reservorio inferior $L$ y la descarga rápida $q_r = k_1(U^* - D)$ con $k_1 = 0.85$. Al dibujar la curva dejé valores más altos en el pico y mantuve más caudal durante los días siguientes (incluyendo subidas adicionales después del día 30), lo que infló el agua acumulada a la salida mucho más de lo que permite el balance y la partición interna de este modelo.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:37:55 p.m._

- Contexto: M2; tormenta 141 mm; humedad inicial 22 %; capacidad 190 mm; k 0.85
- Predicción: pico 44.5 mm/d el día 24; volumen 85.6 mm
- Resultado: pico 38.4 mm/d el día 24; volumen 56.7 mm; r = 0.94
- Explicación: Básicamente, mejoro mucho porque volví a repetir el mismo ejercicio, lo que si noto es que el volumen es muy sensible. Porque ambas curvas son bastantes parecidas. 

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:39:55 p.m._

- Contexto: M3; tormenta 3 mm; humedad inicial 100 %; capacidad 30 mm; k 0.05
- Predicción: pico 0.6 mm/d el día 14; volumen 18.2 mm
- Resultado: pico 0.4 mm/d el día 0; volumen 9.6 mm; r = -0.23
- Explicación: La curva tiene la forma cualitativa, donde se observa practicamente una linea recta plana, pero cuantitativamente el resultado es erróneo, de hecho, fallé tanto en la ubicación del pico como en el volumen acumulado: mi predicción alcanzó un máximo de 0.6 mm/d alrededor del día 14 y un volumen de 18.2 mm, mientras que la simulación tuvo su pico de 0.4 mm/d en el día 0 y un volumen de 9.6 mm, con un desfase de 14 días, un error de volumen del 90 % y una correlación negativa de $r = -0.23$.
En la gráfica se ve que el caudal simulado arranca en su valor más alto (~0.4 mm/d en el día 0) y luego va bajando de forma suave y continua a lo largo de la simulación, sin generar un pico tardío ni subidas pronunciadas tras las lluvias del día 5 y del día 24. Eso ocurre porque en esta analogía de cinco depósitos ya hay agua y descargas activas desde el inicio (escorrentía/flujo lateral y aportes base), mientras que las tormentas son muy pequeñas (3 mm el día 5 y 1.95 mm el día 24) y la descarga rápida está en 0.05. En cambio, yo dibujé una curva que empezó por debajo, subió hasta el día 14 y se mantuvo por encima de la simulada durante buena parte del periodo, lo que invirtió la tendencia (de ahí el $r = -0.23$) y sumó casi el doble de volumen.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:44:24 p.m._

- Contexto: M4a; tormenta 150 mm; humedad inicial 34 %; capacidad 300 mm; k 0.7
- Predicción: pico 36.3 mm/d el día 24; volumen 226.1 mm
- Resultado: pico 32.1 mm/d el día 24; volumen 75.3 mm; r = 0.71
- Explicación: En esta corrida de M4a acerté en la fecha del pico principal (ambos se dan en el día 24, con desfase de 0 días) y logré una altura parecida en ese máximo (36.3 mm/d predichos frente a 32.1 mm/d simulados), además de una correlación positiva de $r = 0.71$.
Sin embargo, me pasé bastante en el volumen acumulado: mi predicción dio 226.1 mm frente a los 75.3 mm de la simulación (un error de volumen del 200 %), mientras que en el balance acumulado al día 59 entran $P = 247.5\text{ mm}$, salen $ET = 106.9\text{ mm}$ y $Q = 75.3\text{ mm}$, y queda $\Delta S = 65.3\text{ mm}$ retenido en el sistema. Al dibujar la curva dejé un caudal más ancho y sostenido alrededor de la primera tormenta, antes y durante el segundo pico, y con pequeños repuntes adicionales después del día 30, lo que sumó mucha más escorrentía de la que realmente sale al promediar las tres unidades (con $FC = 300\text{ mm}$, $\beta = 2$, $PERC = 2\text{ mm/día}$, $k_1 = 0.70$ y $k_2 = 0.025$) y dejar agua almacenada en los depósitos

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 2:58:35 p.m._

- Contexto: M4b; tormenta 150 mm; humedad inicial 100 %; capacidad 30 mm; k 0.7
- Predicción: pico 73.8 mm/d el día 5; volumen 233.9 mm
- Resultado: pico 96.9 mm/d el día 5; volumen 213.2 mm; r = 0.84
- Explicación: En esta corrida de M4b acerté en el momento del pico principal (ambos se dan en el día 5, con desfase de 0 días), obtuve un volumen total muy cercano al simulado (233.9 mm frente a 213.2 mm, con un error de volumen del 10 %) y logré una correlación alta ($r = 0.84$). Eso ocurrió porque capté bien que, al arrancar con humedad inicial relativa del 100 % y capacidades de suelo pequeñas (60 %, 100 % y 140 % sobre 30 mm), la tormenta de 150 mm del día 5 genera una respuesta fuerte e inmediata, y que la segunda tormenta (del 65 %) produce un pico menor que el primero.
Donde tuve diferencias puntuales fue en las magnitudes de los picos y en un leve adelanto del segundo pico: dejé el pico del día 5 más bajo de lo simulado (73.8 mm/d frente a 96.9 mm/d), adelanté el segundo pico al día 23 con menor altura en comparación con el día 24 simulado, y mantuve un poco más de caudal en los días siguientes a cada tormenta. Esto se explica por cómo se reparte el agua en cada unidad entre la humedad del suelo, la evapotranspiración real, la percolación máxima de 2 mm/día y la descarga rápida con $k_1 = 0.70$, lo que en la simulación concentra más el pico del día 5 y el del día 24 al promediar las tres unidades.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 3:00:42 p.m._

- Contexto: M5; tormenta 0 mm; humedad inicial 0 %; capacidad 30 mm; k 0.05; tránsito 0.9
- Predicción: pico 0.0 mm/d el día 0; volumen 0.0 mm
- Resultado: pico 0.0 mm/d el día 0; volumen 0.0 mm; r = —
- Explicación: En este ejemplo tan extremo, acepte en todo porque el caso es un poco evidente con logica y no quiere saber o estimar picos. 

## Autoverificación · Sección 3
_14/12/2026, 3:01:40 p.m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 3 correctas al primer intento

## Orden de operaciones · predicción
_14/12/2026, 3:03:43 p.m._

- Contexto: S₀ 75 mm; P 88 mm; ETp 1 mm/d; k 0.2
- Predicción: A · ET primero
- Resultado: Prácticamente igual (Q acumulado A 305.2 mm, B 308.1 mm)
- Explicación: Marqué A: ET primero y no era esa. El resultado dio Prácticamente igual, con un caudal acumulado de 305.2 mm en A y 308.1 mm en B (apenas un 1.0 % de diferencia).
En un solo día, cuando $W = 163.00\text{ mm}$, el orden B descarga un poco más ($32.60\text{ mm}$ frente a $32.40\text{ mm}$ en A, una diferencia de $0.20\text{ mm}$) y deja un almacenamiento final ligeramente menor ($129.40\text{ mm}$ frente a $129.60\text{ mm}$). A lo largo de los 60 días con lluvias los días 5, 24 y 40, B acumula un poco más de caudal porque aplica la descarga antes de descontar la evapotranspiración, mientras que A deja un poco más de ET acumulada (15.2 mm frente a 12.3 mm en B). Sin embargo, como la evapotranspiración diaria está limitada por $ET_p = 1\text{ mm/día}$ y el umbral $S_c = 100\text{ mm}$, la diferencia de agua evaporada entre ambos órdenes es pequeña frente al volumen total que pasa por el sistema, y ambos conservan la masa, por lo que las curvas acumuladas de caudal quedan casi superpuestas

## Orden de operaciones · predicción
_14/12/2026, 3:04:40 p.m._

- Contexto: S₀ 75 mm; P 88 mm; ETp 1 mm/d; k 0.2
- Predicción: B · descarga primero
- Resultado: Prácticamente igual (Q acumulado A 305.2 mm, B 308.1 mm)

## Orden de operaciones · predicción
_14/12/2026, 3:05:34 p.m._

- Contexto: S₀ 75 mm; P 0 mm; ETp 10 mm/d; k 0.2
- Predicción: B · descarga primero
- Resultado: B · descarga primero (Q acumulado A 48.2 mm, B 53.6 mm)
- Explicación: porque con esta configuración el caudal acumulado llega a 53.6 mm en B frente a 48.2 mm en A (una diferencia del 11.1 %), mientras que la evapotranspiración acumulada queda menor en B (21.4 mm frente a 26.8 mm en A).
En un solo día con $W = 75.00\text{ mm}$, el orden B descarga 15.00 mm frente a 13.50 mm del orden A (+1.50 mm), porque aplica primero la fracción de descarga sobre el agua disponible antes de que actúe la evapotranspiración, lo que deja menos agua para evaporar (6.00 mm en B frente a 7.50 mm en A, una diferencia de -1.50 mm). A lo largo de los 60 días ese mismo mecanismo se repite en cada paso y hace que B acumule más caudal a la salida sin romper la conservación de masa: ambos órdenes reparten la misma agua total de formas distintas.

## Autoverificación · Sección 3A
_14/12/2026, 3:13:23 p.m._

- Contexto: —
- Predicción: —
- Resultado: 1 de 2 correctas al primer intento

## Encuentra el error del agente
_14/12/2026, 3:16:21 p.m._

- Contexto: —
- Predicción: —
- Resultado: 7 de 7 errores encontrados al primer intento

## Autoverificación · Sección 3B
_14/12/2026, 3:17:10 p.m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Tormenta de diseño · pico con condición III
_14/12/2026, 3:19:36 p.m._

- Contexto: IDF K 1200, m 0.2, θ 10, η 0.8; T 25 años; D 6 h; Δt 30 min; CN(II) 75; Tp 3 h; A 100 km²; pico con la condición actual (II) 272.0 m³/s
- Predicción: 272 m³/s
- Resultado: 430.6 m³/s
- Explicación: Me quedé corto al poner 272 m³/s (casi igual al caudal pico de la condición normal II, que era 272.0 m³/s) porque subestimé el salto no lineal que produce pasar de CN(II) = 75 a CN(III) en la ecuación de condición antecedente. Al aumentar el número de curva a condición húmeda (III), la retención potencial máxima $S$ disminuye drásticamente y también baja la abstracción inicial $I_a = 0.2S$, por lo que una mayor fracción de la lluvia total ($P = 120.9\text{ mm}$) se convierte en precipitación efectiva ($P_e$) en cada bloque de la tormenta de diseño. Como el hidrograma unitario triangular convoluciona los incrementos de precipitación efectiva con el mismo tiempo al pico ($T_p = 3\text{ h}$) y área ($100\text{ km}^2$), al crecer bastante $P_e$ en los pulsos principales el caudal pico sube hasta 430.6 m³/s.

## Tormenta de diseño · pico con condición III
_14/12/2026, 3:20:46 p.m._

- Contexto: IDF K 1200, m 0.2, θ 10, η 0.8; T 25 años; D 6 h; Δt 30 min; CN(II) 75; Tp 3 h; A 100 km²; pico con la condición actual (III) 544.9 m³/s
- Predicción: 520 m³/s
- Resultado: 544.9 m³/s
- Explicación: Tuve un buen desplazamiento, dado los parámetros. Además de que mire la curva, para poder comparar en base a lo que había obtenido anteriormente donde me equivoqué. 

## Autoverificación · Sección 4
_14/12/2026, 3:21:38 p.m._

- Contexto: —
- Predicción: —
- Resultado: 1 de 3 correctas al primer intento

## Calibración manual de M2 · resumen
_14/12/2026, 3:22:44 p.m._

- Contexto: parámetros actuales {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; 600 conjuntos guardados
- Predicción: —
- Resultado: NSE_A actual 0.58, B no revelado; mejor NSE_A 0.76; 6 conjuntos aceptables con δ = 0.05

## Calibración manual de M2 · resumen
_14/12/2026, 3:22:47 p.m._

- Contexto: parámetros actuales {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; 2200 conjuntos guardados
- Predicción: —
- Resultado: NSE_A actual 0.58, B no revelado; mejor NSE_A 0.78; 10 conjuntos aceptables con δ = 0.05

## Calibración manual · predicción del NSE en validación
_14/12/2026, 3:23:57 p.m._

- Contexto: parámetros {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; NSE_A 0.58
- Predicción: 0.4
- Resultado: -0.31
- Explicación: Fallé al predecir el NSE del bloque B (2002) porque aposté por 0.4 esperando un ajuste moderado parecido al de calibración, pero el resultado real fue -0.31 con KGE = -0.01 y PBIAS = 72.6 %

## Calibración manual · predicción del NSE en validación
_14/12/2026, 3:25:58 p.m._

- Contexto: parámetros {"FC":250,"beta":4.8,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; NSE_A 0.22
- Predicción: -0.32
- Resultado: -0.31
- Explicación: Acerte porque pude ver el resultado, creí que se iba ocultar al cambiar a una escala logarítmica, pero obtuve el mismo NSE

## Autoverificación · Sección 5
_14/12/2026, 3:26:54 p.m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Triángulo textural · predicción de AWC
_14/12/2026, 3:29:08 p.m._

- Contexto: —
- Predicción: Arcilla
- Resultado: Franco limoso (AWC: arena 1, franco limoso 136, arcilla 76 mm/m. La arcilla retiene mucha agua, pero gran parte a succiones mayores que el punto de marchitez. Con los parámetros medios de la clase arena, el suelo drena casi por completo antes de 330 cm: por eso en suelos arenosos la capacidad de campo suele definirse a succiones menores (100 cm o menos).)
- Explicación: Pensé que la arcilla tendría mayor agua disponible porque retiene mucha agua por su textura fina, pero al ver el mecanismo entendí que gran parte del agua retenida en la arcilla queda a succiones mayores que el punto de marchitez,

## Triángulo textural · predicción de AWC
_14/12/2026, 3:30:47 p.m._

- Contexto: —
- Predicción: Franco limoso
- Resultado: Franco limoso (AWC: arena 1, franco limoso 136, arcilla 76 mm/m. La arcilla retiene mucha agua, pero gran parte a succiones mayores que el punto de marchitez. Con los parámetros medios de la clase arena, el suelo drena casi por completo antes de 330 cm: por eso en suelos arenosos la capacidad de campo suele definirse a succiones menores (100 cm o menos).)
- Explicación: Como ya vi en la prueba anterior, el franco limoso supera claramente tanto a la arcilla como a la arena en agua disponibl

## Autoverificación · Sección 6
_14/12/2026, 3:31:42 p.m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 3 correctas al primer intento

