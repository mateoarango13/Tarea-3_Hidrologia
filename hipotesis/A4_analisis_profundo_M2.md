# Hipótesis antes del análisis profundo de los almacenamientos de M2 (§6.0) · Persona A (Mateo Arango)

**Escrita por:** Mateo Arango **Fecha:** 12-dic-2026

---

## Contexto (reglas fijadas antes de ver resultados, en el script)
- Creciente: día de mayor $q$ observado del bloque B; ventana de 20 días antes a 40 después.
- Recesión prolongada: la racha más larga de B en que la media móvil de 7 días del $q$ observado baja todos los días.
- Transición seca–húmeda: primer par de años hidrológicos consecutivos de B clasificados seco → húmedo; ventana del año calendario en que empieza el año húmedo.
- Tiempos de vaciado $\tau = -1/\ln(1 - k)$ para $U$ ($k_1$) y $L$ ($k_2$).

## Predicciones
1. **Creciente máxima del bloque B:** Como las mayores crecidas anuales del Maipo ocurren casi siempre en primavera–verano (diciembre–enero) o en tormentas cálidas con isoterma cero alta, esperamos que la creciente sea impulsada principalmente por **fusión intensa de nieve** (eventualmente reforzada por lluvia sobre manto húmedo en bandas bajas). El almacenamiento que se vaciará primero será **SWE**, entregando entrada líquida al suelo **SM** (que se llenará rápidamente hacia $FC$ aumentando la fracción $(SM/FC)^\beta$); el depósito de respuesta que ascenderá y caerá más rápido será **U** (controlando el pico a través de $q_r$), mientras **L** subirá de forma más suave y rezagada alimentado por la percolación $D$.
2. **Recesión prolongada:** En un periodo prolongado sin entradas (final del verano–otoño o invierno frío sin fusión), el caudal será sostenido casi exclusivamente por el reservorio lento **L** ($q_b$), ya que $U$ se vaciará en días o pocas semanas y $SM$ no descarga directamente al río. Esperamos un tiempo característico $\tau_L$ de **semanas a ~2 meses** (del orden de 30 a 80 días, coherente con la recesión invernal observada de $\tau \approx 50\text{–}56\text{ d}$).
3. **Transición seca–húmeda:** Al llegar el invierno del año húmedo, el orden de recuperación será: primero **SWE** (acumulación invernal en mayo–agosto en las bandas medias y altas), simultáneamente **SM** en las bandas más bajas por lluvia líquida; luego, al iniciar el deshielo en primavera (octubre–noviembre), **SM** se satura a nivel de cuenca, crece la recarga $R$ y se recuperan **U** y finalmente **L**. Por este desfase nival, el caudal tardará entre **3 y 5 meses** desde el inicio de las lluvias invernales en reflejar plenamente el año húmedo.
4. **Volúmenes y $\Delta S$ por episodio:** En los tres episodios el cambio de almacenamiento $\Delta S$ será **muy grande frente a las entradas del episodio**: en la creciente y en la recesión la cuenca descargará agua almacenada previamente (en SWE y L, por lo que $\Delta S < 0$ dominará el balance), mientras que en la ventana de transición seca–húmeda la acumulación de SWE y recarga de SM/L producirá un $\Delta S > 0$ sustancial.
5. **Señales de compensación de errores de forzante:** Sospecharíamos compensación si: (a) **SWE** se acumula indefinidamente año tras año sin derretirse («torres de nieve» en U5 por temperatura fría o $CFMAX$ bajo), (b) **SM** permanece pegado cerca de 0 o de $FC$ casi todo el año anulando la no linealidad de recarga o la ET real, o (c) **L** muestra tendencias crecientes/decrecientes sostenidas o $q_b$ representa casi el 100 % de las crecidas por una $k_2$ demasiado alta.

## Por qué
En HBV con módulo nival, el agua sigue una cadena estricta de conservación de masa: $\text{SWE} \to \text{SM} \to U \to L$. Cada eslabón filtra y desfasa la señal: SWE introduce el retardo térmico estacional (meses), SM impone el filtro no lineal de humedad y las pérdidas por ET, $U$ genera la respuesta de crecida (días) y $L$ provee la memoria de estiaje (semanas–meses). Evaluar los balances por compartimento permite comprobar si el modelo acierta el caudal por el mecanismo físico correcto o mediante compensaciones artificiales.
