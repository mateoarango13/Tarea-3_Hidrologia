# Hipótesis antes de calibrar · V1–V4, M2 con KGE y calentamiento (Persona C · Tomás Gómez)

**Escrita por:** Tomás Gómez **Fecha:** 12-dic-2026 **Revisada por (sin ver resultados):** Mateo Arango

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

- **Régimen nival.** La P cae en mayo–agosto y el caudal máximo llega en diciembre–enero, por el deshielo. El 71 % de la P cae como nieve (CAMELS-CL). La ETo es máxima en verano y va desfasada de la P.
- **Recesiones de invierno** (abril–septiembre): $k_r \approx 0.982/\text{d}$ y $\tau \approx 56\text{ d}$. En la temporada de deshielo, $\tau \approx 28\text{ d}$, mezclando deshielo y almacenamiento.
- **Balance:** en A $\cup$ B, $P \approx 1026\text{ mm/año}$, $q \approx 713\text{ mm/año}$ y $P - q \approx 312\text{ mm/año}$, frente a $\text{ETo} \approx 896\text{ mm/año}$ y productos de ET real entre 279 y 330 mm/año.
- **Fuera de los modelos:** el embalse El Yeso, los derechos consuntivos ($\approx 20\%$ del caudal medio) y los glaciares ($\approx 7.2\%$ del área).
- **Megasequía (2010–):** 9 de los 13 años secos caen en el bloque B.

## Calentamiento (decisión, no predicción)

**Decisión:** Se fija `ciclos_previos: 3` en `parametros/protocolo.yaml` (tres repeticiones del año 1980 antes de los 15 meses de calentamiento 1980-01-01 a 1981-03-31). Además, tras calibrar, se re-ejecutará `codigo/calentamiento.py` específicamente sobre los conjuntos calibrados para confirmar $|\Delta q| < 0.01\text{ mm/d}$ al 31-mar-1981.

**Por qué (mecanismo):** En `resultados/calentamiento/calentamiento_resumen.csv`, sin ciclos previos (0 ciclos), entre 24 % y 28 % del espacio de parámetros de M2, M4a y M4b no alcanza el criterio de convergencia ($p_{95}$ de $|\Delta q|$ entre 0.11 y 0.15 mm/d), mientras que con 3 ciclos la convergencia sube a 99.3 % en los tres modelos ($p_{95} < 10^{-4}\text{ mm/d}$) y 100 % en M1, con un incremento de tiempo de cómputo de apenas ~7 %. El almacenamiento que más tarda en olvidar su condición inicial es la humedad del suelo **SM** (correlación de Spearman de 0.81 entre FC y $\Delta q$), y no el reservorio lento L (salvo en el borde extremo $k_2 = 0.001$). Esto ocurre porque, cuando FC es grande, la diferencia inicial entre arrancar seco y saturado equivale a cientos de milímetros de déficit de suelo que en un clima semiárido-nival solo se llenan durante un único pulso anual de deshielo/lluvia y además compiten con la ET veraniega; en cambio, para valores realistas de $k_2 \approx 0.015\text{–}0.03\text{ d}^{-1}$ ($\tau \approx 33\text{–}66\text{ d}$), L disipa su perturbación en pocos meses.

## V1 · calibración en A, validación en B (M1, M2, M4a, M4b)

**Mis predicciones:**
1. **NSE en B frente a A:** En los modelos con nieve (M2, M4a, M4b), el NSE en B será **menor** que en A (una caída moderada de aproximadamente 0.05 a 0.15 puntos), aunque seguirá siendo aceptable (probablemente entre 0.55 y 0.75 en M2/M4). En M1, el NSE será muy bajo o cercano a cero en ambos bloques (y aún más pobre en B).
2. **Signo del PBIAS en B:** Esperamos un **PBIAS ligeramente negativo** (subestimación del caudal en B, del orden de −5 % a −12 %) en los modelos HBV, especialmente durante la megasequía (2010–2019).
3. **Mejor modelo en validación:** M2, M4a y M4b superarán ampliamente a M1. Entre las configuraciones HBV, **M4a** validará ligeramente mejor que M2 (ganancia moderada de ~0.02–0.08 en NSE) por representar gradientes de lluvia, temperatura y ETp por elevación; **M4b** será prácticamente indistinguible de M4a (diferencias < 0.01–0.02 en NSE).
4. **M4a frente a M2 y M4b frente a M4a:** Al repartir P, T y ETp en cinco bandas, M4a separará mejor las zonas bajas lluviosas (U1–U2) de las zonas altas nivales donde la nieve se acumula y se funde de forma escalonada (U3–U5), suavizando y temporizando mejor el deshielo. M4b apenas cambiará respecto a M4a porque las AWC de 0–1 m son casi uniformes entre unidades (266 a 288 mm, menos de 8 % de variación).
5. **Parámetros peor restringidos:** `PERC` y `k1` (parcialmente compensados entre sí y enmascarados por el dominio del flujo base), así como la pareja `FC`–`LP` (compensación para producir la misma ET real) y `beta`.

