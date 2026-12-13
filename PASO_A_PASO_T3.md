# Paso a paso de lo que falta · Tarea 3 · G02 · desde el sábado 12-dic en la noche

Entrega: **domingo 13-dic-2026, 11:59 p. m.**, en Classroom. Plan del equipo: congelar a las **4 p. m.**
y subir antes de las **8 p. m.**

**Dónde estamos.**
- Todo lo numérico está hecho y verificado. La auditoría independiente está en
  [REVISION_AVANCE_T3.md](REVISION_AVANCE_T3.md), secciones A a G.
- El informe ya tiene todas las tablas, figuras y anexos, y usa 29 de las 35 páginas (13-dic).
- Falta lo que solo puede hacer el equipo (§3B.1): contrastar cada hipótesis, interpretar, concluir y
  declarar el uso de IA. Además faltan cinco requisitos formales.
- La versión anterior de este archivo (12-dic por la tarde) está en el historial de Git.

**Cómo leerlo.** Cada paso dice quién, qué, dónde y con qué comando. **(equipo)** marca el texto que la
IA no debe escribir. Los comandos se corren desde la raíz del repositorio, con el entorno activado:
- macOS: `source .venv/bin/activate`;
- Windows: `.venv\Scripts\activate`.

Para regenerar los anexos del informe hace falta pandoc; en el Mac de Tomás viene con Anaconda
(`/opt/anaconda3/bin/pandoc`).

---

## Paso 0 · Tomás: revisar y subir las correcciones de esta noche (15 min)

1. Lea las secciones A a E de [REVISION_AVANCE_T3.md](REVISION_AVANCE_T3.md).
2. Compruebe que todo pasa:
   ```bash
   python -m pytest -q codigo/pruebas
   ```
   Deben pasar 101 pruebas.
3. Haga commit con un mensaje que diga qué contiene (ver F2 en la revisión) y súbalo:
   ```bash
   git add -A
   git commit -m "Auditoría independiente: corrige resultados sobrescritos (A4, A2), reproducibilidad de equifinalidad y Nash; informe con tablas y anexos generados"
   git push
   ```
   Después, PR a `main` y fusión.
4. Mateo y Bryan: `git checkout main`, `git pull` y `python -m pytest -q codigo/pruebas`.

## Paso 1 · Decisiones de Tomás (bloquean secciones del informe)

### 1a. Equifinalidad: qué hacer con 0 conjuntos aceptables (§6.3) · **decidido el 13-dic: opción (b)**

**Datos** (`resultados/equifinalidad/aceptables_segun_delta.csv`):
- Con δ = 0.05 no hubo aceptables entre 42 804 conjuntos válidos de 50 000.
- El mejor NSE en A de la muestra fue 0.760; el umbral era 0.769.
- §6.3 dice: «Si no logran 20, amplíen el muestreo o expliquen la limitación».
- §7.1 pide «envolventes de equifinalidad», que sin aceptables no existen.

| Opción | Qué implica |
|---|---|
| (a) Solo explicar la limitación | Sin envolventes ni correlaciones. El texto explica por qué el óptimo es casi único dentro de los rangos y qué significa para la incertidumbre. |
| (b) Explicar la limitación y añadir un análisis complementario con δ = 0.20 | δ = 0.20 es el menor valor de la tabla con al menos 20 conjuntos (37, umbral NSE_A ≥ 0.619). Se declara que se eligió **después** de ver la muestra. El análisis principal no cambia. |

**Decisión de Tomás (13-dic, 8 a. m.): opción (b)**, que incluye la (a). La IA la había recomendado; la
decisión y su justificación son de Tomás (§3B.1), y la justificación va con sus palabras en el recuadro de la 3.6.

**Ya está hecho (13-dic)**:
- La corrida con δ = 0.20 (`resultados/equifinalidad/delta_0.20/`, `figuras/equifinalidad/delta_0.20/`).
- El diagnóstico `codigo/experimentos/perfiles_equifinalidad.py` (`resultados/equifinalidad/perfiles/`,
  `figuras/equifinalidad/perfiles_nse_optimo.png`): mueve cada parámetro por todo su rango con los demás en
  el óptimo, y resume los estados internos de los 37 aceptables.
- En la sección 3.6 del informe: un párrafo factual, la Figura de perfiles, la Tabla de restricción de
  parámetros, la Figura de envolventes, la Tabla de estados internos y la Tabla de contraste de C2.
  Los dos pasos nuevos también están en `codigo/correr_todo.py`.
