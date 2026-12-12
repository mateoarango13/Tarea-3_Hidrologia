# Hipótesis antes de la sensibilidad (§6.2), la equifinalidad (§6.3) y la comparación M1–M2 (§6.4) · Persona C

> **PLANTILLA para llenar a mano.** Se escribe cuando M2 ya esté calibrado (V1), pero **antes** de
> correr los experimentos de sensibilidad y el muestreo de equifinalidad. Va en un commit anterior
> al de esos resultados. La IA dejó solo las preguntas. Cuando esté llena, quite «_PLANTILLA» del
> nombre del archivo.

**Escrita por:** __________ **Fecha:** __________ **Parámetros de M2 usados (archivo):** `parametros/soluciones/V1_M2_s2026.json`

---

## Sensibilidad con M2 calibrado, sin recalibrar (§6.2)

Para cada perturbación, predice la dirección y el orden de magnitud del cambio en q medio, Q5, Q95,
ET real y almacenamiento. Si es posible, di también qué almacenamiento cambia primero.

| Perturbación | q medio | Q5 (alto) | Q95 (bajo) | ET real | Almacenamiento | Por qué |
|---|---|---|---|---|---|---|
| FC −50 % / −25 % / +25 % / +50 % | | | | | | |
| P −20 % / −10 % / +10 % / +20 % | | | | | | |
| ETp −20 % / −10 % / +10 % / +20 % | | | | | | |
| PERC ±50 % | | | | | | |
| k₁ ±50 % (manteniendo k₂ < k₁) | | | | | | |
| k₂ ±50 % (manteniendo k₂ < k₁) | | | | | | |
| SM inicial = 10 / 50 / 90 % de FC (un mismo evento) | | | | | | |

Preguntas guía:
- ¿La elasticidad (Δq/q)/(ΔP/P) será mayor o menor que 1? La Tarea 2 estimó 0.80 (CAMELS-CL),
  1.05 (subperiodos de la T1) y 1.06–1.28 (Budyko–Fu). ¿Por qué un modelo podría dar otra cosa?
- ¿El caudal será más sensible a la P o a la ETp? Piensa en la nieve, en que la ETo es máxima en
  verano y en lo que dice la curva de Budyko de la Tarea 2.
- ¿En qué estación pesará más cada perturbación?

**Mis predicciones (resumen):**

## Equifinalidad (§6.3)

Hipercubo latino de 5000 conjuntos, semilla 2026, aceptables con NSE en A ≥ NSE óptimo − 0.05.

1. ¿Cuántos conjuntos aceptables esperas (menos de 20, decenas o cientos)?
2. ¿Qué parámetros quedarán bien restringidos por el caudal y cuáles ocuparán todo su rango?
3. ¿Qué pares de parámetros esperas correlacionados entre los aceptables y por qué? (por ejemplo,
   FC con LP, o PERC con k₂)
4. En validación, ¿las envolventes serán más anchas para q, para la ET o para la humedad del
   suelo? ¿Qué observación adicional las estrecharía?

**Mis predicciones:**

**Por qué:**

## Comparación M1–M2 (§6.4): ¿qué aporta la complejidad de los procesos?

¿M2 superará a M1 en validación? ¿En qué firmas se notará más la diferencia (ciclo mensual, fecha
de la mitad del caudal, Q95, recesiones)? Recuerda que M1 no tiene nieve.

**Mi predicción:**

**Por qué:**
