# Paso a paso de lo que falta · Tarea 3 · G02 · actualizado el lunes 14-dic

**Fecha.** La guía fija la entrega el domingo 13-dic a las 11:59 p. m. (Classroom). Si ya se subió una
versión, confirmen con el profesor si acepta reemplazarla. La sustentación (sin IA) depende de todo lo de
abajo de cualquier forma.

La versión anterior de este archivo (13-dic) está en el historial de Git.

---

## Dónde estamos (14-dic)

- **Lo técnico está completo y verificado:**
  - 101 pruebas pasan;
  - auditoría 9/9 PASA;
  - el balance independiente cierra;
  - el seguimiento manual coincide en 90 de 90 valores;
  - todas las tablas y figuras salen de los CSV.
- **El 13-dic en la noche, Mateo subió a `main`:**
  - su interpretación de A1–A4;
  - su registro de IA;
  - el texto de **todos los demás recuadros** del informe y de los 14 mensajes de la presentación. Lo
    redactó la IA en su sesión, por falta de tiempo, y está declarado en la sección 5.1 del informe y en
    `ia/registro_arango.md`;
  - los nombres en la revisión cruzada de la auditoría.
- **El 14-dic se unió ese trabajo con la rama `completar-nucleo-t3`** (sin commit: lo hace Tomás en el Paso 0):
  - Quedó la opción (b) de equifinalidad. El texto de Mateo se escribió sin ver esa decisión y decía
    «opción a»; quedó comentado en el `.tex` para reutilizarlo.
  - Seis cifras no coincidían con los datos y se corrigieron (lista en `ia/registro_gomez.md`, sección 5).
  - El cuerpo del informe había llegado a 37 páginas. Ahora está a 10 pt y ocupa **33 de 35** (anexo A en
    la página 34).
  - En la presentación, cada mensaje va debajo de su figura.
- **Recuadros naranjas que quedan en el informe (5):**
  - equifinalidad (Tomás);
  - ejemplo socrático 2 (Tomás);
  - orden de B1 (Bryan);
  - registro de IA de Bryan;
  - cuadernos de predicciones (los tres).

### Lo que más pesa en la nota

La rúbrica dice que un resultado técnicamente correcto **sin interpretación propia** no pasa del nivel
Básico (3.0–3.4) en «Interpretación física e hipótesis», que vale el 30 %. Además, §3B.1 dice que la
interpretación y las conclusiones las hace el equipo.

Hoy la interpretación de la mayoría de las secciones la redactó la IA (ver la tabla del Paso 1). Está
declarado, y eso es lo correcto, pero mientras siga así ese criterio queda topado. **Para la mejor nota,
cada dueño reescribe sus recuadros con sus palabras.** Puede usar el texto actual como referencia de qué
cifras mirar: las cifras ya están verificadas. También deben poder defenderlo sin IA en la sustentación.

---

## Paso 0 · Tomás: confirmar la unión de ramas (15 min)

1. Revise lo que cambió:
   ```bash
   git status
   git diff --cached --stat
   ```
2. Compruebe que todo pasa:
   ```bash
   python -m pytest -q codigo/pruebas
   ```
3. Haga el commit de la unión (es un merge: no cambie de rama antes) y súbalo:
   ```bash
   git add -A
   git commit -m "Unir el trabajo de Mateo del 13-dic: opción (b) de equifinalidad, seis cifras corregidas e informe a 10 pt"
   git push
   ```
4. Abra el PR de `completar-nucleo-t3` a `main` y fusiónelo.
5. Mateo y Bryan:
   ```bash
   git checkout main
   git pull
   python -m pytest -q codigo/pruebas
   ```

## Paso 1 · Quién escribió cada parte y qué le toca a cada uno

