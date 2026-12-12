# Hipótesis antes del tránsito de Nash (§4.1) · Persona A (Mateo Arango)

> **PLANTILLA para llenar a mano.** Se escribe con M2 ya calibrado (V1) y **antes** de correr
> `codigo/experimentos/transito_nash.py`. Va en un commit anterior al de esos resultados (§3B.2).
> La IA dejó solo las preguntas y el contexto. Cuando esté llena, quite «_PLANTILLA» del nombre.

**Escrita por:** __________ **Fecha:** __________ **HBV fijo (archivo):** `parametros/soluciones/V1_M2_s2026.json`

---

## Contexto (datos, no resultados)
- Cuenca de 4839 km², dominada por nieve (fracción de nieve 0.71) y con BFI observado alto (0.81).
- Solo se transita la descarga rápida q_r: q = Nash(q_r) + q_b. Los pesos son integrales del
  hidrograma gamma por día; el almacenamiento en tránsito entra en el balance.
- El script estima n y k de dos maneras: con eventos aislados de lluvia (mayo–septiembre) y
  calibrando n y k en el bloque A con HBV fijo. Rangos: n en [1, 10] y k en [0.1, 10] d.

## Preguntas
1. ¿Qué tiempo al pico tp = (n − 1)k y tiempo medio tm = n·k esperas para esta cuenca a escala
   diaria (horas, 1 día, varios días)? ¿Por qué?
2. ¿Mejorará el NSE del bloque B al agregar el tránsito? ¿Mucho, poco o nada? ¿Y el KGE?
3. ¿Qué firmas cambiarán más: picos, tiempo al pico de las crecientes, recesiones o caudales bajos?
4. ¿Coincidirán n y k estimados con eventos con los calibrados? Si no, ¿cuál te parece más creíble?
5. En una cuenca donde casi todo el caudal es lento (BFI 0.81) y de deshielo, ¿cuánto debería
   importar transitar solo q_r?

**Mis predicciones:**

**Por qué:**
