# Paso a paso de lo que falta · Tarea 3 · G02 (12 y 13 de diciembre)

Entrega: **domingo 13-dic, 11:59 p. m.**, en Google Classroom. Plan del equipo: congelar el
domingo a las **4 p. m.** y subir antes de las **8 p. m.**

Todo lo que la IA podía hacer sin reemplazar al equipo ya está en la rama `completar-nucleo-t3`
(ver `REVISION_AVANCE_T3.md`, sección 0). Lo que sigue lo hace el equipo, porque el enunciado
(§3B.1 y §3B.2) no permite delegarlo: decisiones, hipótesis, seguimiento manual, interpretación y
conclusiones.

> **Regla de oro (§3B.2):** cada hipótesis va en un commit **antes** de correr su experimento. Los
> scripts lo comprueban: si la hipótesis falta, sigue llamándose `*_PLANTILLA.md` o tiene cambios
> sin commit, el script se detiene y no produce nada.

Los comandos se corren desde la raíz del repositorio con el entorno activado. En Windows sirven
igual con `python`; en macOS, `.venv/bin/python` o `python3`.

---

## Paso 0 · Todos: traer la rama y comprobar el entorno (sábado, lo antes posible)

1. Tomás sube la rama y la fusiona a `main` (o abre el PR y los tres lo revisan).
2. Mateo y Bryan, **antes** de traerla: si tienen código de modelos sin subir, avisen. La rama ya
   trae `modelos.py`, `simular.py`, `balance.py`, etc. Comparen con lo suyo antes de fusionar, para
   no pisarse.
3. Cada uno:
   ```
   git checkout main
   git pull
   pip install -r requirements.txt
   python -m pytest -q codigo/pruebas        # deben pasar las 99 pruebas
   ```
4. Cada uno lee [auditoria/tabla_proceso_ecuacion_codigo.md](auditoria/tabla_proceso_ecuacion_codigo.md) y
   el código de `codigo/modelos.py` (107 líneas). En la sustentación cada uno debe poder explicar y
   modificar una rutina (§3A.5).

---

## Paso 1 · Tomás: decisiones previas a calibrar (bloquean a todos)

### 1a. Calentamiento (§5.1)

Lea [resultados/calentamiento/calentamiento_resumen.csv](resultados/calentamiento/calentamiento_resumen.csv)
y [figuras/calentamiento/calentamiento.png](figuras/calentamiento/calentamiento.png). Lo que muestran:

| Ciclos previos de 1980 | M1 suficiente | M2 / M4a / M4b suficientes | Conjunto «lento» (k₂ = 0.001) |
|---|---|---|---|
| 0 (solo los 15 meses de calentamiento) | 99.4 % | 73 % / 76 % / 72 % | no llega (Δq ≈ 0.29 mm/d) |
| 3 | 100 % | 99.3 % en los tres | no llega (Δq ≈ 0.09 mm/d) |

Criterio: |Δq| < 0.01 mm/d al 31-mar-1981 entre un arranque seco y uno húmedo. Tres ciclos alargan
cada simulación ≈ 7 %. Lo que más explica la insuficiencia es **FC** (correlación de Spearman 0.81
con Δq); k₂ casi no influye (con k₂ ≥ 0.02 sin ciclos solo se llega al 78 %), y acotar FC a la AWC de
0–2 m (≤ 575 mm) solo llega al 89 %. Decida `ciclos_previos` en
[parametros/protocolo.yaml](parametros/protocolo.yaml) (0, 3 u otro valor) y escriba la razón en el
comentario del archivo.

### 1b. Rangos, protocolo y presupuesto

En `parametros/rangos.yaml`, `protocolo.yaml` y `calibracion.yaml`:
1. Justifique físicamente cada rango en el comentario de su línea (§3B.1).
2. Cambie la línea `ESTADO: PROPUESTA…` por `ESTADO: APROBADO por Tomás Gómez, 12-dic-2026`.

### 1c. Hipótesis C1

1. Llene [hipotesis/C1_calibracion_V1-V4_PLANTILLA.md](hipotesis/C1_calibracion_V1-V4_PLANTILLA.md) **con sus palabras**.
2. Renómbrela:
   ```
   git mv hipotesis/C1_calibracion_V1-V4_PLANTILLA.md hipotesis/C1_calibracion_V1-V4.md
   ```

