# Registro de uso de IA · Mateo Arango (persona A · Modelos)

**Periodo:** del 3 al 14 de diciembre de 2026.
**Última actualización:** 14-dic-2026.

Este registro sigue lo que pide §3B.4:
- herramientas y versiones;
- instrucciones principales;
- qué delegué;
- qué verifiqué y cómo;
- propuestas que rechacé o corregí;
- mi contribución.

Cada integrante lleva su propio registro. Este es solo el mío; los de Tomás y Bryan están en `ia/`.

---

## 1. Herramientas y versiones

| Herramienta | Versión o modelo | Uso |
|---|---|---|
| Claude Code (Anthropic), app de escritorio para Windows, pestaña Code | Modelo Claude Opus 5.5 (`claude-opus-5-5`) | Lectura del enunciado, organización del trabajo, base de datos, explicaciones de teoría, revisión del repositorio y apoyo en la redacción de la interpretación de A1–A4 |
| Python | 3.13, entorno virtual `C:\Users\Lenovo\venvs\hidro_t3` | Scripts de datos (`codigo/datos/`), pruebas y auditoría |
| Git | Git para Windows y GitHub Desktop | Historial. Yo hice los push; la IA solo hacía commits locales. |
| LaTeX | MiKTeX (`pdflatex`, `latexmk`) | Compilación del informe y la presentación |

---

## 2. Instrucciones principales que le di a la IA

Resumidas y en orden:

1. **3-dic:** leer la carpeta y el enunciado de la tarea, y proponer un paso a paso y un reparto entre 4 integrantes. Revisar Python y Git y subir la guía, solo con commit (el push lo hacía yo).
2. **4-dic:** dejar lista la base de datos, con datos de las tareas anteriores y descargas solo de fuentes confiables (CAMELS-CL, CR2MET, DEM, coberturas).
3. **11-dic:** replantear roles y calendario para 3 integrantes, porque un compañero salió del grupo.
4. **11–12-dic:** darme el contexto de la tarea y la teoría de M1, la nieve grado-día, HBV (M2), M4a/M4b y Nash **antes** de programar, para entender las ecuaciones del enunciado.
5. **13-dic:**
   - revisar lo que el grupo subió (pruebas, auditoría, orden de hipótesis y resultados frente a la compilación del informe);
   - ayudarme a redactar la interpretación de mis contrastes (A1–A4);
   - ayudarme con este registro;
   - redactar los recuadros pendientes del resto del informe y de la presentación, y corregir los nombres de la auditoría cruzada.
6. **14-dic:**
   - explicarme qué es el cuaderno de predicciones y cómo funcionan los laboratorios de la página (sin darme las respuestas de la autoverificación: solo pistas);
   - revisar qué subió Tomás en sus commits del 13 y 14-dic;
   - completar en mi ejemplo socrático cómo contribuyó la IA (§3A.6), con lo que yo le dije;
   - auditar lo nuevo de Tomás (equifinalidad «opción b» y cifras corregidas) y actualizar este registro.
   - unir a `main` las ramas de Tomás (sus commits del 14-dic por la tarde) y reparar los comandos LaTeX dañados en su consolidación, que dejaban párrafos sin imprimir y marcas de conflicto;
   - pasar mi cuaderno exportado al anexo del informe, proponerme los mensajes de mis cuatro diapositivas (los elegí yo entre la versión anterior y la propuesta) y unificar mi línea de la auditoría con la revisión del 14-dic;
   - convertir la presentación en un HTML interactivo autocontenido, como el de la Tarea 2, que sirviera de apoyo para exponer y para abordar cada tema.

---

## 3. Qué delegué