**Por qué (mecanismo):**
- **Caída de NSE y PBIAS negativo en B:** B recibe 16 % menos precipitación que A (950 frente a 1134 mm/año) y concentra 9 de los 13 años secos (megasequía), lo que reduce la varianza del caudal observado (denominador de NSE) y penaliza cualquier error residual. Además, en los datos observados el coeficiente de escorrentía $q/P$ **aumenta** ligeramente de A (0.696) a B (0.708). En un modelo conceptual sin glaciares ni almacenamiento subterráneo multianual profundo, una disminución de P hace que la fracción evapotranspirada ($ET/P$) crezca y la escorrentía simulada caiga más que proporcionalmente ($q/P$ baja). Como en la realidad los glaciares (~7.2 % de la cuenca) compensan parcialmente la sequía con mayor ablación estival y el embalse El Yeso regula descargas, el modelo calibrado en el bloque más húmedo A tenderá a subestimar el caudal de B (PBIAS negativo).
- **Ventaja de HBV sobre M1:** Con 71 % de la precipitación cayendo como nieve en mayo–agosto y el pico de caudal en diciembre–enero, M1 carece de mecanismo de retardo estacional y no puede desfasar 5–6 meses la lluvia del caudal sin destruir la amplitud del ciclo anual.

## V2 · calibración en B, validación en A (M2)

**Mi predicción:** V2 **no será simétrico** respecto de V1. Al calibrar en el periodo más seco B, el modelo ajustará parámetros que reduzcan la pérdida por evapotranspiración y aumenten la fracción de agua que llega al caudal: esperamos menor **FC** y/o mayor **LP** (o menor $\beta$) para generar más recarga y menos ET, y posiblemente un **CFMAX** distinto (o un **TT** ligeramente más bajo) para compensar el aporte glaciar no modelado durante los veranos secos. Al validar esos parámetros en el periodo más húmedo A, esperamos un **PBIAS positivo** (sobreestimación del caudal en A, ~+5 % a +12 %) y una caída moderada de NSE o un NSE similar al de V1 en B.

**Por qué:** Si en B el caudal observado mantiene un $q/P = 0.708$ pese a la menor lluvia (por el subsidio glaciar en veranos secos), el optimizador sobre B forzará a HBV a producir mayor rendimiento hídrico por unidad de lluvia (restringiendo ET real mediante mayor LP o menor FC, o acelerando la descarga). Cuando esos parámetros «eficientes en escorrentía» se trasladan al bloque húmedo A, donde los glaciares pierden menos masa relativa y la lluvia es 19 % mayor, el modelo convertirá demasiada precipitación en caudal (PBIAS > 0).

## V3 · años húmedos → años secos, y V4 · años secos → años húmedos (M2)

**Mis predicciones:**
1. **V3 (calibrar en húmedos, validar en secos):** El modelo **subestimará** el caudal en los años secos (PBIAS claramente negativo, posiblemente entre −10 % y −25 %) y sufrirá una caída fuerte en NSE (y en NSE logarítmico).
2. **V4 (calibrar en secos, validar en húmedos):** El modelo **sobreestimará** el volumen y los picos de los años húmedos (PBIAS positivo, ~+10 % a +20 %), aunque probablemente logre un NSE más estable en validación que V3.
3. **Transferencia más difícil:** **V3 (húmedos → secos)** será la más difícil en términos de desempeño relativo (NSE y PBIAS).

**Por qué:** Los datos de `experimentos_resumen.csv` muestran que en los 13 años húmedos $P = 1493.5\text{ mm/año}$ y $q = 2.735\text{ mm/d}$ ($q/P \approx 0.67$), mientras que en los 13 años secos $P = 646.2\text{ mm/año}$ y $q = 1.276\text{ mm/d}$ ($q/P \approx 0.72$). Es decir, la cuenca real tiene mayor coeficiente de escorrentía en años secos que en húmedos debido al deshielo glaciar, la descarga de almacenamientos profundos y la regulación. Un modelo HBV entrenado en años húmedos (V3) aprende a evaporar una fracción mayor y a exigir umbrales más altos de humedad para generar recarga; al enfrentar años secos con menos de la mitad de precipitación, la no linealidad $(SM/FC)^\beta$ colapsa la recarga y produce una subestimación severa (además la varianza observada en años secos es muy pequeña, lo que amplifica el castigo del NSE, tal como advierte Klemeš, 1986). En V4 ocurre lo inverso: entrenado para exprimir caudal en años secos, en años húmedos genera excedentes y picos excesivos, pero la alta varianza estacional de los años húmedos permite conservar mejor el NSE.

## M2 con KGE frente a M2 con NSE (ambos calibrados en A y evaluados en B)

**Mi predicción:** El modelo calibrado con **KGE** producirá hidrogramas con **mayor amplitud en los picos** (variabilidad $\alpha$ más cercana a 1, frente a la subestimación típica de varianza $\alpha < 1$ cuando se maximiza NSE), un **sesgo volumétrico ($\beta_{\text{KGE}}$) muy cercano a 1** en A y un mejor compromiso en caudales medios y bajos (NSE log ligeramente superior o comparable), a costa de una ligera caída de NSE (0.01 a 0.04) y mayor error cuadrático en algunos picos desfasados. En parámetros, esperamos un **k₁ más alto** y/o un **CFMAX mayor** (o menor FC) bajo KGE para recuperar la desviación estándar de las crecidas de deshielo sin suavizarlas.

**Por qué:** Según Gupta et al. (2009), maximizar NSE equivale analíticamente a favorecer $\alpha = r < 1$: cuando la correlación $r$ no es perfecta (por errores de fase en el deshielo o lluvias convectivas no captadas por CR2MET), NSE reduce la varianza simulada para minimizar el error cuadrático medio, aplanando los picos. KGE penaliza por igual desviaciones en $r$, $\alpha$ y $\beta_{\text{KGE}}$, obligando al optimizador a mantener la variabilidad y el volumen aunque eso introduzca errores puntuales en días con desfase.
