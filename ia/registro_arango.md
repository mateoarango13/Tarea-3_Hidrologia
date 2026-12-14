# Registro de uso de IA · Mateo Arango (persona A · Modelos)

**Periodo:** del 3 al 13 de diciembre de 2026.
**Última actualización:** 13-dic-2026.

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
| Formato LaTeX | Pasó mi texto a LaTeX (modo matemático, `\ref`, decimales con punto) y lo insertó en el informe, sin cambiar el contenido salvo tres ajustes que le pedí revisar (sección 5) | `informe/informe.tex` |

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

---

## 5. Propuestas rechazadas o corregidas

1. **CN de la microcuenca (corregido).** El primer borrador decía que lo construido tenía CN ≈ 98 y que el grupo C correspondía a «suelos arcillosos tropicales». En la tabla de coberturas, lo construido tiene CN 90 (TR-55, grupo C), y el grupo C es un supuesto, no un dato de suelos. Se corrigió antes de pasarlo al informe.
2. **Frases sin respaldo (corregidas).** El borrador decía «en los 19 años de B» y «el pico llega dos meses antes». No estaban verificadas: se cambiaron por «en todo el bloque B» y por el día de la mitad del caudal (175 frente a 238).
3. **Error de compilación (corregido).** Los porcentajes dentro de modo matemático (`\(-71\,\%\)`) no compilan con babel en español. Se movieron fuera del modo matemático.
4. **Mi redacción frente al borrador.** Reescribí los cuatro contrastes con mis palabras y agregué la comparación con la cobertura glaciar real. Al revisar mi texto, la IA sugirió tres ajustes que acepté:
   - en A1, decir «el reservorio lento L aporta el 94 %» en vez de «el flujo base», porque q_b/q no es el BFI observado;
   - en A3, presentar la incertidumbre por t_c como «comparable a la humedad antecedente», no como «la mayor»;
   - en A4, dejar como inferencia («podría explicar») la relación entre el suelo que no se llena y la ET alta.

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

---

## 6. Mi contribución

- Lectura del enunciado y plan del trabajo; guía y reparto para 4 y luego para 3 integrantes (`GUIA_TAREA3.md`).
- Base de datos de la tarea y su documentación (`datos/`, `codigo/datos/`, `README.md`, `datos/METADATOS.md`).
- Hipótesis A1 (Nash), A2 (M1–M2), A3 (tormentas SCS-CN) y A4 (análisis profundo de M2).
- Análisis y redacción de la interpretación física de esos cuatro contrastes en el informe (a partir de los resultados de los experimentos) y en la presentación.
- Revisión del avance del grupo el 13-dic.
- Auditoría cruzada de la parte de Tomás (A audita a C).
- Código de M1, M2 con nieve, Nash y SCS-CN: lo trabajé con Tomás en su computador y se subió desde su cuenta (`togomezz1`), por eso aparece a su nombre en el historial. La parte que hizo la IA en esas sesiones está declarada en `ia/registro_gomez.md`.