### 1d. Commit y calibraciones

```
git add parametros hipotesis
git commit -m "Aprobar protocolo, rangos y presupuesto; hipótesis C1 antes de calibrar"
git push
python codigo/correr_calibraciones.py              # ≈ 10 minutos: 8 calibraciones + 2 semillas
python auditoria/correr_auditoria.py               # los riesgos 2 y 8 deben pasar a PASA
python codigo/calentamiento.py                     # repite la prueba con las soluciones calibradas
python codigo/experimentos/tabla_calibraciones.py  # tabla final, firmas simuladas, ET simulada
git add parametros/soluciones resultados figuras auditoria
git commit -m "Calibraciones V1–V4 de referencia, auditoría y tabla de calibraciones"
git push
```

Avise en el grupo: «soluciones subidas». Desde ese momento Mateo y Bryan pueden correr lo suyo.

---

## Paso 2 · Mateo (persona A)

Las hipótesis se pueden escribir y subir desde ya. Los experimentos se corren después del aviso de Tomás.

1. Revise [parametros/tormentas_scs.yaml](parametros/tormentas_scs.yaml). La IA propuso la microcuenca de
   la Tarea 2, en San Juan, la misma ciudad de la IDF. La alternativa es la cuenca del laboratorio 8.
   Confirme o cambie el sitio, las tres tormentas y Δt, y cambie `ESTADO: PROPUESTA` por `APROBADO`.
2. Llene A1, A2, A3 y A4 en `hipotesis/` y quite `_PLANTILLA` con `git mv`.
3. Haga commit y push de esas hipótesis y del yaml:
   ```
   git add hipotesis parametros/tormentas_scs.yaml
   git commit -m "Hipótesis A1–A4 y configuración de tormentas"
   git push
   ```
4. Corra los experimentos y haga commit de cada resultado:
   ```
   python codigo/experimentos/transito_nash.py              # A1 · Nash (guarda V1_M2N)
   python codigo/experimentos/comparaciones.py --parte M1_M2  # A2
   python codigo/experimentos/tormentas_scs.py              # A3 · módulo C
   python codigo/experimentos/analisis_profundo.py --modelo M2  # A4 · §6.0
   ```
5. Contraste cada resultado con su hipótesis y escríbalo en el informe.
6. Revise el README (es suyo) y arme el ZIP al final (paso 6).

## Paso 3 · Bryan (persona B)

1. Revise [parametros/parametrizaciones_hbv.yaml](parametros/parametrizaciones_hbv.yaml): P1 es el franco
   arenoso local; P2, una arcilla hipotética. Confirme o cambie FC y PERC, y cambie `ESTADO` a `APROBADO`.
2. Llene B1, B2 y B3 en `hipotesis/` y quite `_PLANTILLA` con `git mv`. La parte de la actividad 2 de
   B3 va **antes** de ver las curvas θ(ψ) y K(θ).
3. Haga commit y push:
   ```
   git add hipotesis parametros/parametrizaciones_hbv.yaml
   git commit -m "Hipótesis B1–B3 y parametrizaciones de la actividad 4"
   git push
   ```
4. Corra:
   ```
   python codigo/suelos.py                                   # ahora incluye las curvas (actividad 2)
   python codigo/experimentos/actividades_suelos.py          # actividades 4 y 6
   python codigo/experimentos/comparaciones.py --parte M2_M4   # B1
   python codigo/experimentos/analisis_profundo.py --modelo M4b  # B2
   ```
5. Coordine la revisión cruzada de la auditoría: en `auditoria/resultados_auditoria.md` cada uno
   revisa riesgos que **no** programó y firma la sección «Revisión del equipo (la escriben las personas, §3B.1)».
   Cuando ya no quede ningún «______», el script conserva esa sección aunque se vuelva a correr.

## Paso 4 · Tomás: sensibilidad y equifinalidad

1. Llene C2, quite `_PLANTILLA`, y haga commit y push.
2. Corra:
   ```
   python codigo/experimentos/sensibilidad.py     # ≈ 10 s
   python codigo/experimentos/equifinalidad.py    # 5000 conjuntos, ≈ 1 minuto
   ```