| Tarea | Qué hizo la IA | Dónde quedó |
|---|---|---|
| Plan y reparto | Propuso la guía de trabajo, el reparto y el calendario (primero para 4 personas y después para 3) | `GUIA_TAREA3.md` (`98f8aef`, `6ec6e23`) |
| Base de datos | Escribió y corrió los scripts que reúnen los insumos de T1/T2, las unidades de elevación y los forzamientos; documentó las fuentes | `codigo/datos/`, `datos/`, `datos/METADATOS.md` (`0540938`) |
| Teoría | Explicó las ecuaciones de M1, nieve, HBV, M4 y Nash con el enunciado | (conversación; sin archivo) |
| Revisión del avance | Corrió las 101 pruebas y la auditoría (9/9), compiló el informe y listó lo pendiente | (conversación; no cambió el repositorio) |
| Apoyo en la interpretación de A1–A4 | Preparó un borrador inicial de referencia a partir de las tablas de `informe/tablas/` y `resultados/`. **No es el texto del informe:** la redacción final la escribí yo (ver abajo). | `informe/informe.tex` (secciones de Nash, tormentas, comparación M1–M2 y análisis profundo de M2) |
| Resto de los recuadros del informe y la presentación | El 13-dic, por falta de tiempo, le pedí que redactara los recuadros que no eran míos (introducción, error corregido, balance, C1, M4b, firmas, sensibilidad, equifinalidad, B1, B3, conclusiones y uso de IA) a partir de las tablas y CSV, y los mensajes de las diapositivas. También le pedí que pusiera los nombres en la auditoría cruzada. Queda declarado en la sección «Uso de IA» del informe. | `informe/informe.tex`, `informe/presentacion.tex`, `auditoria/resultados_auditoria.md` (`9c559f9`) |
| Auditoría de lo nuevo de Tomás (14-dic) | A mi pedido, verificó los commits de Tomás del 13 y 14-dic: corrió pruebas y auditoría en un clon limpio, reprodujo el script de perfiles de equifinalidad y recalculó las cifras corregidas desde los CSV (sección 4) | (conversación; no cambió el repositorio) |
| Integración del 14-dic (tarde) | Unió a `main` la rama de Tomás dos veces: reparó 23 comandos LaTeX dañados (`\t%}` en vez de `\,\%`, que comentaba el resto del párrafo) y, en la segunda, descartó las marcas `=======` y los párrafos duplicados con unidades erróneas (`d³/s`, `+ d`). Pasó mi cuaderno a LaTeX con `cuadernos()` en `informe/generar_tablas_y_anexos.py`. | `informe/informe.tex`, `informe/anexos/`, `informe/presentacion.tex`, `auditoria/resultados_auditoria.md` |
| Exposición interactiva en HTML (14-dic) | Escribió el generador y la plantilla: 21 diapositivas con las figuras de `figuras/`, gráficos interactivos que leen los resultados ya calculados (vuelve a simular las soluciones V1 sin recalibrar), notas del expositor y preguntas probables. Los títulos de mis diapositivas son los mensajes que yo elegí; las cifras salen del informe y los CSV. | `informe/T3_202602_G01_presentacion.html`, `informe/presentacion_html/` (`3a504f7`) |
| Formato LaTeX | Pasó mi texto a LaTeX (modo matemático, `\ref`, decimales con punto) y lo insertó en el informe, sin cambiar el contenido salvo tres ajustes que le pedí revisar (sección 5) | `informe/informe.tex` |

Lo que la IA redactó el 13-dic sobre la equifinalidad (recuadro y ejemplo socrático 2) **ya no se publica**: Tomás lo dejó comentado el 14-dic y lo reemplaza con su propio texto.

**Lo que no delegué** (§3B.1):
- las hipótesis A1–A4, que escribí antes de ver los resultados;
- **la redacción y el análisis de los cuatro contrastes del informe.** Tomé los resultados que arrojaron los experimentos (tablas y series de `resultados/`), los contrasté con cada predicción de A1–A4 y escribí el texto final con mis palabras. Usé el borrador de la IA solo como referencia de qué números mirar;
- la decisión de qué interpretación queda en el informe;
- lo que agregué por mi cuenta al análisis, por ejemplo la relación del «glaciar ficticio» de U5 con la cobertura glaciar real de la cuenca (7.2 % según CAMELS-CL, 8.1 % según GLIMS).

**Sobre el autor de los commits de A1–A4.** Las hipótesis A1–A4 las trabajé con Tomás Gómez en su computador el 12-dic, antes de correr los experimentos, y se subieron desde su cuenta (`togomezz1`, commit `c2be6ff`, 21:06). Por eso aparecen a su nombre en el historial. Las plantillas de hipótesis y el uso de IA en esa sesión están declarados en `ia/registro_gomez.md`.