- La figura de puntos de la sección 3.6 (`fig:equi`) muestra ahora los dos umbrales, resalta los 37
  conjuntos y marca el óptimo de V1 (`figuras/equifinalidad/puntos_nse_dos_umbrales.png`, la dibuja
  `perfiles_equifinalidad.py`). La anterior no resaltaba ningún conjunto.
- La fila 3 de la tabla de contraste de C2 lista todas las parejas con |ρ| > 0.32. Antes faltaba
  k₂–CFMAX (−0.41).

**Falta (Tomás):**
Escribir el recuadro naranja de la sección 3.6 (`informe/informe.tex`, el `\pendiente` antes de
«Hidrogramas unitarios»), con sus palabras:
1. La limitación: por qué una muestra uniforme de 50 000 no tocó la región aceptable con δ = 0.05.
2. Por qué eligió (b) y qué se puede y qué no se puede concluir con δ = 0.20.
3. El veredicto y el porqué de cada fila de la tabla de contraste de C2.

### 1b. «Un error o hipótesis que corregimos» (§3A.5) (equipo)

Lo que hay ahora en `auditoria/tabla_proceso_ecuacion_codigo.md` cuenta el seguimiento manual, que
coincidió. **No es un error corregido.** Recomendado: el caso del calentamiento, que es una **hipótesis**
corregida con datos, que Tomás entiende y que cambió una decisión del protocolo. Se escribe en esa sección
del `.md` (anexo D del informe) y en el recuadro de la sección 2.5 del informe, con cuatro partes:

| Parte | Hechos (verificados el 13-dic) |
|---|---|
| 1. Qué se creía | En un primer resumen, la IA atribuyó el calentamiento insuficiente también a k₂ bajo y propuso subir su límite inferior (registro de IA, hallazgo del 12-dic). |
| 2. Qué lo contradijo | Sin ciclos previos, 73.4 % de 428 conjuntos de M2 bastaban. Spearman con \|Δq\|: FC 0.81, k₂ −0.27. Con k₂ ≥ 0.02, solo 77.8 %. |
| 3. Qué se cambió | No se tocó el rango de k₂: `ciclos_previos: 3` en `parametros/protocolo.yaml` (commit `ae3e30c`, antes de calibrar). |
| 4. Cómo se verificó | Con 3 ciclos, 99.3 % del hipercubo y 9 de 9 conjuntos calibrados bastan (máximo 9.3e−4 mm/d). Sin ciclos, 6 de 9 calibrados no habrían bastado (hasta 0.234 mm/d). `resultados/calentamiento/` |

El porqué físico (qué almacenamiento tarda en olvidar la condición inicial y por qué en esta cuenca) va
con sus palabras. Otros casos documentados, si prefiere uno de código:

| Caso | Evidencia |
|---|---|
| Dos scripts borraban los resultados de otro integrante (E1). | `REVISION_AVANCE_T3.md` E1; `git show 1d4dff4` frente a `5153fa4` |
| El hidrograma triangular encerraba 0.988 mm por mm de lluvia efectiva; se reescaló a 1.000. | `ia/registro_gomez.md` (fila 12), `codigo/scs_cn.py` |

## Paso 2 · Requisitos formales por persona (domingo antes de las 12 m)

### Mateo Arango

1. **Declaración de IA (§3B.4)** (equipo), en `ia/registro_arango.md`. Puede seguir las secciones de
   `ia/registro_gomez.md`:
   1. herramientas y versiones;
   2. instrucciones principales que dio;
   3. qué delegó y qué no;
   4. qué verificó y cómo;
   5. propuestas de la IA que rechazó o corrigió;
   6. su contribución (A1–A4, M1, M2, Nash, módulo C).
2. **Cuaderno de predicciones.** Exportarlo desde la página de la tarea (botón de la esquina inferior
   derecha) y guardarlo en `informe/anexos/cuaderno_arango.<ext>`.
3. **Firmar la revisión cruzada de la auditoría.** En `auditoria/resultados_auditoria.md`, cambiar
   «Integrante A» por «Mateo Arango (A)».
4. Si le toca, uno de los dos ejemplos socráticos (Paso 2, «Los tres»).

### Bryan Salazar

1. **Declaración de IA**, en `ia/registro_salazar.md`, con las mismas seis partes. Su contribución:
   B1–B3, M4a, M4b, módulo B y la coordinación de la auditoría.
2. **Cuaderno de predicciones**, en `informe/anexos/cuaderno_salazar.<ext>`.
3. **Firmar la revisión cruzada.** Cambiar «Integrante B» por «Bryan Salazar (B)».
4. **Declarar el orden de B1 (F5)** (equipo). B1 se subió a las 22:07, 9 minutos después de las
   calibraciones V1 de M4a y M4b (21:58). En el contraste de la sección 3.8, una frase: si las había
   visto o no al escribir B1.

