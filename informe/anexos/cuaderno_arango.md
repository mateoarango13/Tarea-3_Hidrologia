# Cuaderno de predicciones · Tarea 3 · Hidrología 202602

Grupo del curso y equipo: (sin indicar)
Exportado: 14/12/2026, 2:50:22 p. m.

## Autoverificación · Sección 1
_14/12/2026, 12:11:08 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Autoverificación · Sección 2
_14/12/2026, 12:18:24 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 12:39:13 p. m._

- Contexto: M1; tormenta 65 mm; humedad inicial 35 %; capacidad 120 mm; k 0.35
- Predicción: pico 23.6 mm/d el día 4; volumen 238.2 mm
- Resultado: pico 23.9 mm/d el día 5; volumen 139.9 mm; r = 0.69
- Explicación: Le atiné casi exacto a la altura del primer pico (23.6 contra 23.9 mm/día) y a empezar por encima de cero, porque M1 descarga agua desde el inicio aunque no haya llovido (no tiene umbral) y responde de una vez cuando cae la lluvia.

Sin embargo, el pico me quedó corrido un día porque lo puse en el día 4 en vez del 5, y en este modelo el caudal máximo ocurre exactamente el mismo día que llueve porque no tiene ningún retardo.

También me pasé mucho en el volumen (+70 %) porque dibujé la bajada después de la primera lluvia demasiado lenta, cuando en realidad con k = 0.35 el agua se vacía muy rápido y cae casi a cero en pocos días al no tener flujo base. Además, entre el día 14 y el 24 la línea me quedó subiendo sin que estuviera lloviendo, lo que sumó bastante agua que en realidad no existe en el sistema.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 12:51:07 p. m._

- Contexto: M2; tormenta 65 mm; humedad inicial 35 %; capacidad 120 mm; k 0.35
- Predicción: pico 5.7 mm/d el día 24; volumen 20.6 mm
- Resultado: pico 3.4 mm/d el día 24; volumen 7.6 mm; r = 0.85
- Explicación: Acerté muy bien en la forma general del hidrograma (r = 0.85) y en el día exacto del pico (desfase de 0 días, en el día 24). También le atiné a que el segundo pico es más alto que el primero aunque la segunda lluvia sea menor, porque al inicio el suelo está seco (35 % de humedad) y absorbe casi toda la primera tormenta; luego, para el día 24, el suelo ya está mucho más húmedo y deja pasar más agua hacia el reservorio rápido.

Sin embargo, me pasé en la altura de los picos (5.7 contra 3.4 mm/día) y sobre todo en el volumen total (+172 %; 20.6 contra 7.6 mm). Esto pasó porque dibujé la línea de flujo base entre tormentas y al final demasiado alta (alrededor de 1.5 a 2.5 mm/día, e incluso subiendo un poquito al final), cuando en realidad el reservorio lento L recibe muy poca agua y descarga con k2 = 0.025, así que el flujo base real es muy bajito (casi pegado a cero, pero sin apagarse). Al dejar esa línea tan alta durante tantos días, se acumuló mucho volumen de más.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 1:19:07 p. m._

- Contexto: M3; tormenta 65 mm; humedad inicial 35 %; capacidad 120 mm; k 0.35
- Predicción: pico 7.7 mm/d el día 5; volumen 16.8 mm
- Resultado: pico 6.6 mm/d el día 5; volumen 16.2 mm; r = 0.88
- Explicación: Esta vez la predicción quedó muy cerca de la simulación, con un error de volumen de apenas 3 % (16.8 contra 16.2 mm), 0 días de desfase en el pico (día 5) y una correlación alta (r = 0.88). Acerté en que el primer pico es más alto que el segundo (al revés de M2) y que queda en un punto intermedio entre M1 y M2, porque en Sacramento primero se llena el agua de tensión superior y, una vez llena, el excedente pasa al agua libre superior generando flujo lateral rápido, mientras otra parte percola hacia la zona inferior. También acerté en que después de cada lluvia el caudal cae rápido y queda una línea de flujo base muy bajita y constante sostenida por los depósitos inferiores.

Las pequeñas diferencias estuvieron en que me pasé un poquito en la altura de los dos picos (7.7 contra 6.6 mm/día en el primero y un poco más en el segundo), porque el llenado del agua de tensión y la percolación no lineal hacia la zona inferior retuvieron algo más de agua de la que calculé, sobre todo en la segunda lluvia que era menor y primero tuvo que reponer lo evaporado en los días secos.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 1:30:01 p. m._