---

## 4. Qué verifiqué y cómo

- **Base de datos:**
  - Comparé la escorrentía y la P media con las de la Tarea 2.
  - Revisé el cambio de CR2MET v2.0 a v2.5: P sube de ~805 a ~1025 mm/año y Q/P baja de ~0.90 a ~0.70. Por eso la ET de cierre pasa de 92 a 312 mm/año.
- **Núcleo:**
  - Las 101 pruebas pasan.
  - La auditoría de los nueve riesgos da 9/9 PASA.
  - El informe compila.
- **Mi análisis de A1–A4:** comprobé cada afirmación y cada número de mi texto contra las tablas del informe.
  - **Nash:** `tab:nash`.
  - **Tormentas:** `tab:tormentas`.
  - **M1–M2:** `tab:comparaciones`, `tab:firmas` y `tab:parametros`.
  - **Almacenamientos de M2:** `tab:episodios_M2` y `tab:tau`.
  - Además, la serie `resultados/analisis_profundo/series_M2.csv.gz`, para el SWE de la banda U5 y la transición de 2008.
- **CN de la microcuenca:**
  - Comprobé el CN de 80.42 con `datos/insumos/modulo_c/coberturas_C.csv`: 0.514·90 + 0.470·70 + 0.016·79 ≈ 80.4.
- **Auditoría de lo nuevo de Tomás (14-dic, commits `79f88d1`, `56c387f`, `2bc602d`, `0a82cdb`):**
  - En un clon limpio del repositorio: 101 pruebas pasan y la auditoría da 9/9 PASA (riesgos 2, 3 y 8 incluidos: métricas recalculadas iguales en las 11 soluciones, máscaras sin superposición, rangos anteriores a las calibraciones).
  - `codigo/experimentos/perfiles_equifinalidad.py` reproduce exactamente sus cinco CSV de `resultados/equifinalidad/perfiles/`.
  - El análisis con δ = 0.20 usa la misma muestra LHS que el del protocolo (42 804 conjuntos válidos, mismas métricas): 0 aceptables con δ = 0.05 (mejor NSE en A 0.760) y 37 con δ = 0.20. En el informe queda declarado como elegido después de ver la muestra.
  - Cifras que corrigió, recalculadas desde los CSV: recesión de 2011 con q_r = 0 y q_b = 41.7 mm (los 22.2 mm de U percolan a L); SWE máximo de U5 2592 mm en 1981 y 3988 mm en 1987 (M2) y 2785 mm en 1981 (M4b); q/P 0.694 en A y 0.697 en B; ET natural 312.3 − 140.7 ≈ 172 mm/año; KGE de M2 calibrado con KGE 0.884. Todas coinciden.
- **Exposición en HTML (14-dic):** la IA comprobó que el NSE recalculado en B desde las series exportadas coincide con el informe (M1 −0.064, M2 0.797, M4a 0.790), que los balances del episodio de creciente dan lo mismo que en A4 (387 frente a 472 mm, q_b 64 %, ΔSWE −543 mm), cotejó las demás cifras contra `informe.tex` y los CSV, y recorrió las 21 diapositivas en el navegador sin errores. Me queda repasarla yo antes de exponer.

---

## 5. Propuestas rechazadas o corregidas

