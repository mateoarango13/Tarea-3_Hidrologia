# Hipótesis antes del análisis profundo de los almacenamientos de M2 (§6.0) · Persona A (Mateo Arango)

> **PLANTILLA para llenar a mano.** Se escribe con M2 calibrado (V1) y **antes** de correr
> `codigo/experimentos/analisis_profundo.py --modelo M2`. Va en un commit anterior al de esos
> resultados (§3B.2). Cuando esté llena, quite «_PLANTILLA» del nombre.

**Escrita por:** __________ **Fecha:** __________

---

## Contexto (reglas fijadas antes de ver resultados, en el script)
- Creciente: día de mayor q observado del bloque B; ventana de 20 días antes a 40 después.
- Recesión prolongada: la racha más larga de B en que la media móvil de 7 días del q observado baja
  todos los días.
- Transición seca–húmeda: primer par de años hidrológicos consecutivos de B clasificados seco →
  húmedo; ventana del año calendario en que empieza el año húmedo.
- Tiempos de vaciado τ = −1/ln(1 − k) para U (k₁) y L (k₂).

## Preguntas
1. En la creciente, ¿el caudal vendrá sobre todo de lluvia sobre suelo húmedo, de fusión de nieve
   o de ambas? ¿Qué almacenamiento se llena primero y cuál responde más rápido?
2. En la recesión prolongada, ¿qué almacenamiento sostiene el caudal (SWE, SM, U o L)? ¿Qué τ
   esperas para L: días, semanas o meses?
3. En la transición seca–húmeda, ¿en qué orden se recuperan SWE, SM, U y L? ¿Cuántos meses tarda
   el caudal en «notar» el año húmedo?
4. ¿Cuánto del volumen de cada episodio entra o sale de cada compartimento? ¿Esperas que el balance
   por episodio tenga un ΔS grande frente a las entradas?
5. ¿Qué comportamiento de los estados te haría sospechar que la calibración compensa un error de
   la forzante (por ejemplo, P subestimada en alta montaña)?

**Mis predicciones:**

**Por qué:**
