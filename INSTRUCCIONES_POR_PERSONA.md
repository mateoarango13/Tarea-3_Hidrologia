# Instrucciones detalladas por persona · Tarea 3 · G01 · 14-dic

Este archivo dice, para cada tarea pendiente, **qué archivo se edita, dónde, qué se quita y qué se pone**.
El resumen y el porqué están en [PASO_A_PASO_T3.md](PASO_A_PASO_T3.md).

**Lo que no está en este archivo:** el texto de la interpretación, los veredictos ni las conclusiones. Eso
lo escribe cada dueño con sus palabras (§3B.1). Aquí solo hay:
- la estructura de cada parte;
- las cifras ya verificadas que puede usar;
- preguntas guía que ayudan a pensar, pero no traen la respuesta.

Los números de línea son los del 14-dic y cambian a medida que se edita. Por eso cada tarea dice también
**qué texto buscar** con Ctrl+F (Windows) o Cmd+F (Mac).

---

## 0. Antes de empezar (los tres)

### 0.1 Git

1. **Ya hecho:** la unión de ramas está en `main` (commit `2bc602d`, PR #6 fusionado el 14-dic).
2. **Cada uno, en su computador, antes de empezar:**
   ```bash
   git checkout main
   git pull
   ```
   Tomás también puede seguir en `completar-nucleo-t3`; si lo hace, `git pull origin main` antes
   de cada tarea y PR a `main` al terminar. Lo más simple es que los tres trabajen en `main`.
3. **Al trabajar, para no pisarse.** Los tres editan `informe/informe.tex`, pero en bloques distintos.
   - Antes de empezar cada tarea: `git pull`.
   - Edite **solo** sus bloques.
   - Al terminar cada tarea, commit y push enseguida:
     ```bash
     git add informe/informe.tex
     git commit -m "Informe 3.2: contraste con C1 con texto propio (Tomás)"
     git push
     ```
   - Si el push se rechaza: `git pull` y luego `git push`.
   - Si `git pull` muestra un conflicto, no lo resuelva a ciegas: avísele a Tomás.
4. **Cada uno hace los commits desde su propia cuenta.** Así el historial muestra quién hizo qué, y la
   rúbrica evalúa el historial (§3B.4).
5. **Mensajes de commit que digan qué contienen.** Nada de «asda» ni «sdfsd».

### 0.2 Qué NO se edita

| Archivo o carpeta | Por qué |
|---|---|
| `hipotesis/*.md` | Son las predicciones registradas antes de simular (§3B.2). Cambiarlas invalida el contraste. |
| `parametros/rangos.yaml`, `protocolo.yaml`, `calibracion.yaml` | Se fijaron antes de calibrar (riesgo 8 de la auditoría). |
| `informe/tablas/*.tex` y `informe/anexos/*.tex` | Los genera `python informe/generar_tablas_y_anexos.py`. Para cambiar un anexo se edita su `.md` de origen y se regenera. |
| `resultados/` y `figuras/` | Salen de los scripts. |

### 0.3 Cómo se edita LaTeX en este informe

- **Recuadro naranja** `\pendiente{...}`: se borra **completo**, desde `\pendiente{` hasta su `}` final, y
  en su lugar va el texto.
- **Comentarios** `% Recuadro redactado el 13-dic…`: son notas internas que no salen en el PDF. Cuando
  reescriba ese bloque, **borre el comentario**.
- **Recuadros azules** `\contraste{...}`: dicen dónde está la predicción. Se pueden dejar; ocupan poco.
- **Caracteres especiales:**
  - porcentaje: `\%`;
  - guion bajo en texto: `\_`;
  - fórmulas entre `\(` y `\)`, por ejemplo `\(k_2\)` o `\(\delta = 0.05\)`;
  - decimales con punto (0.797);
  - menos en fórmulas: `\(-6.0\)`.
- **Referencias:** a una tabla, `Tabla~\ref{tab:firmas}`; a una figura, `Figura~\ref{fig:equi}`. Las
  etiquetas están en el `\label{...}` de cada tabla y figura.
- **Estructura de contraste sugerida** (la que valora §3B.2), en LaTeX:
  ```latex
  \textbf{Contraste con C1.}
  \textit{V1, punto 1.} Predijimos que ... (C1, punto 1). Resultado: ... (Tabla~\ref{tab:calibraciones}).
  Se cumplió / se cumplió en parte / no se cumplió. Por qué: ...
  ```
  Una predicción equivocada y bien explicada vale más que un acierto sin explicación.
- **Extensión:** el cuerpo usa 33 de 35 páginas. Cada bloque reescrito debe quedar **igual o más corto**
  que el actual. Menos viñetas y más párrafos cortos suele ahorrar espacio.

### 0.4 Compilar y revisar

Desde la raíz, con el entorno activado:
- macOS: `source .venv/bin/activate`;
- Windows: `.venv\Scripts\activate`.

```bash
cd informe
latexmk -pdf informe.tex
cd ..
```

Abra `informe/informe.pdf` y revise:
1. que el anexo A («Hipótesis registradas») empiece en la página 35 o antes;
2. que no haya «??» en lugar de un número de tabla o figura (sería una referencia rota);
3. que su sección se vea bien.

Si la compilación falla, el error está en `informe/informe.log`. Busque la primera línea que empieza con
`!`; casi siempre es un `%` o un `_` sin `\`, o una llave sin cerrar.

---

## 1. Tomás Gómez (≈ 5 a 6 h)

Orden recomendado: T1 → T8 y T9 (el diálogo) → T2 a T7 → T10 a T13 → T14.

### T0 · Unión de ramas: ya hecha

El commit `2bc602d` (merge) ya está en `main` por el PR #6. Solo falta avisarles a Mateo y a
Bryan que hagan `git pull` antes de editar, y comprobar que pasan las pruebas:
`python -m pytest -q codigo/pruebas` (101 pasan).

### T1 · Su línea de la revisión cruzada de la auditoría (20 min)

- **Archivo:** `auditoria/resultados_auditoria.md`, **línea 63**. Busque `Riesgos 7, 9 y M4 · revisó`.
- **Qué hay:** su nombre, que puso Mateo, y un texto que escribió la IA.
- **Qué hacer:** la revisión de verdad, y después reescribir la línea con lo que usted miró. Pasos:
  1. **Riesgo 7 (datos sin rellenar):**
     - Abra `auditoria/hashes_datos.csv`: tiene 123 archivos, cada uno con su SHA-256.
     - Escoja uno, por ejemplo `datos/base/cuenca_diario.csv`, y calcule su hash:
       - Mac: `shasum -a 256 datos/base/cuenca_diario.csv`;
       - Windows: `certutil -hashfile datos\base\cuenca_diario.csv SHA256`.
     - Compárelo con la columna `sha256`.
  2. **Riesgo 9 (unidades):** haga a mano una conversión de la sección 9 de ese mismo archivo, por ejemplo
     86.4 × 57.3 / 4839.047, y compárela con 1.0231 mm/d.
  3. **Balance de M4:** abra `auditoria/balance_independiente.csv` y filtre las filas de M4a y M4b. Mire
     que la columna `cierra` diga `True` y el orden de magnitud de `residual_max_abs_dia_mm`.
  4. **Seguimiento manual:** corra `python auditoria/seguimiento_hbv.py --verificar` y anote el resultado.
- **Qué poner:** reemplace todo lo que va después de `¿qué miró y qué encontró?:` por su texto, en primera
  persona y con lo que hizo y vio. Formato:
  ```markdown
  - Riesgos 7, 9 y M4 · revisó: Tomás Gómez, integrante C (revisión cruzada de datos, unidades y M4) · ¿qué miró y qué encontró?: <qué archivo abrió, qué recalculó, qué valor obtuvo frente al del archivo; qué vio en el balance de M4; resultado del verificador; si algo no le convenció, dígalo>.
  ```
- **Después:** `python informe/generar_tablas_y_anexos.py`, que actualiza el anexo C del informe.

### T2 · Error corregido, sección 2.5 (20 min)

- **Archivo:** `informe/informe.tex`, **líneas 178 a 202**. Busque `Un error corregido: el volumen`.
- **Qué hay:**
  - en las líneas 178–182, un comentario con el caso alternativo (el calentamiento);
  - de la 183 a la 202, el texto de la IA con cuatro partes (qué pasó, causa, corrección, verificación)
    y un segundo error.
- **Qué hacer:** reescribirlo con sus palabras y borrar el comentario de las líneas 178–182.
- **Qué poner:** un párrafo, o cuatro frases marcadas, con:
  1. qué se creía o qué se esperaba;
  2. qué evidencia lo contradijo y cómo se detectó;
  3. qué se cambió;
  4. cómo se verificó.

  Puede quedarse con el caso del hidrograma triangular o cambiarlo por el del calentamiento.
- **Cifras verificadas:**

  | Caso | Cifras | Fuente |
  |---|---|---|
  | Hidrograma triangular | 0.988 mm por mm de P_e antes; reescalado a 1 mm; factor 0.9999 en el laboratorio 8; prueba `test_hidrograma_unitario_tiene_volumen_de_un_mm`; columna Vol. Q/P_e = 1.000 en las 9 corridas (Tabla~\ref{tab:tormentas}) | `ia/registro_gomez.md`, ítem 12 |
  | Calentamiento | La IA culpaba también a k₂; Spearman con \|Δq\|: FC 0.81 y k₂ −0.27; con k₂ ≥ 0.02 la suficiencia solo pasa de 73.4 a 77.8 %; se fijaron 3 ciclos previos (`ae3e30c`); verificación: 99.3 % del hipercubo y 9 de 9 calibrados | Tablas~\ref{tab:calentamiento_lhs} y~\ref{tab:calentamiento_cal} |

- **Preguntas guía:**
  - ¿Por qué perder 1.2 % del volumen es un error y no un detalle numérico?
  - ¿Qué prueba lo habría detectado antes?
  - En el calentamiento, ¿qué almacenamiento tarda más en olvidar su valor inicial, y por qué en esta cuenca?

### T3 · Introducción, sección 1 (20 min)

- **Archivo:** `informe/informe.tex`, **líneas 61 a 99**. Busque `\section{Introducción}`.
- **Qué hay:** la descripción de la cuenca, 4 preguntas, 5 hipótesis principales y la justificación de los
  módulos B y C, todo redactado por la IA.
- **Qué debe tener (§7.1):**
  - la cuenca;
  - las preguntas y las hipótesis;
  - los módulos elegidos y por qué.
- **Qué hacer:** reescribir con sus palabras. **Mantenga las 4 preguntas numeradas** (o cámbielas con
  cuidado): las conclusiones (sección 4) responden una por una.
- **Cifras verificadas:**
  - DGA 5710001, 4839 km²;
  - fracción de nieve 0.71, glaciares 7.2 %;
  - IAI_Q 19.9 % y BFI de CAMELS-CL 0.81 (`resultados/balance_largo_plazo/notas.txt`);
  - 9 de los 13 años secos caen en el bloque B.

### T4 · Contraste con C1, sección 3.2 (40 min)

- **Archivo:** `informe/informe.tex`, **líneas 244 a 298**.
  - Empieza en el comentario `% Recuadro redactado` (línea 244), justo después de `\tabla{contraste_C1}`.
  - Termina antes de `\subsection{Análisis profundo`.
- **Qué hay:** el texto de la IA, en los bloques V1, V2, V3 y V4, KGE, (i) bordes, (ii) ET, (iii) semillas
  y (iv) convergencia.
- **Qué hacer:**
  1. Borre el comentario de las líneas 244–247.
  2. Reescriba cada bloque con la estructura de 0.3: predicción, resultado, ¿se cumplió? y por qué.
  3. Agregue las dos filas de la Tabla~\ref{tab:contraste_C1} que hoy no se discuten:
     - **Calentamiento:** con 3 ciclos cumplen 9 de 9 calibrados (máximo 9.3e−4 mm/d); sin ciclos
       cumplirían 3 de 9.
     - **V1-5:** usted predijo que los peor restringidos serían PERC, k₁, el par FC–LP y β. Entre las
       semillas 2026–2028 los que más varían son CFMAX (60 %), k₁ (55 %) y TT (46 %); PERC 9 %, FC
       0.6 %; β y LP en el borde en las tres.
- **Cifras verificadas** (Tablas~\ref{tab:calibraciones}, \ref{tab:parametros} y \ref{tab:contraste_C1}):
  - **V1, M2:** NSE 0.819 en A y 0.797 en B; PBIAS en B −6.0 %.
  - **V1, M4a y M4b:** NSE 0.790 en B; PBIAS ≈ 0; KGE 0.867, que es el mejor entre los calibrados con
    NSE (M2 calibrado con KGE llega a 0.884).
  - **V2:** FC 319 y 794 mm; TT 2.93 y 1.78; CFMAX 6.26 y 3.71; k₂ 0.0084 y 0.0204; PBIAS en A −4.7 %;
    NSE en A 0.809.
  - **V3:** NSE 0.822 → 0.367; NSE_log −0.053; PBIAS −10.3 %.
  - **V4:** NSE 0.597 → 0.793; PBIAS −10.5 %.
  - **KGE frente a NSE:** α 1.002 y 0.927; β_KGE 0.980 y 0.957; FC 159 y 794; k₁ 0.028 y 0.048.
  - **Bordes:** LP = 1 en las 9 de HBV; β = 0.5 en las 7 de M2; PERC = 10 en M4; S_c = 1000 en M1.
  - **ET:** M2 366 frente a 312 mm/año de cierre (Tabla~\ref{tab:et}).
  - **Convergencia:** 3 calibraciones al tope de 150 generaciones.
- **Preguntas guía:**
  - Si LP = 1 y β = 0.5 están en el borde, ¿qué quiere el optimizador que pase con la ET?
  - ¿Eso apunta al modelo, a la ETp o a los rangos?
  - ¿Por qué el PBIAS es negativo en las cuatro transferencias, si en V2 y V4 usted predijo positivo?
  - ¿Por qué V3 cae tanto y V4 no?
  - ¿Qué significa que dos semillas den el mismo NSE con TT y CFMAX distintos?

### T5 · Firmas, sección 3.4 (20 min)

- **Archivo:** `informe/informe.tex`, **líneas 402 a 420**. Busque `\textbf{Firmas (Tabla`. Termina antes
  de `\subsection{Sensibilidad}`.
- **Qué hay:** 6 viñetas de la IA (volumen, estacionalidad, altos, bajos, recesiones, flujo base).
- **Qué hacer:** reescribir. No hay hipótesis que contrastar aquí; es interpretación física de las firmas.
- **Cifras verificadas (Tabla~\ref{tab:firmas}, bloque B):**

  | Firma | Observado | Modelos |
  |---|---|---|
  | q̄ (mm/d) | 1.83 | M2 1.72; M4a 1.83; M1 1.37 |
  | Q5 (mm/d) | 4.86 | 4.28–4.49 |
  | Q95 (mm/d) | 0.68 | HBV 0.49–0.53; M1 0.62 |
  | q_max (mm/d) | 5.35 | HBV 3.79–4.58; M1 2.05 |
  | Día de la mitad del caudal | 238 | HBV 225–229; M1 175 |
  | τ abr–sep (d) | 50 | 48–52 |
  | τ oct–mar (d) | 29 | 61–70 |
  | BFI | 0.79 | 0.82; q_b/q = 0.91–0.94 (no observable) |

- **Preguntas guía:**
  - ¿Por qué el modelo recede bien en invierno y mal en verano? ¿Qué proceso falta en verano?
  - ¿Por qué q_b/q no se puede comparar con el BFI?

### T6 · Contraste con C2: sensibilidad, sección 3.5 (30 min)

- **Archivo:** `informe/informe.tex`, **líneas 428 a 465**.
  - Empieza en el comentario `% Recuadro redactado` (línea 428), después de `\tabla{contraste_C2_sensibilidad}`.
  - Termina antes de `\subsection{Equifinalidad}`.
- **Qué hacer:**
  1. Borre el comentario de las líneas 428–432.
  2. Reescriba cada fila de la Tabla~\ref{tab:contraste_C2s} con la estructura de 0.3.
  3. Incluya los tres puntos que hoy faltan:
     - k₂ también mueve Q5 (−15.0 % con −50 % y +7.2 % con +50 %);
     - con PERC, Q5 sube en las dos direcciones (+9.0 % con −50 % y +1.5 % con +50 %);
     - con SM₀, el caudal del evento crece de forma cóncava (94.7 → 146.2 → 185.8 mm, es decir +51.5 y
       luego +39.6), y X = 0 siempre.
- **Cifras verificadas** (Tablas~\ref{tab:sensibilidad} y \ref{tab:humedad}, y
  `resultados/sensibilidad/ciclo_mensual_q_M2.csv`):
  - **Elasticidades:** a P, 1.24–1.27; a ETp, −0.23 a −0.27; razón 5.0; en M1, 1.04–1.12 a P y −0.43 a
    −0.54 a ETp.
  - **FC ±50 %:** q cambia menos de 1 % y el almacenamiento ±20 %.
  - **k₂ −50 %:** Q95 +38.5 %; julio +36 % y diciembre −15 %.
  - **P −20 %:** enero −26 % y julio −23 %.
  - **PERC −50 %:** noviembre +11 % y marzo −13 %.
  - **Humedad inicial:** pico 2.64 → 5.98 mm/d (2.27 veces).
- **Preguntas guía:**
  - Con LP = 1 y E = ETp·SM/FC, si FC se duplica, ¿qué le pasa a SM/FC a largo plazo? ¿Y a la ET?
  - ¿Por qué k₂ sube Q5 cuando baja, si es la constante del reservorio lento?
  - ¿Por qué sin excedente X la respuesta a la humedad inicial no es convexa?

### T7 · Equifinalidad, sección 3.6 (45–60 min; mejor después del diálogo de T9)

- **Archivo:** `informe/informe.tex`.
  - El recuadro naranja está en la **línea 490**; busque `\pendiente{(1) Explicar la limitación`.
  - Debajo, de la línea 496 a la 529, está el borrador de Mateo comentado; busque `BORRADOR NO PUBLICADO`.
- **Qué hacer:**
  1. Borre el `\pendiente{...}` completo, de la línea 490 a la 495.
  2. Escriba su texto en ese lugar.
  3. Cuando termine, borre también el borrador comentado (líneas 496–529).
- **Qué poner, en tres partes:**
  1. **La limitación:** por qué una muestra uniforme de 50 000 no tocó la región aceptable con δ = 0.05.
     Use la posición del óptimo en su rango, la fracción de cada rango que queda sobre el umbral
     (Tabla~\ref{tab:restriccion}), el producto de fracciones frente a 1/50 000, y qué cambia si los
     parámetros se compensan.
  2. **Por qué eligió la opción (b)** y qué se puede y qué no se puede concluir con δ = 0.20. Diga que
     se eligió después de ver la muestra.
  3. **El veredicto y el porqué** de cada fila de la Tabla~\ref{tab:contraste_C2e}, incluido lo que dicen
     SWE y SM de la Tabla~\ref{tab:estados_aceptables} sobre qué observaciones independientes harían falta.
- **Cifras verificadas:**

  | Dato | Valor |
  |---|---|
  | Muestra | 50 000 conjuntos; 42 804 válidos |
  | δ = 0.05 | 0 aceptables; umbral NSE_A ≥ 0.769; mejor de la muestra 0.760; óptimo 0.8192 |
  | δ = 0.20 | 37 aceptables (0.09 %); umbral 0.619 |
  | Muestra con NSE_A negativo | 86 % |
  | Posición del óptimo en su rango (0 = mínimo, 1 = máximo) | FC 0.99, β 0.00, LP 1.00, PERC 0.48, k₁ 0.04, k₂ 0.07, TT 0.76, CFMAX 0.30 |
  | Producto de fracciones, δ = 0.05 | 3.0e−5, ≈ 1.5 conjuntos esperados |
  | Producto de fracciones, δ = 0.20 | 6.2e−3, ≈ 308 esperados, pero hubo 37 |
  | Correlaciones significativas entre los 37 (\|ρ\| > 0.32) | β–LP 0.42, k₁–k₂ 0.62, k₁–CFMAX −0.56, k₂–CFMAX −0.41, TT–CFMAX 0.66; por azar saldrían ≈ 1.4 de 28 |
  | ρ(k₁, k₂) en toda la muestra | 0.16, solo por la restricción k₂ < k₁ |

- **Lo que no debe faltar:**
  - que C2 se escribió para 5000 muestras y se usaron 50 000 (ya está en la nota de la tabla; repítalo en
    una frase);
  - que δ = 0.20 no es el criterio del protocolo.
- **Preguntas guía:**
  - ¿Por qué el producto de fracciones sobrestima tanto lo que se encontró con δ = 0.20 (308 frente a 37)?
  - ¿Qué supone ese producto sobre la independencia de los parámetros?
  - Si TT y CFMAX están correlacionados en +0.66 entre los aceptables, ¿qué dice eso de qué tan bien los
    restringe el caudal?

### T8 · Diálogo socrático real con el LLM (30–45 min)

Use Claude, ChatGPT o el que prefiera, y **guarde lo que pase**: capturas o notas. Para empezar, pídale que:
- actúe como tutor de hidrología;
- no le dé la respuesta;
- le haga una pregunta a la vez sobre por qué no hubo conjuntos aceptables con δ = 0.05;
- cuestione sus supuestos;
- le dé pistas si se equivoca.

Explíquele usted primero su hipótesis inicial: C2, punto 1, 30 a 250 aceptables.

**Anote:**
1. qué le preguntó el LLM;
2. qué respondió usted;
3. en qué lo corrigió o lo hizo dudar;
4. qué propuesta del LLM aceptó y cuál rechazó, y por qué;
5. qué evidencia lo decidió (perfiles, tabla de restricción, correlaciones).

### T9 · Ejemplo socrático 2, sección 5.2 (20 min, después de T8)

- **Archivo:** `informe/informe.tex`.
  - El recuadro está en la **línea 834**; busque `\pendiente{Ejemplo 2 (Tomás Gómez)`.
  - Debajo, de la línea 838 a la 848, está el borrador comentado que escribió la IA a su nombre.
- **Qué hacer:** borre el `\pendiente{...}` y el borrador comentado, y ponga:
  ```latex
  \textbf{Ejemplo socrático 2: <título corto>} (Tomás Gómez, C2).
  \begin{itemize}
  \item \textit{Hipótesis inicial:} ...
  \item \textit{Evidencia que la cuestionó:} ...
  \item \textit{Conclusión:} ...
  \item \textit{Papel del LLM:} qué preguntó, qué acepté y qué rechacé.
  \end{itemize}
  ```
- **Extensión:** unas 6 a 8 líneas, como el ejemplo 1.

### T10 · Conclusiones, sección 4 (30 min, después de que Mateo y Bryan terminen)

- **Archivo:** `informe/informe.tex`, **líneas 751 a 778**. Busque `\section{Conclusiones}`.
- **Qué hay:** 4 bloques escritos por la IA (estructura mínima, transferibilidad, restricción por el
  caudal, heterogeneidad y suelos) y un bloque final de «Qué falta».
- **Qué debe tener (§7.1):** la respuesta a cada pregunta de la introducción, **sin resultados nuevos**.
- **Qué hacer:** reescribir con lo que acuerden los tres (ver «Los tres», punto 1). Una respuesta por
  pregunta, con la cifra que la sustenta y la sección donde está.

### T11 · Declaración de IA, sección 5.1 (15 min, al final)

- **Archivo:** `informe/informe.tex`, **líneas 780 a 822**. Busque `\subsection{Declaración (§3B.4)}`.
- **Qué cambiar:**
  1. **Primera frase:** agregar a Bryan, «… y la de Bryan Salazar en `registro\_salazar.md`».
  2. **Viñeta «Herramientas»:** agregar las herramientas de Bryan, de su registro.
  3. **Párrafo «Por falta de tiempo…»:** reemplazarlo por lo que realmente quedó. Por ejemplo, qué recuadros
     redactó la IA el 13-dic y quién los reescribió después con sus palabras, y cuáles no, si alguno queda así.
  4. **Viñeta «Qué no se delegó»:** agregar lo que cada uno reescribió.
  5. **Recuadro naranja de Bryan:** borrar el `\pendiente{Falta la declaración individual de Bryan…}`
     (**línea 849**) cuando exista su registro.
  6. **Comentario:** borrar el de las líneas 781–782.

### T12 · Cuaderno de predicciones (10 min)

Ver «Los tres», punto 2.

### T13 · Registros (10 min)

- **Archivo `ia/registro_arango.md`.** Lea la sección 3, «Sobre el autor de los commits», y el último
  punto de la sección 6. Mateo dice que el código y las hipótesis A1–A4 los trabajó con usted en su
  computador. Si no es exacto, pídale que lo corrija.
- **Archivo `ia/registro_gomez.md`:**
  - lea las filas del 14-dic (secciones 4 y 5);
  - complete la confirmación de la sección 7 (busque `Confirmación del integrante`).

### T14 · Cierre

Siga el Paso 3 de [PASO_A_PASO_T3.md](PASO_A_PASO_T3.md): auditoría sobre el commit final, regenerar,
compilar, copiar los PDF con su nombre de entrega, ZIP y subirlo.

---

## 2. Mateo Arango (≈ 1.5 a 2 h)

### M1 · Revisar las dos cifras corregidas en su análisis de M2 (5 min)

- **Archivo:** `informe/informe.tex`.
- **Recesión, línea 340.** Busque `Recesión (2011-04-20`.
  - Antes decía que L aporta el 65 %, con q_r = 22.2 mm.
  - Según `resultados/analisis_profundo/series_M2.csv.gz`, en ese episodio q_r = 0 y q = q_b = 41.7 mm.
    Los 22.2 mm son la percolación D: el agua que entra a U es menos que PERC, así que toda pasa a L.
  - Revise que la frase nueva diga lo que usted quiere, y si quiere, agregue el porqué con sus palabras.
- **Nieve en U5, línea 357 y siguientes.** Busque `máximo anual crece de`.
  - Antes decía «2074 mm en 1979». Ese valor sale de enero a marzo de 1980, dentro del calentamiento.
  - Ahora dice 2592 mm en 1981.

### M2 · Balance de largo plazo, sección 3.1 (20 min)

- **Archivo:** `informe/informe.tex`, **líneas 215 a 234**. Busque `\textbf{Balance de largo plazo.}`.
  Termina antes de `\subsection{Calibración`. La tabla de las líneas 205–214 se deja.
- **Qué hacer:** reescribir con sus palabras.
- **Cifras verificadas** (`resultados/balance_largo_plazo/`):

  | Dato | Valor |
  |---|---|
  | Balance con CR2MET v2.5 | P 1025.5, q 713.2, ET 312.3 mm/año; C ≈ 0.70; ω de Fu = 1.35 |
  | Balance con CR2MET v2.0 | ET 91.9 mm/año; ω = 1.09 |
  | Productos de ET | 279–330 mm/año |
  | ETo | 896 mm/año |
  | Derechos consuntivos | ≤ 141 mm/año; caudal natural ≤ 854 mm/año; ET natural ≈ 172 mm/año |
  | q/P por bloque | 0.69 en A y 0.70 en B (años con caudal completo); B tiene 16 % menos P |

- **Preguntas guía:**
  - ¿Por qué 92 mm/año de ET es físicamente inverosímil con una ETo de 896?
  - ¿Por qué 312 mm/año es una cota superior de la ET natural y no una estimación exacta?

### M3 · Ejemplo socrático 1: agregar el papel del LLM (10 min)

- **Archivo:** `informe/informe.tex`, **líneas 825 a 832**. Busque `Ejemplo socrático 1: la tormenta`.
- **Qué hacer:**
  1. Agregue una cuarta viñeta antes de `\end{itemize}`:
     ```latex
     \item \textit{Papel del LLM:} qué me preguntó, qué acepté y qué rechacé.
     ```
     §3A.6 lo pide: si usaron un LLM, digan cómo contribuyó al diálogo. Si el razonamiento no salió de un
     diálogo con un LLM, dígalo así.
  2. Borre el comentario de la línea 824, que dice que falta esto.

### M4 · Su línea de la revisión cruzada de la auditoría (15 min)

- **Archivo:** `auditoria/resultados_auditoria.md`, **línea 62**. Busque `Riesgos 2, 3, 8 · revisó`.
- **Qué hacer:** revisar de verdad y dejar con sus palabras qué miró y qué encontró.
  - **Riesgo 2:** abra la sección 2 de ese archivo y compare una métrica recalculada con la de
    `resultados/tabla_final/parametros_metricas.csv`.
  - **Riesgo 3:** `resultados/protocolo/verificaciones_protocolo.txt`.
  - **Riesgo 8:** `parametros/soluciones/registro_corridas.csv` y el orden de commits (`ae3e30c` antes de
    `13ade25`).
- **Formato:** el mismo de T1, con «Mateo Arango, integrante A».
- **Después:** `python informe/generar_tablas_y_anexos.py`.

### M5 · Cuaderno de predicciones (10 min)

Ver «Los tres», punto 2. Nombre del archivo: `informe/anexos/cuaderno_arango.<ext>`.

### M6 · Presentación (30 min)

- **Archivo:** `informe/presentacion.tex`. Cada mensaje está en un `\mensaje{...}` debajo de su figura.
- **Los suyos:**

  | Diapositiva | Línea | Busque |
  |---|---|---|
  | Balance | 38 | `Con CR2MET v2.5` |
  | M2 en una creciente (A4) | 64 | `\textbf{A4:}` |
  | M1 frente a M2 (A2) | 70 | `\textbf{A2:}` |
  | Módulo C y Nash (A1, A3) | 92 | `\textbf{A1:}` |

- **Qué hacer:** deje cada mensaje con sus palabras, en una o dos líneas: la idea física que demuestra
  la figura.
- **Además:** la sustentación dura 10 minutos de exposición. Junto con Tomás y Bryan, decidan si quitan
  diapositivas: hoy hay 16 y se recomiendan unas 12.
- **Compilar:**
  ```bash
  cd informe
  latexmk -pdf presentacion.tex
  ```

---

## 3. Bryan Salazar (≈ 3 a 3.5 h)

No hay ningún commit suyo en el repositorio. Haga los suyos **desde su cuenta**.

### B1 · Registro de IA (45–60 min)

- **Archivo nuevo:** `ia/registro_salazar.md`. Modelos de forma: `ia/registro_arango.md` y
  `ia/registro_gomez.md`.
- **Qué poner** (§3B.4), en estas secciones:
  ```markdown
  # Registro de uso de IA · Bryan Salazar (persona B · Suelos y M4)

  **Periodo:** del ... al ... de diciembre de 2026.

  ## 1. Herramientas y versiones
  | Herramienta | Versión o modelo | Uso |
  |---|---|---|
  | ... | ... | ... |

  ## 2. Instrucciones principales que le di a la IA
  (Resumidas, con fecha.)

  ## 3. Qué delegué y qué no
  (Qué hizo la IA y dónde quedó; qué hizo usted: por ejemplo, las hipótesis B1–B3.)

  ## 4. Qué verifiqué y cómo
  (Qué revisó de M4a, M4b, suelos y actividades 2, 4 y 6, y con qué.)

  ## 5. Propuestas de la IA que rechacé o corregí
  (Una tabla: propuesta, problema, cómo lo detectó, qué cambió.)

  ## 6. Mi contribución
  (B1–B3, M4a y M4b, módulo B, auditoría de los riesgos 1, 4, 5 y 6, lo que reescribió del informe.)
  ```
- **Si no usó IA**, dígalo en la sección 1 y describa igual su contribución.
- **Las hipótesis B1–B3:** se subieron desde la cuenta de Tomás (commit `20915f3`). Dígalo en la sección 3,
  como hizo Mateo con A1–A4.
- **Commit:**
  ```bash
  git add ia/registro_salazar.md
  git commit -m "Registro de uso de IA de Bryan Salazar (persona B)"
  git push
  ```

### B2 · Orden de B1 (5 min)

- **Archivo:** `informe/informe.tex`, **línea 692**. Busque `\pendiente{Bryan: declarar si`.
- **Qué hacer:** borrar el recuadro completo (líneas 692–694) y poner **una o dos frases suyas**:
  B1 se subió a las 22:07, 9 minutos después de las calibraciones V1 de M4a y M4b (21:58,
  Tabla~\ref{tab:orden_hipotesis}). Diga si había visto o no esas métricas al escribir B1.
- **Además:** en el recuadro azul de la línea 628 (busque `Nota de transparencia: B1 se subió`), la frase
  «el informe debe decir si su autor las había visto» ya no hace falta cuando usted lo diga. Bórrela.

### B3 · Reescribir M4b, contraste con B2, sección 3.3 (30–40 min)

- **Archivo:** `informe/informe.tex`, **líneas 372 a 394**. Busque `\textbf{M4b (contraste con B2).}`.
  Termina antes de `\subsection{Firmas hidrológicas}`.
- **Qué hay:** el texto de la IA, en los bloques nieve por unidad, humedad del suelo, episodios frente a M2
  y diferencia estructural.
- **Qué hacer:** reescribir cada punto de B2 (`hipotesis/B2_analisis_profundo_M4b.md`) con la estructura
  de 0.3.
- **Cifras verificadas** (Tablas~\ref{tab:aporte}, \ref{tab:episodios_M4b}, \ref{tab:tau} y
  \ref{tab:nieve}, y `resultados/analisis_profundo/series_M4b.csv.gz`):
  - **SWE máximo medio por unidad:** U1 68 mm, U5 2002 mm.
  - **Máximo anual de SWE en U5:** 2785 mm (1981) → 4664 mm (1987) → 290 mm (2019).
  - **SM/FC medio mensual, 1981–2020:**
    - U1: 0.73 en julio y 0.09 en febrero;
    - U5: 0.14 en octubre y 0.56 de enero a marzo;
    - U4: máximo 0.62 en diciembre.
  - **Creciente:** M4b 385 mm, M2 387, observado 472; q_b 274 y q_r 111.
  - **Recesión:** τ_L 51.6 frente a 48.4 d.
  - **Transición:** ΔS +183 mm.
  - **SWE al inicio de B:** 406 mm en M4b y 166 en M2.
  - **FC_i:** de 121 a 131 mm.
- **Preguntas guía:**
  - ¿Por qué dos modelos con almacenamientos tan distintos dan casi el mismo caudal?
  - ¿Qué observación los distinguiría?

### B4 · Reescribir el contraste con B1, sección 3.8 (30–40 min)

- **Archivo:** `informe/informe.tex`, **líneas 655 a 691**. Busque `\textbf{Heterogeneidad del forzamiento`.
  Termina antes del recuadro de B2.
- **Qué hacer:** reescribir cada punto de B1 (`hipotesis/B1_comparacion_M2_M4a_M4b.md`).
- **Cifras verificadas** (Tablas~\ref{tab:comparaciones}, \ref{tab:aporte}, \ref{tab:firmas} y \ref{tab:et}):

  | Dato | Valor |
  |---|---|
  | M4a recalibrado | NSE en B 0.790 frente a 0.797 de M2; KGE 0.867 frente a 0.838; PBIAS 0.0 frente a −6.0 %; NSE_log 0.675 frente a 0.644; Q95 0.53 frente a 0.49; ET 331 frente a 366 mm/año |
  | M4a con los parámetros de M2 | NSE 0.784 |
  | FC | 794 → 122 mm al recalibrar |
  | M4b y M4a homogéneo (FC = 125 mm) | métricas idénticas; λ = 0.454; AWC de 266 a 288 mm |
  | Aporte por unidad | U2 29.6 % del caudal; U3 1.96 mm/d; U1 9.0 % con 10.7 % del área |
  | Tiempo de calibración | M4a 62 s; M4b 91 s; M2 52 s |

- **Preguntas guía:**
  - ¿Por qué el NSE no registra la mejora en volumen y en caudales bajos?
  - ¿Por qué, al repartir por elevación, FC ya no necesita ser enorme?

### B5 · Reescribir el contraste con B3, sección 3.9 (40–50 min)

- **Archivo:** `informe/informe.tex`, **líneas 706 a 750**. Busque `\textbf{Contraste con B3.}`. Termina
  antes de `\section{Conclusiones}`.
- **Qué hacer:** reescribir cada punto de B3 (`hipotesis/B3_actividades_suelos.md`): actividades 2, 4 y 6
  y descarga en rachas secas.
- **Cifras verificadas** (Tablas~\ref{tab:suelos}, \ref{tab:darcy}, \ref{tab:parametrizaciones} y
  \ref{tab:excesos}, y `resultados/suelos/` y `resultados/actividades_suelos/`):
  - **θ a 100 cm de succión:** arcilla 0.365, franco arenoso 0.122.
  - **θ a 15 000 cm:** arcilla 0.27, franco arenoso 0.07.
  - **K a 10 cm:** franco arenoso 13.5 cm/d, arcilla 0.21 cm/d.
  - **K a 100 cm:** arcilla 0.020 cm/d, franco arenoso 0.0046 cm/d (S_e 0.95 frente a 0.16).
  - **K con S_e = 0.5:** franco arenoso 1.0 cm/d, arcilla 10⁻⁹ cm/d.
  - **De P1 a P2:**
    - ET −10.5 mm/año (3 %);
    - q +7.5;
    - percolación de 536 a 169;
    - q_r de 155 a 531;
    - q_b/q de 0.78 a 0.24.
  - **Separación de efectos:** FC −10.5 de ET y +8.8 de q; PERC traslada 367 mm/año.
  - **K_s:** media del perfil 171–227 mm/d; superficial 390–463 mm/d.
  - **Entrada líquida diaria máxima:** 137 mm/d. En la arcilla la superaría en 77 días en U1.
  - **Rachas secas:** 41 rachas de 30 días o más; fracción de L con P1 de 35 a 100 %, con P2 desde 6 %;
    fusión hasta 11 mm/d; caudal observado 0.8–7.5 mm/d.
  - **Darcy:** j = 0.6 mm/d.
- **Preguntas guía:**
  - ¿Por qué más almacenamiento no es más agua disponible?
  - ¿Por qué PERC no es una conductividad?
  - ¿Qué mecanismo de escorrentía domina, y qué no puede resolver la escala diaria?

### B6 · Su línea de la revisión cruzada de la auditoría (20 min)

- **Archivo:** `auditoria/resultados_auditoria.md`, **línea 61**. Busque `Riesgos 1, 4, 5, 6 · revisó`.
  Mateo puso su nombre; el texto es de la IA.
- **Qué hacer:** revisar de verdad y dejar con sus palabras qué miró y qué encontró.
  - **Riesgo 1:** sección 1 del mismo archivo.
  - **Riesgo 4:** abra `auditoria/inventario_recortes.csv` (17 operaciones) y revise unas cuantas contra
    `codigo/modelos.py`, en la línea que dice el CSV.
  - **Riesgo 5:** `auditoria/balance_independiente.csv`, columna `cierra`.
  - **Riesgo 6:** compare `auditoria/tabla_proceso_ecuacion_codigo.md` con las ecuaciones del enunciado.
- **Formato:** el mismo de T1, con «Bryan Salazar, integrante B».
- **Después:** `python informe/generar_tablas_y_anexos.py`.

### B7 · Cuaderno de predicciones (10 min)

Ver «Los tres», punto 2. Nombre del archivo: `informe/anexos/cuaderno_salazar.<ext>`.

### B8 · Presentación (15 min)

- **Archivo:** `informe/presentacion.tex`.
- **Sus mensajes:**

  | Diapositiva | Línea | Busque |
  |---|---|---|
  | M4b: nieve y suelo | 67 | `\textbf{B2:}` |
  | Módulo B: suelos | 85 | `Confirmado: FC cambia` |

- **Qué hacer:** déjelos con sus palabras.

---

## 4. Los tres

### 1. Conclusiones (30 min juntos, antes de T10)

Cada uno escribe 2 a 4 frases para la pregunta que más le toca y se las pasa a Tomás. Las preguntas son las
de la introducción, en las líneas 72–82 de `informe/informe.tex`:

| Pregunta | Quién | Secciones de apoyo |
|---|---|---|
| 1. Estructura mínima y qué aporta cada proceso | Mateo | 3.7 y 3.8, M1 frente a M2 y Nash |
| 2. Transferibilidad a la megasequía | Tomás | 3.2 |
| 3. Cuánto restringe el caudal a parámetros y estados | Tomás | 3.5 y 3.6, más el análisis profundo |
| 4. Forzamiento por elevación y suelos | Bryan | 3.3 (M4b), 3.8 y 3.9 |

Sin resultados nuevos: solo lo que ya está en la sección 3.

### 2. Cuaderno de predicciones (10 min cada uno)

1. Abra la página web de la tarea en **el mismo navegador** donde hizo los laboratorios. El cuaderno se
   guarda solo en ese navegador.
2. Use el botón del cuaderno de predicciones (esquina inferior derecha) y descárguelo.
3. Si lo que baja no es PDF, ábralo y guárdelo como PDF con «Imprimir» (Cmd+P o Ctrl+P) y luego «Guardar
   como PDF».
4. Guárdelo como `informe/anexos/cuaderno_<apellido>.pdf`.
5. Haga commit: `git add informe/anexos/cuaderno_<apellido>.pdf`, y luego commit y push.

Si el cuaderno está vacío porque no usó los laboratorios, dígalo en su registro de IA. No invente
predicciones.

**Para incluirlo en el informe (lo hace Tomás cuando estén los tres):**
1. En `informe/informe.tex`, después de la línea 26 (`\usepackage[hidelinks]{hyperref}`), agregue:
   ```latex
   \usepackage{pdfpages}
   ```
2. En la **línea 888** (busque `\pendiente{Cada integrante exporta`), borre el recuadro completo y ponga:
   ```latex
   Cuadernos exportados desde la página de la tarea (§3B.2).
   \includepdf[pages=-,scale=0.85,pagecommand={}]{anexos/cuaderno_arango.pdf}
   \includepdf[pages=-,scale=0.85,pagecommand={}]{anexos/cuaderno_gomez.pdf}
   \includepdf[pages=-,scale=0.85,pagecommand={}]{anexos/cuaderno_salazar.pdf}
   ```
   Los anexos no cuentan para el límite de 35 páginas.

### 3. Sustentación (2 a 3 h cada uno, sin IA)

- Explicar cada rutina de `codigo/modelos.py` y modificarla en vivo, prediciendo el efecto antes de correr.
  Por ejemplo, cambiar el orden entre ET y percolación en HBV, o añadir un flujo.
- Rastrear cualquier cifra de su sección hasta su CSV (fuente al pie de cada tabla).
- Explicar su línea de la auditoría y su cuaderno.
- Ensayar juntos los 10 minutos de exposición.

---

## 5. Lista final (Tomás, antes de armar el ZIP)

- [x] T0: unión de ramas en `main` (`2bc602d`, PR #6).
- [ ] Las tres líneas de la auditoría con texto propio (T1, M4, B6).
- [ ] Ningún comentario `% Recuadro redactado` ni `BORRADOR NO PUBLICADO` en `informe/informe.tex`
      (búsquelos con Ctrl+F).
- [ ] Ningún recuadro naranja en el PDF; en el `.tex`, ningún `\pendiente{` fuera de su definición.
- [ ] `ia/registro_salazar.md` existe y la sección 5.1 lo menciona.
- [ ] Ejemplos 1 y 2 con «Papel del LLM».
- [ ] Tres cuadernos en el anexo B.
- [ ] Anexo A en la página 35 o antes.
- [ ] Sin «??» en el PDF.
- [ ] `python -m pytest -q codigo/pruebas` → 101 pruebas pasan.
- [ ] Auditoría sobre el commit final: 9/9 PASA.
- [ ] PDF copiados como `T3_202602_G01_informe.pdf` y `T3_202602_G01_presentacion.pdf`.
- [ ] `python codigo/armar_zip.py` → ZIP probado desde cero y subido.