### Tomás Gómez

1. Cuaderno de predicciones, en `informe/anexos/cuaderno_gomez.<ext>`.
2. Firmar la revisión cruzada: en `auditoria/resultados_auditoria.md`, línea 63, cambiar «revisó: Integrante C»
   por «revisó: Tomás Gómez (C)». Antes, relea lo que dice esa línea: firma que usted hizo esa revisión.
3. **Declarar F6** (equipo): C2 dice 5000 muestras y el resultado usa 50 000, porque con 5000 no hubo
   aceptables. No edite la hipótesis. Ya quedó dicho en la nota de la tabla de contraste de C2
   (equifinalidad); repítalo en una frase de su texto de la sección 3.6.
4. Marcar la casilla pendiente de la sección 7 de `ia/registro_gomez.md` cuando termine la
   coordinación.

### Los tres

1. **Quién hizo cada commit (§3B.4).** Todos los commits del 12 y 13-dic salen como `togomezz1`, y varios
   mensajes no dicen nada. No reescriban el historial. Tomás confirmó (13-dic) que él hizo todos esos commits
   desde su cuenta; quién escribió el contenido está en el encabezado de cada archivo de `hipotesis/`. Los
   cinco commits de Mateo salen con su propia cuenta (`e7421af`, `339282b`, `98f8aef` y `0540938`, del 3 y
   4-dic, y `6ec6e23`, del 11-dic), y `ae8f62c` (9-dic) es de Tomás. Esta tabla va también en
   `ia/registro_gomez.md` y en la sección 5 del informe:

   | Commit | Hora | Mensaje | Qué contiene (según `git show --stat`) | Commit hecho por | Autor del contenido |
   |---|---|---|---|---|---|
   | `8604111` | 12-dic 18:47 | Tomas Contribution | Núcleo del 12-dic: código, auditoría, plantillas, informe | Tomás | La IA, a pedido de Tomás |
   | `c91a107` | 12-dic 18:58 | Hipotesis | Ajustes a la plantilla C1, al paso a paso y al registro de IA | Tomás | Tomás con la IA |
   | `ae3e30c` | 12-dic 21:00 | git add | Hipótesis C1 y `parametros/` aprobados | Tomás | Tomás (C1; la revisó Mateo sin ver resultados) |
   | `c2be6ff` | 12-dic 21:06 | changes hipotesis | Hipótesis A1–A4 | Tomás | Mateo |
   | `13ade25` | 12-dic 21:58 | Calibraciones V1-V4… | 11 calibraciones, auditoría 9/9, tabla final | Tomás | Corridas de los scripts |
   | `1d4dff4` | 12-dic 21:59 | Resultados experimentos A1-A4… | Nash, M1–M2, SCS-CN, análisis profundo de M2 | Tomás | Corridas de los scripts |
   | `20915f3` | 12-dic 22:07 | das | Hipótesis B1–B3 y C2; `parametrizaciones_hbv.yaml` | Tomás | Bryan (B1–B3) y Tomás (C2) |
   | `5153fa4` | 12-dic 22:14 | Resultados Persona B… | Suelos, actividades 2, 4 y 6, M2–M4a–M4b, análisis profundo de M4b | Tomás | Corridas de los scripts |
   | `392d07e` | 12-dic 22:19 | Resultados C2… | Sensibilidad y equifinalidad con 5000 conjuntos | Tomás | Corridas de los scripts |
   | `234c15a` | 12-dic 22:23 | Resultados C2… LHS 50000 | Equifinalidad con 50 000 conjuntos | Tomás | Corridas de los scripts |
   | `4874361` | 12-dic 22:24 | sdfsd | Auditoría repetida; Nash recalibrado (fila repetida en el registro) | Tomás | Corridas de los scripts |
   | `8a68799` | 12-dic 22:30 | asda | Primera verificación del seguimiento manual (hoja vacía: 90 falsos) | Tomás | Tomás |
   | `fb4de1e` | 12-dic 22:42 | csdcsdcsdcsdcsdc | Hoja `a_mano.csv` llena | Tomás | Tomás (cálculo a mano) |
   | `1719b5f` | 12-dic 23:04 | dsada | Verificación 90/90; revisión de la auditoría; tabla proceso–ecuación–código; `ia/` de Tomás | Tomás | Tomás |
   | `eb1c251` | 13-dic 05:58 | fsdasdas | Auditoría independiente: correcciones de código, generador de tablas, informe y presentación | Tomás | La IA, a pedido de Tomás |

   Los merge de los PR #1 a #5 los hizo Tomás en GitHub. Si algo de la última columna no es exacto
   (por ejemplo, quién escribió la revisión de la auditoría en `1719b5f`), corríjanlo antes de copiar.

   Desde ahora, mensajes de commit que digan qué contienen.