- Contexto: M4a; tormenta 65 mm; humedad inicial 35 %; capacidad 120 mm; k 0.35
- Predicción: pico 4.0 mm/d el día 24; volumen 10.2 mm
- Resultado: pico 4.2 mm/d el día 24; volumen 9.5 mm; r = 0.81
- Explicación: En esta predicción me fue muy bien: casi le atino exacto a la altura del pico (4.0 contra 4.2 mm/día), con 0 días de desfase (día 24), buena correlación (r = 0.81) y un error de volumen de apenas 8 % (10.2 contra 9.5 mm). Acerté en que el segundo pico sube más que en M2 (4.2 frente a 3.4 mm/día) a pesar de que la lluvia promedio de la cuenca es exactamente la misma, porque la unidad que recibe el 135 % de la lluvia moja mucho más su suelo en la primera tormenta y llega al día 24 mucho más húmeda; por la respuesta no lineal del suelo en HBV, esa unidad húmeda dispara mucho más la escorrentía y jala hacia arriba el promedio de toda la cuenca.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 1:45:34 p. m._

- Contexto: M4b; tormenta 55 mm; humedad inicial 37 %; capacidad 60 mm; k 0.35
- Predicción: pico 4.5 mm/d el día 5; volumen 8.5 mm
- Resultado: pico 3.8 mm/d el día 5; volumen 9.6 mm; r = 0.90
- Explicación: Esta predicción me salió muy bien, con una correlación alta (r = 0.90), 0 días de desfase en el pico (día 5) y un error de volumen pequeño (-11 %; 8.5 contra 9.6 mm). Acerté en que esta vez el primer pico es más alto que el segundo, porque al bajar la capacidad de referencia del suelo a 60 mm los suelos son mucho menos profundos y se saturan con la primera tormenta de 55 mm; luego, en los días secos, la evaporación los seca bastante antes de la segunda lluvia (que es menor). Además, como la unidad que más lluvia recibe (135 %) también tiene el suelo más profundo (140 % de FC), amortigua bastante el pico y lo mantiene alrededor de 3.8 mm/día.

La pequeña diferencia estuvo en que dibujé el primer pico un poquito más alto y puntiagudo de la cuenta (4.5 contra 3.8 mm/día), pero al mismo tiempo me quedé algo corto en el volumen total (-11 %). Esto pasó porque bajé la curva demasiado rápido después de cada lluvia y dejé la línea de los días secos casi en cero, cuando en la simulación real la recesión rápida tarda unos 2 o 3 días en vaciarse y el flujo base del reservorio lento L va sumando un poquito de agua todos los días hasta completar esos 9.6 mm.

## Laboratorio de modelos · predicción del caudal
_14/12/2026, 1:52:27 p. m._

- Contexto: M5; tormenta 55 mm; humedad inicial 37 %; capacidad 60 mm; k 0.35; tránsito 0.4
- Predicción: pico 2.8 mm/d el día 5; volumen 8.1 mm
- Resultado: pico 1.0 mm/d el día 26; volumen 3.0 mm; r = 0.07
- Explicación: En esta predicción fallé bastante en la forma y el volumen (error de volumen de +169 %, 8.1 contra 3.0 mm, y r = 0.07) porque seguí dibujando dos picos demasiado altos y puntiagudos (2.8 mm/día) casi sobre los mismos días de lluvia (día 5 y día 25). En cambio, en M5 el agua tiene que pasar por tres tramos de cauce en serie donde cada tramo solo libera el 40 % de su almacenamiento por día; ese tránsito amortigua muchísimo la creciente, aplastando los picos hasta apenas 1.0 mm/día, volviéndolos lomitas muy bajitas y anchas, y retrasándolos varios días después de la lluvia (alrededor del día 7-8 la primera y el día 26 la segunda).

El desfase de -21 días salió porque mi punto más alto quedó en la primera lluvia (día 5), mientras que en la simulación las dos lomitas retrasadas quedaron casi de la misma altura (~1.0 mm/día) y la segunda (día 26) terminó siendo ligeramente más alta que la primera. Además, al haber puesto los picos tan altos y haber dejado la línea base un poquito arriba de cero durante todos los días secos, terminé acumulando mucho más volumen del que realmente salió a la salida de los tres tramos.

## Autoverificación · Sección 3
_14/12/2026, 2:00:30 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Orden de operaciones · predicción
_14/12/2026, 2:05:02 p. m._

- Contexto: S₀ 40 mm; P 30 mm; ETp 4 mm/d; k 0.2
- Predicción: B · descarga primero
- Resultado: B · descarga primero (Q acumulado A 102.5 mm, B 106.7 mm)
- Explicación: Acerté al elegir el orden B (descarga primero), que acumuló 106.7 mm frente a 102.5 mm del orden A. Esto pasa porque, en cada día, al calcular primero la descarga sobre toda el agua disponible antes de evaporar, sale un poquito más de caudal hacia el río y queda menos agua disponible en el depósito para la evapotranspiración.

Como la ET real depende de cuánta agua haya en el almacenamiento (siempre que esté por debajo de Sc = 100 mm), en el orden B se evapora menos agua cada día y toda esa diferencia pasa directo al caudal. Aunque en un solo día el cambio parezca pequeño, al repetirse durante 60 días se acumula un sesgo sistemático de +4.2 mm en el caudal total, lo que demuestra que el orden en que se escriben las ecuaciones sí cambia el balance entre ET y escorrentía.

