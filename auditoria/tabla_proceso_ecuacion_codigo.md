# Tabla proceso–ecuación–código (§3A.5) · Tarea 3 · G02

Relaciona cada proceso físico con su ecuación, la variable del programa, la función que la calcula
y sus unidades. Paso Δt = 1 día; láminas en mm sobre el área que corresponda (cuenca o unidad).
Las ecuaciones son las del enunciado (§3.1, §3.2, §3.4 y §4.1), en el mismo orden de cálculo.

> La redactó la IA a partir del código (12-dic). **Cada integrante debe revisarla contra el
> enunciado y poder explicar y modificar una rutina** (§3A.5). Tachen o corrijan lo que no coincida.

## M1 · reservorio con ET limitada por almacenamiento (§3.1)

Función: `paso_m1(S, P, ETp, par)` en [codigo/modelos.py](../codigo/modelos.py); la llama `_nucleo` en
[codigo/simular.py](../codigo/simular.py) una vez por día.

| Proceso | Ecuación | Variables del programa | Unidades |
|---|---|---|---|
| Agua disponible en el día | W = S(t−1) + P(t) | `W`, `S`, `P` | mm |
| Evapotranspiración real | E = min[W, ETp·min(1, W/Sc)] | `E`, `ETp`, `par["Sc"]` | mm/d; Sc en mm |
| Descarga | q = k·(W − E) | `q`, `par["k"]` | mm/d; k en 1/d |
| Nuevo almacenamiento | S(t) = W − E − q | `S_nuevo` | mm |
| ETp del modelo | ETp = fETp·ETo (FAO-56, Tarea 2) | `ETp_t`, `par["fETp"]` (= 1 si no se calibra) | mm/d |
| Balance | S(t) − S(t−1) = P − E − q | `residuales_diarios` en [codigo/balance.py](../codigo/balance.py) | mm |

## Nieve por banda de elevación (grado-día, §3.2)

Función: `paso_nieve(SWE, P, T, par)` en `codigo/modelos.py`. Se aplica a las 5 unidades a la vez
(arreglos de forma (conjuntos, unidades)), con la P y la T de cada unidad (`F.P_u`, `F.T_u`).

| Proceso | Ecuación | Variables | Unidades |
|---|---|---|---|
| Partición lluvia–nieve | nevada = P si T < TT; si no, 0. lluvia = P − nevada | `nevada`, `lluvia`, `par["TT"]` | mm/d; TT en °C |
| Acumulación | SWE* = SWE(t−1) + nevada | `SWE_star` | mm |
| Fusión | fusión = min[CFMAX·max(T − TT, 0), SWE*] | `fusion`, `par["CFMAX"]` | mm/d; CFMAX en mm/(°C·d) |
| Nuevo manto | SWE(t) = SWE* − fusión | `SWE_nuevo` | mm |
| Entrada líquida al suelo | lluvia + fusión | `entrada_liquida` | mm/d |

## HBV: suelo y respuesta (§3.2)

Función: `paso_hbv(SM, U, L, P, ETp, par)` en `codigo/modelos.py`. Aquí P es la entrada líquida
que sale de la rutina de nieve.

| Proceso | Ecuación | Variables | Unidades |
|---|---|---|---|
| Recarga hacia la respuesta | R = P·(SM/FC)^β | `R`, `par["FC"]`, `par["beta"]` | mm/d; FC en mm; β adimensional |
| Agua en el suelo antes de la ET | W = SM + P − R | `W` | mm |
| Excedente por saturación | X = max(0, W − FC); luego W = min(W, FC) | `X` | mm/d |
| ET real del suelo | E = min[W, ETp·min(1, W/(LP·FC))] | `E`, `par["LP"]` | mm/d; LP adimensional |
| Nueva humedad del suelo | SM(t) = W − E | `SM_nuevo` | mm |
| Reservorio superior antes de descargar | U* = U(t−1) + R + X | `U_star` | mm |
| Percolación | D = min(PERC, U*) | `D`, `par["PERC"]` | mm/d |
| Descarga rápida | q_r = k₁·(U* − D); U(t) = U* − D − q_r | `q_r`, `U_nuevo`, `par["k1"]` | mm/d; k₁ en 1/d |
| Reservorio inferior | L* = L(t−1) + D; q_b = k₂·L*; L(t) = L* − q_b | `L_star`, `q_b`, `L_nuevo`, `par["k2"]` | mm, mm/d; k₂ en 1/d |
| Caudal total | q = q_r + q_b | `q` | mm/d |
| Tiempo de vaciado | τ = −1/ln(1 − k) | `tiempos_de_vaciado.csv` (análisis profundo) | d |

## Cómo se arma cada modelo con esas funciones