2. **Dos ejemplos de diálogo socrático (§3A.6)** (equipo). Cada uno tiene tres partes: la hipótesis
   inicial, la evidencia que la cuestionó y la conclusión. Tienen que ser diálogos reales con un LLM y
   van a la sección 5 del informe. Ideas que salieron de los resultados:
   - por qué β y LP terminan en el borde del rango;
   - por qué el tránsito de Nash no mejora nada;
   - de dónde sale la nieve que queda de un año a otro en U5.

## Paso 3 · Redacción del informe (equipo; domingo hasta las 3 p. m.)

Archivo: `informe/informe.tex`. Cada recuadro **naranja** se reemplaza por texto del equipo. Los
recuadros **azules** solo dicen dónde están la predicción y la cifra que la contrasta: se borran al
escribir el contraste. El cuerpo llega a la página 29: quedan unas 6 páginas antes del límite de 35.

| Sección del informe | Dueño | Qué escribir | Hipótesis |
|---|---|---|---|
| 1 Introducción | Tomás | Preguntas, hipótesis principales y por qué los módulos B y C | — |
| 2.5 Un error corregido | Tomás | Paso 1b | — |
| 3.1 Balance de largo plazo | Mateo | C = 0.70; ET de cierre frente a productos; derechos de agua; El Yeso | — |
| 3.2 Calibración V1–V4 | Tomás | Contraste con C1 y los cuatro puntos del recuadro (bordes, ET, semillas, convergencia) | C1 |
| 3.3 Análisis profundo | Mateo (M2) y Bryan (M4b) | Preguntas de §6.0 por episodio; separar lo simulado, lo inferido y lo observado | A4, B2 |
| 3.4 Firmas | Tomás | Firmas simuladas frente a observadas; BFI frente a q_b/q | — |
| 3.5 Sensibilidad | Tomás | Contraste con C2; estacionalidad; comparación con M1 | C2 |
| 3.6 Equifinalidad | Tomás | Opción (b) del Paso 1a: limitación, alcance de δ = 0.20 y veredictos (F6 ya declarado) | C2 |
| 3.7 Nash y tormentas | Mateo | Contraste con A1 y A3; redundancia de U y Nash; límites de SCS-CN | A1, A3 |
| 3.8 Comparación de modelos | Mateo (M1–M2) y Bryan (M2–M4) | Preguntas de §6.4, con costo y balance; declarar F5 | A2, B1 |
| 3.9 Módulo B | Bryan | Contraste con B3 | B3 |
| 4 Conclusiones | Los tres; integra Tomás | Respuestas a las preguntas de la introducción, sin resultados nuevos | — |
| 5 Uso de IA | Tomás integra | Resumen de los tres registros, tabla de commits y los dos ejemplos socráticos | — |
| Anexo B Cuaderno | Los tres | Los tres cuadernos (si son PDF: `\usepackage{pdfpages}` y `\includepdf[pages=-]{anexos/cuaderno_arango.pdf}`) | — |

Formato sugerido para cada contraste:
> **Predicción** (hipótesis y punto): cita corta del archivo de `hipotesis/`.
> **Resultado:** la cifra y su tabla o figura.
> **¿Se cumplió?** Sí, en parte o no.
> **Por qué:** el mecanismo físico y la evidencia que lo apoya o lo descarta.

Una predicción equivocada y bien analizada vale más que una que acierta sin explicación (§3B.2).

Los datos que la discusión física no puede omitir están en la sección F de `REVISION_AVANCE_T3.md`:
- parámetros en los bordes;
- ET simulada mayor que la de cierre;
- nieve que pasa de un año a otro, frente al SWE de CAMELS-CL;
- el colapso del tránsito de Nash;
- M1 con NSE negativo;
- la diferencia entre V3 y V4.

Si un resultado cambia, regenere las tablas. No edite `informe/tablas/` a mano:
```bash
python informe/generar_tablas_y_anexos.py
```

## Paso 4 · Presentación (Mateo lidera; domingo)

- Archivo: `informe/presentacion.tex`, con 16 diapositivas y sus figuras ya puestas.
- La sustentación dura 15 minutos: 10 de exposición y 5 de preguntas (§3B.5). Con unas 12 diapositivas basta.
- Cada recuadro «PENDIENTE» se cambia por el mensaje físico de la figura, en una o dos líneas (equipo).

