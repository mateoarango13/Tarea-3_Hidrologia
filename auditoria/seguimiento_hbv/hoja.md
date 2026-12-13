# Seguimiento manual de dos días de HBV (M2) · 1981-05-05 (con agua) y 1981-05-06 (seco)

> La llena el EQUIPO a mano (§3A.5). Después: `python auditoria/seguimiento_hbv.py --verificar`.

Parámetros (V1_M2_s2026.json):

| FC | beta | LP | PERC | k1 | k2 | TT | CFMAX |
|---|---|---|---|---|---|---|---|
| 794.06 | 0.500024 | 0.999954 | 4.79879 | 0.0484776 | 0.0204502 | 1.77772 | 3.70877 |

ETp del modelo = fETp·ETo con fETp = 1.0. Pesos de área wᵢ = U1 0.10714, U2 0.29105, U3 0.23734, U4 0.19895, U5 0.16552.

## Estados al final del 1981-05-04 (iniciales del día 1)

| SWE_U1 | SWE_U2 | SWE_U3 | SWE_U4 | SWE_U5 | SM | U | L |
|---|---|---|---|---|---|---|---|
| 0.0000 | 74.1534 | 114.2769 | 124.9854 | 1982.3627 | 339.3399 | 0.0000 | 82.7133 |

## Forzantes

| Día | P_U1 (mm) | P_U2 (mm) | P_U3 (mm) | P_U4 (mm) | P_U5 (mm) | T_U1 (°C) | T_U2 (°C) | T_U3 (°C) | T_U4 (°C) | T_U5 (°C) | ETp cuenca (mm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1981-05-05 | 4.9420 | 9.6115 | 12.5163 | 12.2723 | 10.6609 | 8.5051 | 4.1272 | 1.4344 | -0.1424 | -2.2534 | 0.9220 |
| 1981-05-06 | 0.0000 | 0.0364 | 0.1594 | 0.1958 | 0.1395 | 10.7436 | 6.7832 | 4.2390 | 2.4041 | -0.5570 | 1.2917 |

## Orden de cálculo (el mismo de codigo/modelos.py)

Por banda: nevada = P si T < TT (si no 0); lluvia = P − nevada; SWE* = SWE + nevada;
fusión = min[CFMAX·max(T − TT, 0), SWE*]; SWE = SWE* − fusión; entrada líquida = lluvia + fusión.
Cuenca: P_suelo = Σ wᵢ·entrada líquidaᵢ; R = P_suelo·(SM/FC)^β; W = SM + P_suelo − R; X = max(0, W − FC);
W = min(W, FC); E = min[W, ETp·min(1, W/(LP·FC))]; SM = W − E; U* = U + R + X; D = min(PERC, U*);
q_r = k1·(U* − D); U = U* − D − q_r; L* = L + D; q_b = k2·L*; L = L* − q_b; q = q_r + q_b.

Anoten cada valor en `auditoria/seguimiento_hbv/a_mano.csv` (columnas dia1 y dia2) con 4 decimales.
Comprueben además el balance de cada día: ΔSWE, ΔSM, ΔU y ΔL contra entradas y salidas.
