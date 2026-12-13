# Hipótesis antes del tránsito de Nash (§4.1) · Persona A (Mateo Arango)

**Escrita por:** Mateo Arango **Fecha:** 12-dic-2026 **HBV fijo (archivo):** `parametros/soluciones/V1_M2_s2026.json`

---

## Contexto (datos, no resultados)
- Cuenca de 4839 km², dominada por nieve (fracción de nieve 0.71) y con BFI observado alto (0.78–0.81).
- Solo se transita la descarga rápida $q_r$: $q = \text{Nash}(q_r) + q_b$. Los pesos son integrales del hidrograma gamma por día; el almacenamiento en tránsito entra en el balance.
- El script estima $n$ y $k$ de dos maneras: con eventos aislados de lluvia (mayo–septiembre) y calibrando $n$ y $k$ en el bloque A con HBV fijo. Rangos: $n \in [1, 10]$ y $k \in [0.1, 10]\text{ d}$.

## Predicciones
1. **Tiempo al pico $t_p$ y tiempo medio $t_m$:** Esperamos un tiempo al pico corto a escala diaria, del orden de **0.5 a 1.5 días** ($t_p = (n-1)k$), y un tiempo medio $t_m = n \cdot k$ de aproximadamente **1.5 a 3 días**. Aunque la cuenca mide 4839 km², su relieve andino es muy empinado (desnivel de más de 4000 m), por lo que la velocidad de onda en los cauces principales es alta y una crecida líquida llega a El Manzano en menos de 1–2 días.
2. **Cambio en NSE y KGE en el bloque B:** El tránsito producirá una mejora **muy pequeña o prácticamente nula** en NSE (entre −0.01 y +0.02) y en KGE. Si los parámetros de HBV ya absorbieron el retardo a través de $k_1$ y de la rutina de nieve, añadir una cascada de Nash encima puede incluso sobre-amortiguar algunos picos.
3. **Firmas que cambiarán más:** Los **picos máximos anuales diarios** (ligera atenuación) y el **tiempo al pico de crecientes pluviales de invierno**; en contraste, $Q_{95}$, las recesiones invernales y el volumen anual no cambiarán porque $q_b$ no pasa por Nash y el tránsito conserva masa.
4. **Eventos frente a calibración:** Los pares $(n, k)$ estimados a partir de eventos aislados de lluvia y los calibrados en A **no coincidirán exactamente**. El método de eventos debería dar valores más creíbles físicamente del tiempo de concentración hidráulico (respuesta rápida de tormentas líquidas), mientras que la calibración con HBV fijo absorberá errores de fase del deshielo y de la discretización diaria, tendiendo a un $t_p$ muy cercano a cero ($n \approx 1$ o $k$ pequeño) o a compensar redundancia con $U$.
5. **Importancia de transitar solo $q_r$:** En una cuenca con BFI observado de 0.78–0.81 donde el caudal está dominado por el flujo base y por pulsos lentos de deshielo estacional, la fracción $q_r$ representa una porción minoritaria del volumen anual; por ello, el impacto global del tránsito de Nash sobre el hidrograma diario será marginal, concentrado solo en episodios intensos de lluvia invernal o deshielo rápido.

## Por qué
El reservorio superior $U$ de HBV ya funciona como un reservorio lineal de primer orden con tiempo de residencia $\tau_1 = -1/\ln(1 - k_1)$, que al calibrarse sin tránsito absorbe buena parte del retardo y la atenuación del drenaje. Acoplar una cascada adicional de $n$ reservorios lineales en serie con HBV fijo introduce redundancia estructural, y en una cuenca de régimen nival con BFI cercano a 0.80 el error dominante proviene del ciclo de nieve y la forzante meteorológica, no del tránsito diario de la componente rápida.