## Paso 5 · Cierre (Tomás; domingo a las 4 p. m.)

1. Commit de todo el texto: `git add -A`, `git commit -m "Informe: contrastes, conclusiones y uso de IA"`.
2. Repita la auditoría sobre ese commit, compruebe 9 de 9 PASA y haga commit del resultado. La revisión firmada del equipo se conserva.
   ```bash
   python auditoria/correr_auditoria.py
   git add auditoria
   git commit -m "Auditoría sobre el commit final"
   ```
3. Regenere tablas y anexos, porque la tabla de la auditoría cambia:
   ```bash
   python informe/generar_tablas_y_anexos.py
   ```
4. Compile y copie los PDF con el nombre de entrega. Revise que el anexo A empiece en la página 36 o antes.
   ```bash
   cd informe
   latexmk -pdf informe.tex
   latexmk -pdf presentacion.tex
   cp informe.pdf T3_202602_G02_informe.pdf
   cp presentacion.pdf T3_202602_G02_presentacion.pdf
   cd ..
   ```
5. Commit de los PDF finales, push y fusión a `main`.
6. Arme el ZIP:
   ```bash
   python codigo/armar_zip.py
   ```
   El script exige el árbol limpio. Deja `T3_202602_G02_Arango_Gomez_Salazar.zip` en la carpeta de
   arriba del repositorio, con `.git` completo. Luego lo descomprime en otra carpeta y corre las pruebas allí.
7. Suba el ZIP a Classroom antes de las 8 p. m.

## Paso 6 · Preparar la sustentación (los tres, sin IA)

La sustentación es una sesión cerrada y sin IA (§3B.5). Cada uno debe poder:
- explicar y **modificar** una rutina de `codigo/modelos.py` (§3A.5), por ejemplo cambiar un parámetro de una solución y volver a simular con `simular.simulador_para`;
- rastrear cualquier cifra del informe hasta su CSV y el script que lo produce. La fuente está al pie de cada tabla y cada carpeta de `resultados/` trae su `procedencia.json`;
- explicar cualquier registro de su cuaderno de predicciones;
- explicar los nueve riesgos de la auditoría y el seguimiento manual de dos días.

## Cronograma

| Cuándo | Tomás | Mateo | Bryan |
|---|---|---|---|
| Sáb noche | Paso 0; decisión 1a (y la corrida con δ = 0.20 si elige b) | `git pull`; empezar su registro de IA | `git pull`; empezar su registro de IA |
| Dom 8 a. m.–12 m | 1b; secciones 3.2 y 3.4–3.6; cuaderno | Registro; cuaderno; secciones 3.1, 3.3 (M2), 3.7 y 3.8 (M1–M2) | Registro; cuaderno; secciones 3.3 (M4b), 3.8 (M4) y 3.9; F5 |
| Dom 12 m–3 p. m. | Introducción, conclusiones, uso de IA e integración | Presentación | Lectura cruzada del informe completo |
| Dom 3–4 p. m. | Ejemplos socráticos y firmas de la auditoría (los tres) | | |
| Dom 4 p. m. | Paso 5: congelar, auditoría, PDF y ZIP | Ensayar | Ensayar |
| Dom antes de 8 p. m. | Subir el ZIP | | |

## Lista de verificación oficial (§7, 13 componentes)

| # | Componente | Estado al 12-dic (noche) |
|---|---|---|
| 1 | Datos de las Tareas 1 y 2 y unidades verificados | Hecho (riesgos 7 y 9) |
| 2 | Módulos de profundización elegidos y declarados | Hecho: B y C (README, informe §1) |
| 3 | Modelos del núcleo y de los módulos | Hecho |
| 4 | Balance de masa independiente por compartimento | Hecho |
| 5 | Hipótesis registradas antes de cada experimento | Hecho; declarar F5 y F6 |
| 6 | Auditoría del agente completa | 9/9; firmar y repetir sobre el commit final |
| 7 | Calibraciones V1–V4 y validación | Hecho |
| 8 | Hidrogramas unitarios y eventos | Hecho |
| 9 | Firmas, sensibilidad y equifinalidad | Hecho; equifinalidad con la opción (b) del Paso 1a |
| 10 | Análisis profundo de M2 y de otra configuración (tres episodios) | Hecho (M2 y M4b) |
| 11 | Declaración de IA e historial de Git | **Faltan Mateo y Bryan y la tabla de commits** |
| 12 | Cuaderno de predicciones exportado y anexado | **Falta (los tres)** |
| 13 | Informe, presentación y código reproducibles | Código: hecho. Informe y presentación: falta el texto del equipo y los PDF finales. |