1. **CN de la microcuenca (corregido).** El primer borrador decía que lo construido tenía CN ≈ 98 y que el grupo C correspondía a «suelos arcillosos tropicales». En la tabla de coberturas, lo construido tiene CN 90 (TR-55, grupo C), y el grupo C es un supuesto, no un dato de suelos. Se corrigió antes de pasarlo al informe.
2. **Frases sin respaldo (corregidas).** El borrador decía «en los 19 años de B» y «el pico llega dos meses antes». No estaban verificadas: se cambiaron por «en todo el bloque B» y por el día de la mitad del caudal (175 frente a 238).
3. **Error de compilación (corregido).** Los porcentajes dentro de modo matemático (`\(-71\,\%\)`) no compilan con babel en español. Se movieron fuera del modo matemático.
4. **Mi redacción frente al borrador.** Reescribí los cuatro contrastes con mis palabras y agregué la comparación con la cobertura glaciar real. Al revisar mi texto, la IA sugirió tres ajustes que acepté:
   - en A1, decir «el reservorio lento L aporta el 94 %» en vez de «el flujo base», porque q_b/q no es el BFI observado;
   - en A3, presentar la incertidumbre por t_c como «comparable a la humedad antecedente», no como «la mayor»;
   - en A4, dejar como inferencia («podría explicar») la relación entre el suelo que no se llena y la ET alta.

5. **Cifras corregidas por Tomás (14-dic).** En su revisión contra los CSV cambió dos cifras de mi contraste A4 y una del recuadro de balance (redactado por la IA). Las acepto después de recalcularlas (sección 4):
   - A4, recesión de 2011: L aporta todo el caudal (q_r = 0), no el 65 %. Yo había leído los 22.2 mm que entran a U como caudal rápido, pero percolan a L;
   - A4, SWE máximo de U5: se cuenta desde 1981 (2592 mm), porque 1979–1980 es calentamiento;
   - balance: q/P pasa de 0.69 en A a 0.70 en B (antes 0.70 y 0.71).

**Aceptado tras revisarlo** (13-dic): estuve de acuerdo con la interpretación de los cuatro bloques.
- Nash es redundante con U.
- Fallé la predicción de la tormenta de 6 h (+53 %).
- M1 pierde volumen por ET al retener el agua unos 400 días.
- La creciente la sostiene L, no U.
- En U5 se forma un «glaciar ficticio».

Dos afirmaciones del texto son **inferencias, no evidencia**, y así quedaron escritas:
- que el error dominante del modelo está en la nieve;
- que el «glaciar ficticio» se debe a TT y CFMAX únicos para todas las bandas.

**Ejemplo socrático (§3A.6) · tormenta de 6 h adelantada:**
- **Hipótesis inicial (A3):** con la misma T, la tormenta de 6 h tendría más volumen, pero un pico similar o menor que la de 1 h, porque la lluvia está más repartida.
- **Evidencia:** el pico fue 22.0 frente a 14.4 m³/s (+53 %).
- **Conclusión:** cuando llega el bloque más intenso (hora 1.5), la lluvia anterior ya satisfizo \(I_a\) y llenó parte de \(S\), así que ese bloque se convierte en escorrentía con mucha más eficiencia. El reparto de la lluvia no reduce el pico; el orden de los bloques importa más.
- **Cómo contribuyó el LLM:** hablé con la IA sobre por qué el pico salió mayor de lo que predije. Cuestionó mi idea del reparto uniforme y me pidió contrastar \(I_a\) y \(S\) antes y después del bloque intenso; acepté ese chequeo de la secuencia, descarté un error numérico y comprobé la explicación con los resultados de las tormentas (`tab:tormentas`) antes de aceptarla.

---

## 6. Mi contribución

- Lectura del enunciado y plan del trabajo; guía y reparto para 4 y luego para 3 integrantes (`GUIA_TAREA3.md`).
- Base de datos de la tarea y su documentación (`datos/`, `codigo/datos/`, `README.md`, `datos/METADATOS.md`).
- Hipótesis A1 (Nash), A2 (M1–M2), A3 (tormentas SCS-CN) y A4 (análisis profundo de M2).
- Análisis y redacción de la interpretación física de esos cuatro contrastes en el informe (a partir de los resultados de los experimentos) y en la presentación.
- Revisión del avance del grupo el 13-dic.
- Auditoría cruzada de la parte de Tomás (A audita a C; riesgos 2, 3 y 8), y revisión de lo que agregó el 13 y 14-dic (sección 4).
- Código de M1, M2 con nieve, Nash y SCS-CN: lo trabajé con Tomás en su computador y se subió desde su cuenta (`togomezz1`), por eso aparece a su nombre en el historial. La parte que hizo la IA en esas sesiones está declarada en `ia/registro_gomez.md`.