| Sección del informe (`informe/informe.tex`) | Texto actual | Dueño | Qué hacer |
|---|---|---|---|
| 1 Introducción | IA (sesión de Mateo) | Tomás | Reescribir con sus palabras |
| 2.5 Un error corregido (hidrograma triangular) | IA (sesión de Mateo); cifras verificadas | Tomás | Reescribir con sus palabras. El caso del calentamiento queda como alternativa en un comentario del `.tex` |
| 3.1 Balance de largo plazo | IA (sesión de Mateo) | Mateo | Reescribir |
| 3.2 Contraste con C1 | IA (sesión de Mateo) | Tomás | Reescribir. Falta discutir dos filas de la tabla: calentamiento (9 de 9) y V1-5 (CFMAX, k₁ y TT son los que más varían entre semillas) |
| 3.3 Contraste con A4 (M2) | Mateo, con borrador de IA | Mateo | Revisar las dos cifras corregidas: recesión (q_r = 0) y máximo de U5 desde 1981 |
| 3.3 M4b (contraste con B2) | IA (sesión de Mateo) | Bryan | Reescribir (máximo de U5 corregido a 1981) |
| 3.4 Firmas | IA (sesión de Mateo) | Tomás | Reescribir |
| 3.5 Contraste con C2 (sensibilidad) | IA (sesión de Mateo) | Tomás | Reescribir. Falta: k₂ también mueve Q5; con PERC, Q5 sube en las dos direcciones; con SM₀ el caudal crece de forma cóncava |
| 3.6 Equifinalidad | Recuadro naranja | Tomás | Escribirlo (opción b): la limitación, el alcance de δ = 0.20 y el veredicto de cada fila. El borrador de Mateo está comentado debajo del recuadro |
| 3.7 Contraste con A1 y A3 | Mateo | Mateo | Nada |
| 3.8 Contraste con A2 | Mateo | Mateo | Nada |
| 3.8 Contraste con B1 | IA (sesión de Mateo) | Bryan | Reescribir y llenar el recuadro del orden de B1 |
| 3.9 Contraste con B3 | IA (sesión de Mateo) | Bryan | Reescribir |
| 4 Conclusiones | IA (sesión de Mateo) | Los tres; integra Tomás | Reescribir juntos, sin resultados nuevos |
| 5.1 Declaración de IA | IA (sesión de Mateo) y fila del 14-dic | Tomás integra | Actualizar el párrafo «Por falta de tiempo…» con lo que se reescriba y agregar a Bryan |
| 5.2 Ejemplo 1 (tormenta de 6 h) | Mateo | Mateo | Agregar cómo contribuyó el LLM (§3A.6 lo pide) |
| 5.2 Ejemplo 2 | Recuadro naranja | Tomás | Escribirlo a partir de un diálogo real con el LLM. El que escribió la IA a su nombre quedó comentado |
| Presentación (14 mensajes) | IA (sesión de Mateo) | El dueño de cada tema | Decirlo con sus palabras; si cambia el mensaje, editarlo en `informe/presentacion.tex` |
| Revisión cruzada de la auditoría | Texto de IA, nombres puestos por Mateo | Cada uno su línea | Ver Paso 2 |

**Páginas.** Quedan 2 de 35. Al reescribir, apunten a la misma extensión o menos: el texto actual tiene
muchas viñetas.

## Paso 2 · Lista de pendientes por persona

### Tomás Gómez (≈ 5 a 6 h)

1. Paso 0: commit de la unión, PR y fusión a `main` (15 min).
2. **Revisión cruzada de la auditoría** (`auditoria/resultados_auditoria.md`, línea de «Riesgos 7, 9 y M4»), 15 min:
   - Mateo puso su nombre en esa línea; el texto lo había escrito la IA.
   - Revise de verdad lo que dice (hashes, conversión q = 86.4·Q/A, ETp, balance de M4 y seguimiento manual)
     y déjelo con sus palabras: qué miró y qué encontró.
3. Error corregido, sección 2.5 (20 min).
4. Introducción (20 min).
5. Contraste con C1, sección 3.2 (40 min). Incluya las dos filas que faltan.
6. Firmas, sección 3.4 (20 min).
7. Contraste con C2, sensibilidad, sección 3.5 (30 min). Incluya los tres puntos que faltan.
8. **Equifinalidad**, sección 3.6, recuadro naranja (45–60 min). Mejor después del diálogo del punto 9.
9. **Ejemplo socrático 2** (30 min). Diálogo real con el LLM sobre por qué no hubo aceptables. Anote qué
   le preguntó el LLM, qué aceptó y qué rechazó.
10. Integrar las conclusiones de los tres (30 min) y la sección 5.1 (15 min).
11. Cuaderno de predicciones (10 min): exportarlo desde la página de la tarea (botón de la esquina
    inferior derecha) y guardarlo como `informe/anexos/cuaderno_gomez.<ext>`.
12. Revisar que lo que `ia/registro_arango.md` dice de las sesiones en su computador (hipótesis A1–A4 y
    código de M1, M2, Nash y SCS-CN «trabajados con Tomás») coincida con su propio registro. Si no
    coincide, que lo corrijan antes de entregar.