| Modelo | Qué hace `_nucleo` (codigo/simular.py) |
|---|---|
| **M2** | Nieve en las 5 bandas; la entrada líquida se pondera por área, P_suelo = Σ wᵢ·entrada_liquidaᵢ (`_ponderar`), y alimenta **un solo** suelo HBV con la ETp de la cuenca. |
| **M2N** | M2 + tránsito de Nash solo de q_r: pesos wⱼ = Γreg(n, (j+1)/k) − Γreg(n, j/k) (`pesos_nash` en [codigo/nash.py](../codigo/nash.py)), q_r transitado = Σ wⱼ·q_r(t−j) (`transitar`, filtro `lfilter`), q = q_r transitado + q_b. El agua «en el cauce» es un almacenamiento más del balance (`almacen_transito`). n adimensional; k en d. |
| **M4a** | Reutiliza **la misma** `paso_nieve` y la misma `paso_hbv`, pero con estados de forma (conjuntos, unidades): cada unidad tiene su SWE, SM, U y L, recibe su P, T y ETp, y todas comparten los parámetros. Caudal de la cuenca q = Σ wᵢ·qᵢ. |
| **M4b** | Igual que M4a, salvo FCᵢ = λ·AWCᵢ, con AWC de 0–1 m de cada unidad (`F.AWC_u`, de [datos/base/suelos_unidades.csv](../datos/base/suelos_unidades.csv)). |
| Ponderación por área | wᵢ = Aᵢ/A (`F.w_u`, normalizado en [codigo/lectura.py](../codigo/lectura.py)). Los estados agregados son láminas equivalentes Σ wᵢ·Sᵢ: se suman volúmenes, no láminas. |
| Calentamiento | Estados iniciales `ESTADOS0` (SM/FC = 0.5, el resto en 0) y, si el protocolo lo pide, `ciclos_previos` repeticiones de 1980 (`estados_tras_ciclos`). Las métricas excluyen 1980-01-01 a 1981-03-31. |

## Balance de masa independiente (§3.6)

[codigo/balance.py](../codigo/balance.py) recalcula, solo con las series guardadas, el residual
ΔS − (entradas − salidas) por día y por compartimento: S (M1); SWE, SM, U y L (agregados y por
unidad en M4); almacenamiento en tránsito (M2N); y el total. Tolerancias: 10⁻⁹ mm por día y
10⁻⁶ mm acumulado. No corrige nada: si el balance no cierra, la prueba falla.

## Entradas y conversiones

| Dato | Ecuación o fuente | Código | Unidades |
|---|---|---|---|
| Caudal en lámina | q = 86.4·Q/A (Q en m³/s, A en km²) | [codigo/lectura.py](../codigo/lectura.py) `leer_caudal`; verificado a mano en el riesgo 9 de la auditoría | mm/d |
| P y T por unidad | CR2MET v2.5 promediado en cada unidad (Tarea 3, `datos/base/unidades_diario.csv`) | `leer_forzamientos` | mm/d, °C |
| ETp | ETo FAO-56 de la Tarea 2 | `leer_forzamientos` | mm/d |
| Días sin caudal | Se dejan como NaN; ninguna métrica los rellena | `leer_caudal`, `codigo/metricas.py` | — |

## Operaciones max/min

Cada `max`, `min`, `np.maximum`, `np.minimum`, `np.where` y `np.clip` del código de los modelos
aparece con su justificación en [auditoria/inventario_recortes.csv](inventario_recortes.csv)
(riesgo 4 de la auditoría). Todas son ecuaciones del enunciado o protecciones de rango que no
cambian la masa; ninguna corrige un balance.

## Verificación con el seguimiento manual

El seguimiento manual coincidió con el código en 90 de 90 valores, así que no es un error corregido.
El error corregido que pide §3A.5 (el volumen del hidrograma unitario triangular) está en la sección 2.5
del informe y en `ia/registro_gomez.md`, ítem 12.

> Durante la revisión del seguimiento manual de dos días del modelo HBV (`M2`, días `1981-05-05` y `1981-05-06` en `auditoria/seguimiento_hbv/hoja.md`) se contrastó el cálculo paso a paso de los estados y flujos por banda y en la cuenca (`SWE_estrella`, `SWE`, `entrada_liquida`, `P_suelo`, `R`, `W_antes_de_X`, `X`, `W`, `E`, `SM`, `U_estrella`, `D`, `q_r`, `U`, `L_estrella`, `q_b`, `L` y `q`) frente al orden secuencial implementado en `codigo/modelos.py`, verificando el cierre de balance diario (`ΔSWE`, `ΔSM`, `ΔU` y `ΔL`) y que las operaciones de acotamiento (`max`/`min`) no alteraran la conservación de masa.

Se completó `auditoria/seguimiento_hbv/a_mano.csv` con los valores calculados a 4 decimales siguiendo el orden exacto de las ecuaciones de `codigo/modelos.py` y se contrastaron los balances de cada compartimento. La verificación se comprobó ejecutando `python auditoria/seguimiento_hbv.py --verificar` desde la raíz del proyecto, confirmando `90 de 90` valores coincidentes dentro de la tolerancia de `0.01 mm` (`faltan 0`), en complemento con la auditoría de balance (`codigo/balance.py` / `auditoria/correr_auditoria.py`) y las pruebas automatizadas en `codigo/pruebas/`.
