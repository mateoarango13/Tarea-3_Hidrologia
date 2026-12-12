# Hipótesis antes de calibrar · V1–V4, M2 con KGE y calentamiento (Persona C · Tomás Gómez)

> **PLANTILLA para llenar a mano.**
> - La IA solo dejó el contexto (datos observados, todavía sin ningún resultado de modelos) y las
>   preguntas. Las predicciones y su porqué las escribe Tomás con sus palabras: las hipótesis las
>   hace el equipo (§3B.1).
> - Se suben en un commit **ANTES** de `python codigo/correr_calibraciones.py`. El script se niega
>   a correr mientras este archivo siga llamándose «…_PLANTILLA», y también si `hipotesis/` o
>   `parametros/` tienen cambios sin commit.
> - Después de calibrar, el informe compara cada predicción con el resultado (§3B.2). Una
>   predicción equivocada y bien analizada vale más que una explicación hecha después.
> - Cuando esté llena, quite «_PLANTILLA» del nombre del archivo.

**Escrita por:** __________ **Fecha:** __________ **Revisada por (10 min, sin ver resultados):** __________

---

## Contexto: datos observados, no resultados de modelos

| Dato | Bloque A (1981/82–1999/00) | Bloque B (2000/01–2019/20) | Archivo |
|---|---|---|---|
| P media (CR2MET v2.5) | 1134 mm/año | 950 mm/año | `resultados/protocolo/experimentos_resumen.csv` |
| q media observada | 2.12 mm/d | 1.83 mm/d | ídem |
| Coeficiente de escorrentía q/P | 0.70 | 0.71 | `resultados/firmas/firmas_observadas.csv` |
| Q5 · Q50 · Q95 (excedencia) | 5.29 · 1.59 · 0.74 mm/d | 4.86 · 1.37 · 0.68 mm/d | ídem |
| Índice de flujo base (Ladson) | 0.78 | 0.79 | ídem |
| Máximo diario anual medio | 7.2 mm/d | 5.3 mm/d | ídem |
| Años secos / medios / húmedos (de 13 cada uno) | 4 / 8 / 7 | 9 / 5 / 6 | `resultados/protocolo/constantes.json` |

- **Régimen nival.** La P cae en mayo–agosto y el caudal máximo llega en diciembre–enero, por el
  deshielo. El 71 % de la P cae como nieve (CAMELS-CL). La ETo es máxima en verano: va desfasada
  de la P (`figuras/firmas/ciclo_mensual_observado.png`).
- **Recesiones de invierno** (abril–septiembre): k_r ≈ 0.982/d y τ ≈ 56 d. En la temporada de
  deshielo, τ ≈ 28 d, pero esa recesión mezcla deshielo y almacenamiento
  (`figuras/firmas/recesiones_observadas.png`).
- **Coeficiente de escorrentía** ≈ 0.70 con CR2MET v2.5 (0.90 con v2.0). En A ∪ B, P ≈ 1040,
  q ≈ 720 y P − q ≈ 320 mm/año, con ETo ≈ 895 mm/año. Los productos de ET dan 280–325 mm/año
  (Tarea 2).
- **Fuera de los modelos:** el embalse El Yeso, los derechos consuntivos (≈ 20 % del caudal medio)
  y los glaciares (8 % del área).
- **Megasequía (2010–):** 9 de los 13 años secos están en B.

## Calentamiento (decisión, no predicción)

> La prueba de suficiencia con estados contrastantes ya se corrió el 12-dic, antes de esta hipótesis
> (`resultados/calentamiento/`). Por eso aquí no va una predicción sino la **decisión** tomada con esa
> evidencia y su justificación. Decirlo así es más honesto que «predecir» algo ya visto (§3B.2).

¿Cuántos ciclos previos se usan (`ciclos_previos` en `parametros/protocolo.yaml`) y por qué? ¿Qué
almacenamiento es el que tarda en «olvidar» su estado inicial, y por qué ese y no L?

**Decisión:**

**Por qué (mecanismo):**

## V1 · calibración en A, validación en B (M1, M2, M4a, M4b)

1. ¿El NSE en B será mayor, igual o menor que en A? ¿Por qué, si B es más seco y tiene menos
   varianza de caudal?
2. ¿Qué signo esperas para el PBIAS en B? ¿Qué almacenamiento o flujo del modelo produciría ese sesgo?
3. ¿Qué modelo validará mejor en B? Considera que M1 no tiene nieve y M2 sí.
4. ¿Qué esperas de M4a frente a M2, con la misma lluvia total pero repartida por altura? ¿Y de
   M4b frente a M4a?
5. ¿Qué parámetro crees que el caudal dejará peor restringido?

**Mis predicciones:**

**Por qué (mecanismo):**

## V2 · calibración en B, validación en A (M2)

¿Será simétrico respecto de V1? ¿Qué parámetros esperas que cambien al calibrar en el periodo seco,
y en qué dirección (FC, β, LP, k₂, nieve)?

**Mi predicción:**

**Por qué:**

## V3 · años húmedos → años secos, y V4 · años secos → años húmedos (M2)

1. En V3, ¿el modelo sobreestimará o subestimará el caudal de los años secos? ¿Por qué? Piensa
   qué aprende el modelo sobre la ET real y el coeficiente de escorrentía en años húmedos.
2. En V4, ¿qué pasará con los picos de los años húmedos?
3. ¿Cuál de las dos transferencias será más difícil y por qué? (Klemeš, 1986)

**Mis predicciones:**

**Por qué:**

## M2 con KGE frente a M2 con NSE (ambos calibrados en A y evaluados en B)

¿En qué se diferenciarán los parámetros y los hidrogramas? Piensa en la variabilidad (α), el sesgo
(β) y los caudales bajos (NSE log). ¿Qué criterio favorecerá los picos y cuál el volumen?

**Mi predicción:**

**Por qué:**