13. `ia/registro_gomez.md`: marcar la confirmación de la sección 7 al terminar.
14. Cierre (Paso 3).

### Mateo Arango (≈ 1.5 a 2 h)

1. `git pull` después del Paso 0. Revisar las dos cifras corregidas en su texto de A4:
   - recesión de 2011: L aporta todo el caudal y q_r = 0 (los 22.2 mm eran la percolación D);
   - máximo de SWE en U5: 2592 mm en 1981, porque el valor «de 1979» era enero–marzo de 1980, dentro
     del calentamiento.
2. Reescribir el balance de largo plazo (sección 3.1) con sus palabras (20 min).
3. Ejemplo socrático 1: agregar cómo contribuyó el LLM al diálogo (10 min).
4. Su línea de la revisión cruzada («Riesgos 2, 3, 8»): confirmar con sus palabras qué miró y qué encontró (15 min).
5. Cuaderno de predicciones: `informe/anexos/cuaderno_arango.<ext>` (10 min).
6. Presentación: repasar los 14 mensajes y dejar los suyos (A1–A4, balance) con sus palabras (30 min).

### Bryan Salazar (≈ 3 a 3.5 h)

No hay commits suyos en el repositorio.

1. **Registro de IA (§3B.4)**, en `ia/registro_salazar.md` (45–60 min). Puede seguir las secciones de
   `ia/registro_gomez.md`:
   1. herramientas y versiones;
   2. instrucciones principales;
   3. qué delegó y qué no;
   4. qué verificó y cómo;
   5. propuestas rechazadas o corregidas;
   6. su contribución (B1–B3, M4a, M4b, módulo B).

   Si no usó IA, lo dice ahí.
2. **Orden de B1** (5 min): llenar el recuadro naranja del final de la sección 3.8. B1 se subió a las
   22:07, 9 minutos después de las calibraciones V1 de M4a y M4b (21:58). Una frase: si las había visto
   o no al escribir B1.
3. Reescribir con sus palabras las secciones de M4b (B2), el contraste con B1 y el contraste con B3 (1.5–2 h).
4. Su línea de la revisión cruzada («Riesgos 1, 4, 5, 6»): Mateo puso su nombre. Confirmar con sus
   palabras qué miró y qué encontró (20 min).
5. Cuaderno de predicciones: `informe/anexos/cuaderno_salazar.<ext>` (10 min).

### Los tres

1. Conclusiones (sección 4): cada uno revisa la respuesta a la pregunta que más le toca; Tomás las integra.
2. Si incluyen los cuadernos como PDF, en el anexo B: `\usepackage{pdfpages}` en el preámbulo y
   `\includepdf[pages=-]{anexos/cuaderno_arango.pdf}` (uno por cuaderno), en lugar del recuadro naranja.
3. Mensajes de commit que digan qué contienen. La rúbrica evalúa el historial de Git, y hay varios sin
   sentido («sdfsd», «asda», «fsdasdas»).

## Paso 3 · Cierre (Tomás)

1. Commit de todo el texto:
   ```bash
   git add -A
   git commit -m "Informe: recuadros con texto propio, equifinalidad, ejemplos y conclusiones"
   ```
2. Repita la auditoría sobre ese commit y compruebe 9 de 9 PASA. La revisión firmada del equipo se conserva.
   ```bash
   python auditoria/correr_auditoria.py
   git add auditoria
   git commit -m "Auditoría sobre el commit final"
   ```
3. Regenere tablas y anexos (la tabla de la auditoría cambia):
   ```bash
   python informe/generar_tablas_y_anexos.py
   ```
4. Compile, revise que el anexo A empiece en la página 36 o antes y que no quede ningún recuadro
   naranja ni azul de «PENDIENTE», y copie los PDF con el nombre de entrega:
   ```bash
   cd informe
   latexmk -pdf informe.tex
   latexmk -pdf presentacion.tex
   cp informe.pdf T3_202602_G02_informe.pdf
   cp presentacion.pdf T3_202602_G02_presentacion.pdf
   cd ..
   ```
5. Commit de los PDF, push y fusión a `main`.
6. Arme el ZIP:
   ```bash
   python codigo/armar_zip.py
   ```
   El script exige el árbol limpio y deja `T3_202602_G02_Arango_Gomez_Salazar.zip` en la carpeta de
   arriba del repositorio, con `.git` completo. Luego lo descomprime en otra carpeta y corre las pruebas allí.
7. Suba el ZIP a Classroom.

## Paso 4 · Preparar la sustentación (los tres, sin IA)

