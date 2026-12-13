# Hipótesis antes de la comparación M2–M4a–M4b (§3.4 y §6.4) · Persona B (Bryan Salazar)

**Escrita por:** Bryan Salazar **Fecha:** 12-dic-2026

---

## Contexto (datos, no resultados)
- Cinco unidades de elevación (U1 < 2000 m … U5 > 4000 m) con pesos de área 0.11, 0.29, 0.24, 0.20 y 0.17. Cada unidad tiene su propia serie diaria de $P$, $T$ y $\text{ET}_p$.
- M4a: nieve y HBV por unidad con parámetros comunes. M4b: además $FC_i = \lambda \cdot AWC_i$, con AWC de 0–1 m casi uniforme entre unidades (266 a 288 mm; todas franco arenosas en superficie).
- Casos evaluados: M2 recalibrado, M4a recalibrado, M4a con los parámetros de M2 sin reajustar, M4b recalibrado y M4a homogéneo con $FC = \sum w_i \lambda AWC_i$ y los parámetros de M4b.

## Predicciones
1. **M4a frente a M2 en validación:** M4a superará a M2 en validación de forma **ligera a moderada** (mejora de ~0.02 a 0.08 en NSE), sobre todo en la **fecha del pico de deshielo**, la **forma de la recesión de primavera–verano** y los **caudales de transición** (primavera temprana y otoño). La ganancia no será gigantesca porque M2 ya cuenta con rutina de nieve distribuida por bandas altitudinales, de modo que la diferencia principal entre M2 y M4a reside en repartir el balance de suelo ($SM$, ET y recarga) y $U, L$ por elevación.
2. **M4a con los parámetros de M2 sin reajustar:** Esperamos un desempeño **ligeramente inferior o similar** al de M2 (posible aumento del sesgo en volumen o leve caída en NSE). Aunque M4a tiene mayor detalle físico en la distribución espacial de la humedad del suelo y de $\text{ET}_p$, la función de recarga $P(SM/FC)^\beta$ y el umbral de ET son **no lineales**: evaluar una función no lineal sobre cinco unidades separadas y luego promediar no equivale a evaluarla sobre el promedio espacial (desigualdad de Jensen). Además, los parámetros de M2 estaban compensados para la agregación espacial.
3. **M4b frente a M4a homogéneo:** M4b será **prácticamente idéntico** a M4a homogéneo (diferencias de NSE < 0.01 y métricas casi superpuestas). Como $AWC_i$ apenas varía entre 266.3 mm (U1) y 288.1 mm (U5) —una dispersión relativa menor al 8 %—, escalar $FC_i = \lambda \cdot AWC_i$ produce capacidades de suelo casi iguales al promedio ponderado. Solo si los datos de suelos hubieran mostrado un contraste fuerte (por ejemplo, suelos profundos en valles frente a roca somera en alta cordillera), M4b se separaría de M4a homogéneo.
4. **Aporte por unidad:** Las unidades **medias-altas (U3 y U4, y U2 por su gran peso de área de 0.29)** aportarán la mayor fracción del volumen anual de caudal por combinar mayor precipitación orográfica y menor ET real (temperaturas bajas), superando su proporción de área; en verano (diciembre–febrero), **U4 y U5** dominarán el aporte por el deshielo tardío, mientras **U1** (11 % del área, más seca y con mayor ETp) aportará la fracción menor.

## Por qué
Separar los experimentos (M2 → M4a transferido → M4a recalibrado → M4b → M4a homogéneo equivalente) aísla tres efectos distintos: la no linealidad espacial del forzamiento, la recalibración de parámetros y la heterogeneidad edáfica. Dado que en la cuenca del Maipo el gradiente altitudinal de precipitación y temperatura es mucho más fuerte que el contraste textural captado por HiHydroSoil, el forzamiento espacial debería explicar casi toda la diferencia frente a M2, mientras la información de suelos aportará un efecto mínimo al desempeño del caudal agregado.
