# Hipótesis antes del análisis profundo de los almacenamientos de M4b (§6.0) · Persona B (Bryan Salazar)

**Escrita por:** Bryan Salazar **Fecha:** 12-dic-2026

---

## Contexto
- Los episodios (creciente, recesión prolongada, transición seca–húmeda) son los mismos que en el análisis de M2 y se eligen con las reglas fijadas en el script.
- En M4b los estados agregados son láminas equivalentes $\sum (A_i/A)\,S_i$: se suman volúmenes, no láminas.

## Predicciones
1. **Acumulación y fusión de nieve por unidad:** La acumulación nival se concentrará progresivamente con la altura: **U1** apenas acumulará nieve transitoria; **U2 y U3** acumularán en invierno y se fundirán completamente en primavera (septiembre–noviembre); **U4** sostendrá el gran pico de deshielo de diciembre–enero; y **U5 (> 4000 m)** será la unidad con mayor SWE acumulado y la única capaz de conservar nieve remanente (o tardar hasta el final del verano en vaciarse, con riesgo incluso de acumulación multianual si $T$ media apenas supera $TT$).
2. **Contraste de $SM/FC$ entre unidades bajas y altas:** Serán **muy distintos** a lo largo del año. En **U1 y U2** (más cálidas, mayor $\text{ET}_p$, menor lluvia), $SM/FC$ subirá en invierno con lluvia líquida y caerá fuertemente durante primavera y verano bajo alta demanda evaporativa (llegando a niveles secos donde $ET < ET_p$). En **U4 y U5** (frías, cubiertas de nieve en invierno y con $\text{ET}_p$ baja), $SM/FC$ permanecerá estancado en invierno (suelo sin entrada líquida mientras $T < TT$) y se saturará bruscamente en verano cuando el deshielo inunde el perfil, manteniéndose mucho más húmedo durante la estación cálida.
3. **Episodios frente a M2:** M4b (y en general la estructura semidistribuida) explicará mejor la **creciente estival y la transición seca–húmeda**, porque permite que las bandas bajas respondan con lluvia líquida y alta ET mientras las bandas altas generan deshielo escalonado sin diluir la humedad del suelo en un solo tanque agregado. En cambio, la **recesión prolongada** cambiará muy poco respecto a M2, porque todos los reservorios $L_i$ comparten la misma constante lineal $k_2$, de modo que la suma ponderada de reservorios lineales con igual $k_2$ decae exactamente a la misma tasa exponencial que un único reservorio $L$.
4. **Orden de recuperación en la transición seca–húmeda:** El orden agregado seguirá siendo $\text{SWE} \to \text{SM} \to U \to L$, pero a nivel de unidades habrá un **desfase altitudinal claro**: U1–U2 recuperarán primero $SM$ y generarán pulsos tempranos en invierno, mientras U3–U5 primero recargarán SWE en invierno y solo recuperarán $SM$, $U$ y $L$ meses después durante la fusión primaveral.

## Por qué
El gradiente térmico andino desacopla temporalmente la humedad del suelo entre las bandas bajas (régimen pluvial–evaporativo) y las altas (régimen nival–energético). Sin embargo, debido a la linealidad de la descarga del reservorio lento $L$ con un $k_2$ compartido entre las cinco unidades, la discretización espacial modifica la generación de recarga y la ET, pero no altera la escala temporal de la recesión profunda.