Vale el 13 % del curso, más que el informe. Es cerrada y sin IA (§3B.5), y cada uno debe poder:
- explicar cualquier rutina de `codigo/modelos.py` y **modificarla en vivo**, prediciendo el efecto antes
  de correr. Por ejemplo, cambiar el orden entre ET y descarga, o añadir un flujo;
- rastrear cualquier cifra del informe hasta su CSV y el script que lo produce. La fuente está al pie de
  cada tabla, y cada carpeta de `resultados/` trae su `procedencia.json`;
- explicar con sus palabras **lo que dice el informe en sus secciones**, aunque lo haya redactado la IA;
- explicar los nueve riesgos de la auditoría, el seguimiento manual y su cuaderno de predicciones.

Cuenten con 2 a 3 horas de estudio por persona.

## Historial de Git (§3B.4)

No reescriban el historial. Quién escribió cada hipótesis está en el encabezado de su archivo de
`hipotesis/`.
- Commits de Mateo con su cuenta:
  - del 3 al 11-dic: `e7421af`, `339282b`, `98f8aef`, `0540938` y `6ec6e23`;
  - del 13-dic: los cuatro de la tabla.
- `ae8f62c` (9-dic) es de Tomás.
- Los merge de los PR #1 a #5 los hizo Tomás en GitHub.

| Commit | Hora | Mensaje | Qué contiene | Commit hecho por | Autor del contenido |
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
| `79f88d1` | 13-dic 07:02 | Cambios | Análisis con δ = 0.20 y perfiles de equifinalidad; tablas de contraste de C1 y C2; tabla de nieve | Tomás | La IA, a pedido de Tomás |
| `56c387f` | 13-dic 08:15 | opción b | Decisión (b) registrada; figura de los dos umbrales; fila de correlaciones de C2 | Tomás | Decisión de Tomás; código y tablas de la IA |
| `a950a48` | 13-dic 23:34 | Informe: contrastes de A1-A4 (Mateo Arango) | Interpretación de A1–A4 | Mateo | Mateo, con un borrador de la IA como referencia (su registro) |
| `82ac223` | 13-dic 23:42 | Registro de uso de IA de Mateo Arango (persona A) | `ia/registro_arango.md` | Mateo | Mateo con la IA |
| `9c559f9` | 13-dic 23:55 | Informe y presentación: recuadros de interpretación y firmas… | Resto de los recuadros, 14 mensajes de la presentación, nombres en la auditoría | Mateo | La IA, a pedido de Mateo |
| `2743640` | 13-dic 23:55 | Registro de Mateo: declarar la redacción… | `ia/registro_arango.md` | Mateo | Mateo con la IA |
| (Paso 0) | 14-dic | (merge) | Unión de `main` con `completar-nucleo-t3`; seis cifras corregidas; formato | Tomás | La IA, a pedido de Tomás |

Si algo de la última columna no es exacto, corríjanlo antes de copiarlo a la sección 5 del informe.

## Lista de verificación oficial (§7, 13 componentes)

| # | Componente | Estado al 14-dic |
|---|---|---|
| 1 | Datos de las Tareas 1 y 2 y unidades verificados | Hecho (riesgos 7 y 9) |
| 2 | Módulos de profundización elegidos y declarados | Hecho: B y C |
| 3 | Modelos del núcleo y de los módulos | Hecho |
| 4 | Balance de masa independiente por compartimento | Hecho |
| 5 | Hipótesis registradas antes de cada experimento | Hecho. Falta declarar el orden de B1 (Bryan); lo de 5000 frente a 50 000 ya está declarado |
| 6 | Auditoría del agente completa | 9/9. Falta que cada uno confirme su línea y repetirla sobre el commit final |
| 7 | Calibraciones V1–V4 y validación | Hecho |
| 8 | Hidrogramas unitarios y eventos | Hecho |
| 9 | Firmas, sensibilidad y equifinalidad | Hecho. Falta el texto de equifinalidad (Tomás) |
| 10 | Análisis profundo de M2 y de otra configuración (tres episodios) | Hecho (M2 y M4b) |
| 11 | Declaración de IA e historial de Git | Tomás y Mateo hechos; **falta Bryan**; tabla de commits arriba |
| 12 | Cuaderno de predicciones exportado y anexado | **Falta (los tres)** |
| 13 | Informe, presentación y código reproducibles | Código: hecho. Informe: texto propio (Paso 1) y PDF finales. Presentación: compila (16 diapositivas) |