3. Haga commit de los resultados.
4. Cuando Mateo haya corrido Nash (crea `V1_M2N`), vuelva a correr
   `python codigo/experimentos/tabla_calibraciones.py` para que la tabla final incluya M2N.

Para revisar que todo corrió: `python codigo/correr_todo.py` corre lo que ya tiene hipótesis y
muestra un resumen con OK, PENDIENTE o ERROR por paso.

---

## Paso 5 · Todos: lo que es manual por definición

| Tarea (§) | Quién | Cómo |
|---|---|---|
| Seguimiento manual de dos días de HBV (§3A.5) | Los tres, repartido | Después de calibrar: `python auditoria/seguimiento_hbv.py` regenera la hoja con V1_M2. Llenen a mano (calculadora) `auditoria/seguimiento_hbv/a_mano.csv` y comprueben con `python auditoria/seguimiento_hbv.py --verificar`. Con los parámetros ilustrativos la regla eligió el 5 y el 6 de mayo de 1981 (nevada en U4–U5, fusión en U3 y luego un día seco); con V1_M2 los días pueden cambiar. |
| Revisar la tabla proceso–ecuación–código y escribir «un error que corregimos» (§3A.5) | Los tres | Al final de `auditoria/tabla_proceso_ecuacion_codigo.md` |
| Dos ejemplos de diálogo socrático con un LLM (§3A.6) | Uno por persona como mínimo | Preguntas sucesivas que cuestionen una hipótesis propia; se resumen en la sección 5 del informe |
| Cuaderno de predicciones (anexo) | Cada uno el suyo | Exportarlo desde la página de la tarea y guardarlo en `informe/` |
| Registro de IA (§3B.4) | Mateo y Bryan | `ia/registro_arango.md` e `ia/registro_salazar.md`, con el mismo formato que `ia/registro_gomez.md` |
| Confirmar el registro de IA de Tomás | Tomás | Casillas de la sección 7 de `ia/registro_gomez.md` |
| Aviso al profesor del cambio a 3 integrantes y de los módulos B y C | Quien coordine | Correo, si no se ha hecho |

## Paso 6 · Informe, presentación y ZIP (domingo)

1. Informe: [informe/informe.tex](informe/informe.tex) ya trae datos, modelos, protocolo, pruebas y la tabla
   de balance. Reemplacen cada recuadro «PENDIENTE (equipo)» por sus resultados, el contraste con
   cada hipótesis y la interpretación. Máximo 35 páginas sin anexos. Para compilar, desde `informe/`:
   ```
   latexmk -pdf informe.tex
   latexmk -pdf presentacion.tex
   ```
   También se puede subir la carpeta a Overleaf con `figuras/` al lado.
2. Copien los PDF con el nombre de entrega:
   ```
   cp informe/informe.pdf informe/T3_202602_G02_informe.pdf
   cp informe/presentacion.pdf informe/T3_202602_G02_presentacion.pdf
   ```
3. **4 p. m., congelado:** commit y push de todo. Luego:
   ```
   python codigo/armar_zip.py
   ```
   Exige el árbol limpio, arma `T3_202602_G02_Arango_Gomez_Salazar.zip` en la carpeta de arriba del
   repositorio (con `.git` completo), lo descomprime en otra carpeta y corre las pruebas allí.
4. Suban el ZIP a Classroom antes de las 8 p. m.

## Cronograma sugerido

| Cuándo | Tomás | Mateo | Bryan |
|---|---|---|---|
| Sáb mañana | Paso 0; decisiones 1a–1c | Paso 0; leer el código; hipótesis A1–A4 | Paso 0; leer el código; hipótesis B1–B3 |
| Sáb mediodía | 1d: calibraciones, auditoría y tabla (≈ 30 min) | Commit de A1–A4 y del yaml de tormentas | Commit de B1–B3 y del yaml de parametrizaciones |
| Sáb tarde | C2, sensibilidad y equifinalidad | Experimentos A1–A4 | Experimentos B1–B3 y suelos |
| Sáb noche | Seguimiento manual (día 1) | Seguimiento manual (día 2) | Revisión cruzada de la auditoría |
| Dom hasta 4 p. m. | Integrar el informe; sus secciones | Sus secciones; README | Sus secciones; registro de IA |
| Dom 4–8 p. m. | Congelar, ZIP, prueba desde cero y subir | Presentación | Revisión final |