## Autoverificación · Sección 3A
_14/12/2026, 2:13:14 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Encuentra el error del agente
_14/12/2026, 2:18:26 p. m._

- Contexto: —
- Predicción: —
- Resultado: 7 de 7 errores encontrados al primer intento

## Autoverificación · Sección 3B
_14/12/2026, 2:22:18 p. m._

- Contexto: —
- Predicción: —
- Resultado: 2 de 2 correctas al primer intento

## Tormenta de diseño · pico con condición III
_14/12/2026, 2:24:42 p. m._

- Contexto: IDF K 1200, m 0.2, θ 10, η 0.8; T 25 años; D 6 h; Δt 30 min; CN(II) 75; Tp 3 h; A 100 km²; pico con la condición actual (II) 341.1 m³/s
- Predicción: 511 m³/s
- Resultado: 511.4 m³/s
- Explicación: El valor quedó prácticamente exacto (511 contra 511.4 m³/s), y esa pequeña diferencia de 0.4 fue solo por redondear el resultado. Al pasar de condición normal (II) a húmeda (III), el número de curva sube de 75 a 87.3, lo que significa que el suelo ya está bastante mojado y puede retener mucha menos agua.

Por eso la abstracción inicial cae de 16.9 a 7.4 mm y mucha más lluvia se convierte en precipitación efectiva (sube de 57.3 a 85.7 mm, casi un 50 % más). Al entrar casi un 50 % más de lluvia efectiva al hidrograma triangular, el caudal pico crece en una proporción muy parecida, pasando de 341.1 a 511.4 m³/s.

## Autoverificación · Sección 4
_14/12/2026, 2:29:30 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Calibración manual · predicción del NSE en validación
_14/12/2026, 2:39:07 p. m._

- Contexto: parámetros {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; NSE_A 0.58
- Predicción: 0.45
- Resultado: -0.31
- Explicación: Esperaba una caída moderada en validación (0.45 frente a 0.58 en calibración), pero el desempeño se desplomó hasta NSE = -0.31 y KGE = -0.01, lo que demuestra que un ajuste aceptable en un año no garantiza que los parámetros sirvan cuando cambia el régimen climático.

El problema principal se ve en el PBIAS, que saltó de +13.7 % en 2001 hasta +72.6 % en 2002: el modelo terminó simulando casi un 73 % más de agua de la que realmente pasó por el río. Como los parámetros ya tendían a evaporar muy poco (LP = 0.70) y a generar demasiado caudal desde 2001, al llegar un año más seco y con otra respuesta de humedad como 2002 el suelo retuvo y evaporó mucho menos de lo real, disparando la sobreestimación del volumen y hundiendo tanto el NSE como el KGE.

## Calibración manual de M2 · resumen
_14/12/2026, 2:43:35 p. m._

- Contexto: parámetros actuales {"FC":250,"beta":2,"LP":0.7,"PERC":2,"k1":0.3,"k2":0.05}; 200 conjuntos guardados
- Predicción: —
- Resultado: NSE_A actual 0.58, NSE_B -0.31; mejor NSE_A 0.70; 4 conjuntos aceptables con δ = 0.05; ajustes después de ver B: 0

## Autoverificación · Sección 5
_14/12/2026, 2:45:14 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

## Triángulo textural · predicción de AWC
_14/12/2026, 2:48:00 p. m._

- Contexto: —
- Predicción: Franco limoso
- Resultado: Franco limoso (AWC: arena 1, franco limoso 136, arcilla 76 mm/m. La arcilla retiene mucha agua, pero gran parte a succiones mayores que el punto de marchitez. Con los parámetros medios de la clase arena, el suelo drena casi por completo antes de 330 cm: por eso en suelos arenosos la capacidad de campo suele definirse a succiones menores (100 cm o menos).)
- Explicación: Acerté al elegir franco limoso (136 mm/m frente a 76 mm/m en arcilla y apenas 1 mm/m en arena). Esto ocurre porque el agua disponible depende de la diferencia entre lo que el suelo retiene a capacidad de campo y lo que queda atrapado en el punto de marchitez, no solo de cuánta agua total le cabe.

La arena tiene poros muy grandes y deja drenar casi toda el agua antes de llegar a 330 cm de succión, así que no retiene casi nada disponible. La arcilla retiene mucha agua en total, pero en poros tan pequeños que gran parte queda pegada con demasiada fuerza y las plantas no la pueden sacar (punto de marchitez muy alto). En cambio, el franco limoso tiene un equilibrio de poros medianos que retiene bastante agua útil sin retenerla con tanta tensión, maximizando el agua disponible.

## Autoverificación · Sección 6
_14/12/2026, 2:50:14 p. m._

- Contexto: —
- Predicción: —
- Resultado: 3 de 3 correctas al primer intento

