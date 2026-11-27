---
name: super-humanizador26
description: "Reescribe un texto en español para que se lea como escrito por una persona y no por un modelo: desmonta plantillas, recompone el ritmo de frase y párrafo, ancla datos verificables y recupera la voz del autor, sin tocar cifras, nombres ni citas. Incluye auditor métrico, control de integridad de datos, modo TFG/TFM y protocolo de autoría para responder a un reporte de Compilatio o Turnitin. v26."
whenToUse: El usuario pide humanizar, naturalizar o desmarcar un texto, o quiere que un trabajo suyo (TFG, TFM, artículo, material docente) no parezca generado por IA; también cuando revisa un texto y sospecha que suena a modelo, o cuando pregunta cómo responder a un reporte de detector.
user-invocable: true
---

# super-humanizador26

Versión 26 · se invoca como `/super-humanizador26`.

> **Rutas.** Todos los comandos de este archivo son relativos a la carpeta de la skill. Si el agente te informa su directorio base, resuelve contra él; si no, usa la ruta donde copiaste esta carpeta.

El porqué de cada decisión está en `analisis/`; empieza por `analisis/00-resumen-ejecutivo.md`.

## La idea en una línea

Un texto no suena humano porque use palabras raras: suena humano porque **alguien tomó decisiones concretas** (qué dato pone, qué frase deja corta, qué afirma sin red, qué no explica). Un modelo, por defecto, toma las decisiones promedio. El trabajo no es camuflar; es devolverle al texto las decisiones.

Por eso esta skill tiene cuatro palancas y un candado:

| Palanca | Qué cambia | Efecto medible |
|---|---|---|
| **Variación** | longitud de frase y de párrafo, arranques, ritmo | sube la dispersión (cv de frase 0,27 → 0,60) |
| **Especificidad** | cifras, fechas, nombres, lugares, citas reales | sube datos por 1000 palabras |
| **Voz** | primera persona de campo, duda, desacuerdo, límites | aparecen marcadores de autor |
| **Asimetría** | secciones y párrafos desiguales, sin cierre que resuma | baja la simetría |
| **Candado: integridad** | cifras, nombres, fechas y citas **no se tocan** | 0 pérdidas |

La última fila no es negociable y es la diferencia real con las herramientas comerciales: un auditor independiente encontró que **las 11 herramientas comerciales de humanización alteraron o eliminaron al menos un número, fecha, nombre o cita en el 35-65% de los documentos** que contenían alguno ([arXiv:2611.00359](https://arxiv.org/abs/2611.00359)). Un TFG con la muestra cambiada de 86 a 84 sujetos es un fraude, no una mejora de estilo.

## Antes de prometer nada: qué se puede y qué no

Léelo una vez y dilo con claridad si el usuario pregunta por porcentajes.

- **Ningún detector es fiable al 100%**, y lo dice el propio fabricante. Compilatio declara 94-99% de fiabilidad y <1% de falsos positivos sobre ~7.400 textos, y a la vez advierte que «puede ocurrir que un humano tenga un estilo similar al de una IA» y que sus cifras **no son comparables** con las de otros proveedores ([Compilatio](https://support.compilatio.net/hc/fr/articles/17408769118993-Le-d%C3%A9tecteur-d-IA-Compilatio-est-il-fiable)).
- **Un test independiente de Compilatio Magister+ fue duro**: con 86 documentos (humanos, GPT-4, Claude 2), detectó el 100% de los escritos humanos como humanos pero su detección de IA **no superó el azar**, con más de 10 errores por acierto (Dessus & Seyve, 2024, [HAL](https://hal.science/hal-04578682)).
- **Los detectores se caen con la paráfrasis**: DIPPER baja la detección de 70,3% a 4,6% a igual tasa de falsos positivos ([NeurIPS 2023](https://arxiv.org/abs/2303.13408)); RAID concluye que se engañan con facilidad y que sus falsos positivos por defecto son «peligrosamente altos» ([ACL 2024](https://aclanthology.org/2024.acl-long.674/)).
- **Y el sesgo es real**: 91 ensayos TOEFL de humanos recibieron 61,2% de falsos positivos de frente a 5,2% en nativos ([Liang et al., *Patterns*, 2023](https://doi.org/10.1016/j.patter.2023.100779)). Escribir en una segunda lengua ya te pone en riesgo.
- **El reporte de Turnitin en español detecta generación, no humanización**: su detección de paráfrasis de IA solo existe para inglés ([Turnitin](https://helpcenter.turnitin.com/hc/en-us/articles/46468418712461-Why-can-t-I-see-the-AI-writing-detection-report)).

Conclusión operativa: **no prometas un score**. Promete un texto que se sostiene solo, con datos verificables y decisiones de autor, y que además puntúa mejor en las métricas que sí controlamos. Si alguien ofrece «3% garantizado», está vendiendo humo o está dispuesto a romperte el documento. El caso del hilo de GitHub que originó esta skill está desmontado en `analisis/01-fuentes-analizadas.md`.

## Paso 0: inventario de activos (no lo saltes)

Una reescritura no puede ser más específica que el material del que dispone. Antes de tocar una coma, pide o localiza:

1. **Datos propios**: muestra, fechas, cifras de tu institución, resultados de tu aula, respuestas de tu encuesta.
2. **Fuentes reales**: los PDF que ya leíste, con autor y año. Si no hay, no se inventan.
3. **Experiencia de campo**: qué viste, qué te sorprendió, qué no funcionó, qué te discutieron en el claustro.
4. **Postura**: qué defiendes y contra quién. Un texto sin adversario intelectual es un texto sin autor.
5. **Restricciones**: normas APA 7, extensión, secciones obligatorias, voz institucional.

Si el inventario está vacío, **detente y dilo**: «puedo mejorar el ritmo y quitar plantillas, pero sin datos tuyos el texto seguirá sonando a modelo porque no afirma nada que solo tú puedas afirmar». Humanizar sin material es maquillaje, y el maquillaje se cae en la primera pregunta del tribunal.

## Paso 1: diagnóstico

```powershell
python "scripts/auditar_texto.py" "ruta\al\texto.md"
```

Acepta `.md`, `.txt` y `.docx` (con python-docx), o `-` para stdin. `--json` devuelve todo; `--estricto` aplica umbrales de artículo de revista.

Mira cinco números y no te disperses:

| Señal | Zona LLM | Objetivo | Qué significa |
|---|---|---|---|
| `palabras_por_oracion_cv` | < 0,32 | 0,42-0,60 | todo mide lo mismo |
| `pct_frases_cortas_le10` | < 8% | 14-35% | no hay frases que respiren |
| `parrafos_cv` | < 0,30 | 0,40-0,60 | párrafos clonados |
| `muletillas_por_1000` | > 2 | 0 | plantillas de relleno |
| `parrafos_con_conector_pct` | > 30% | < 15% | cada párrafo abre con «Además,» |

Dos avisos de lectura:

- **Con menos de 8 párrafos de prosa, la simetría de párrafo no es interpretable** y el auditor la ignora. No persigas un `parrafos_cv` alto en un texto de seis párrafos.
- **Si el documento es una lista o una tabla, el auditor lo detecta** y avisa: no calcula ritmo de prosa, porque no lo hay. En ese caso trabaja solo con plantillas y especificidad.

El índice global es orientativo (0-100): ≥80 sólido, 65-79 aceptable, 50-64 **plano**, <50 zona LLM. «Plano» no es una acusación, es un diagnóstico de estilo. **No es un detector**: mide variación, variedad y especificidad, nada más. Los pesos y las mesetas están documentados en `analisis/04-diseno-de-la-skill.md` para que se puedan discutir.

## Paso 2: las cuatro pasadas

Trabaja en este orden. Cada pasada tiene una sola obsesión; mezclarlas produce textos peores.

### Pasada 1 — Desmontar plantillas

Caza las fórmulas de `references/muletillas.md`. Regla general:

- **Muletilla de énfasis hueco** («es importante destacar que», «cabe señalar», «resulta crucial»): se borra y se deja la afirmación desnuda. Si al borrarla la frase pierde sentido, es que no decía nada.
- **Conector de arranque** («Además,», «Asimismo,», «Por otro lado,»): bórralo y deja que el contenido conecte. Si no conecta, el problema es de orden de las ideas, no de conector.
- **Comodín de cantidad** («una serie de», «diversos estudios», «una amplia gama de»): se sustituye por el número o el nombre. Si no lo tienes, es un hueco a marcar, no a rellenar.
- **Cierre que resume** («En conclusión,», «En definitiva,»): fuera. Un texto académico cierra con el hallazgo o con la limitación, no con un resumen de lo ya dicho.
- **«No solo X sino también Y»**: parte en dos afirmaciones de longitud distinta. Casi siempre una de las dos es la que importa.
- **Rayas largas (—)**: a comas, paréntesis o punto. Son la marca tipográfica más reconocible del registro LLM en español.

Ojo con el celo: «el presente estudio», «sin embargo» o «los resultados muestran» son español académico nativo y **no se tocan**. La frontera está en `analisis/03-marcadores-en-espanol.md`.

### Pasada 2 — Recomponer el ritmo

Esto es lo que más mueve la aguja y lo que casi nadie hace bien.

- **Alterna 6 y 45 palabras.** Una idea simple merece una frase de siete palabras. Una idea con condiciones merece cuarenta y cinco. La media no importa; la **desviación** sí.
- **Mata la tríada.** Si hay tres elementos en enumeración, deja dos o cuatro. El tres perfecto es la firma del promedio estadístico.
- **Rompe el párrafo simétrico.** Deja uno de una sola frase, y otro de nueve líneas. Un párrafo de una frase, bien puesto, hace más por la credibilidad que veinte sinónimos.
- **Varía el arranque.** Si tres párrafos consecutivos empiezan con un sustantivo abstracto («La implementación…», «La evidencia…», «La literatura…»), cambia dos por una fecha, un nombre propio o una cifra.
- **Sube la legibilidad donde puedas**: verbo conjugado en lugar de nominalización («se realizó un análisis» → «analizamos»), una idea por oración.

### Pasada 3 — Anclar especificidad

Sustituye abstracción por huella. Cada párrafo debería tener al menos **un anclaje**: una cifra, una fecha, un lugar, un autor con año, una norma, un instrumento.

- «diversos autores señalan» → «Dessus y Seyve (2024) probaron 86 documentos y…»
- «en el contexto ecuatoriano» → «en una universidad pública del Ecuador, entre marzo y julio de 2025, con 41 docentes…»
- «los estudiantes mejoraron» → «la nota media del grupo experimental subió [DATO] puntos sobre 10 (n = [DATO]; prueba t pareada, p = [DATO])»

**Prohibido inventar.** Si el dato no existe, escribe `[DATO: …]` o `[VERIFICAR: …]` y dilo al final. Un marcador visible es honesto; una cifra falsa es una bomba de relojería en la defensa.

### Pasada 4 — Restaurar la voz

Tres movimientos, sin sobreactuar:

1. **Primera persona de campo, no de opinión**: «lo que observé en el aula», «no logramos replicar», «me equivoqué al suponer». La opinión sin evidencia suena a relleno; la observación concreta suena a autor.
2. **Atenuación calibrada**: «probablemente», «en este caso», «no descarto», «los datos no permiten afirmar». Un modelo rara vez se compromete; un autor sí, y también reconoce lo que no sabe.
3. **Adversario**: nombra la posición que discutes. «La lectura habitual es X. Los datos de este estudio apuntan a lo contrario» vale más que diez «por otra parte».

## Paso 3: verificación

```powershell
python "scripts/auditar_texto.py" antes.md despues.md --comparar
```

`--comparar` imprime las dos auditorías, la tabla de delta y el **control de integridad**: qué cifras, nombres propios, citas y comillas desaparecieron (`PERDIDO`) o aparecieron (`ANADIDO`). Se puede ejecutar solo con `--integridad`.

Cómo leer el control de integridad:

- Un `PERDIDO` es un dato que la reescritura borró. En un trabajo académico es un defecto grave: recupéralo.
- Un `ANADIDO` es un dato que no estaba. Si es tuyo y está verificado, se queda; si no, se borra. La cita real que añadas a propósito también sale aquí, y se confirma, no se ignora.

Puertas de calidad antes de entregar:

- [ ] Índice ≥ 72 (≥ 78 con `--estricto`), y **cada dimensión** por encima de 55.
- [ ] `muletillas_total` = 0, salvo las que sobrevivan con justificación explícita.
- [ ] `guiones_largos` = 0.
- [ ] **Integridad**: 0 `PERDIDO`. Los `ANADIDO` revisados uno a uno contra tus datos.
- [ ] **Prueba de lectura en voz alta**: lee el texto. Si te quedas sin aire en dos frases seguidas, o si te aburre en el tercer párrafo, vuelve a la pasada 2.
- [ ] **Prueba del tribunal**: por cada párrafo, pregúntate «¿qué me preguntarían aquí?». Si no hay nada que preguntar, el párrafo no aporta.

## Modo académico (TFG/TFM, artículo, ponencia)

Además de lo anterior:

- **Las citas no se reescriben por estética.** Una cita textual va entre comillas y con página; una paráfrasis mantiene el sentido exacto del autor citado. Cambiar «aumenta» por «incrementa» en una paráfrasis puede cambiar el matiz de lo que el autor dijo.
- **APA 7 no se toca**: autor, año, página, DOI. Si el script marca un párrafo con citas densas como «baja especificidad», ignóralo: las citas ya son anclaje.
- **Secciones desiguales**: no todas las subsecciones merecen la misma extensión. Un marco teórico de tres páginas y una discusión de seis es normal; cinco secciones de exactamente 900 palabras no.
- **La discusión no repite resultados.** Interpreta, compara, limita. Ahí es donde se nota si hay autor.
- **Limitaciones explícitas**: muestra pequeña, sesgo de conveniencia, un solo contexto. Un modelo tiende a inflar la validez; un autor conoce sus grietas y las escribe.

## Si el usuario pide «que pase el detector»

Responde con esto, sin sermón y sin negarte a trabajar:

1. **No es controlable**: nadie puede garantizar un porcentaje, y los números que circulan por ahí vienen de folletos de venta, no de estudios. El «benchmark de 7 herramientas» que motivó esta skill es publicidad con formato académico: `analisis/01-fuentes-analizadas.md` lo demuestra registro por registro.
2. **Lo que sí controlas**: que el texto no tenga la huella del promedio, que afirme cosas verificables, que las cifras estén intactas y que tú puedas defender cada párrafo.
3. **Lo que te protege de verdad** si te acusan: el expediente de autoría. Ver abajo.

## Expediente de autoría (esto es lo que gana una acusación)

Un reporte de detector es un indicio, no una prueba. Lo que decide un comité es si puedes demostrar que el trabajo es tuyo. Guarda, mientras escribes:

- **Historial de versiones** con fechas (Word, Google Docs o Git). Un documento con 40 revisiones a lo largo de tres meses es un argumento; un archivo creado el día anterior, no.
- **Notas de campo, matrices de datos, instrumentos** (cuestionario, consentimientos, salidas de SPSS/R).
- **Capturas de las conversaciones con IA** si la usaste, y la declaración de uso que pida tu institución (UNED y Tec de Monterrey exigen declaración explícita; la UB pide supervisión humana y declaración).
- **El correo al tutor** con el esquema inicial, aunque sea malo. Es la prueba más barata y la más convincente.

Marco institucional útil para citar: la UOC sostiene que los detectores «solo indican un porcentaje de probabilidad y no pueden utilizarse como prueba concluyente» ([UOC](https://openaccess.uoc.edu/bitstream/10609/147853/2/Recomendaciones%20para%20prevenir%20malas%20practicas_ES.pdf)). Ese es el argumento, no la huida.

## Qué no hacer nunca

- **No inventar** datos, autores, años, páginas, normativa ni experiencias personales.
- **No sembrar errores** («humanizar» con faltas o frases rotas): es deshonesto, se detecta como incoherencia y empobrece el trabajo.
- **No cambiar sinónimos en cadena**. Sube la perplejidad y rompe las colocaciones: sale prosa de diccionario de sinónimos, que se lee peor que el original.
- **No imitar el estilo de una persona concreta** ni de un autor que el usuario admire: es otra forma de falsificación.
- **No aplicar todo a un texto corto.** Un correo o un resumen de 150 palabras no necesitan cuatro pasadas; necesitan dos frases buenas.
- **No entregar el texto sin decir qué se cambió.** Cierra con una nota breve: qué se reescribió, qué marcadores quedaron para el autor y qué cifras se verificaron.

## Mapa de la skill

```
super-humanizador26/
├── SKILL.md                  este archivo: lo que hay que hacer
├── README.md                 qué es y cómo se instala
├── analisis/
│   ├── 00-resumen-ejecutivo.md      qué se encontró y qué se construyó
│   ├── 01-fuentes-analizadas.md     desmontaje del hilo y del «benchmark»
│   ├── 02-evidencia-sobre-detectores.md  qué se sabe, con fuentes
│   ├── 03-marcadores-en-espanol.md  qué está validado y qué es humo
│   ├── 04-diseno-de-la-skill.md     por qué la skill es así
│   ├── 05-pruebas-y-resultados.md   mediciones y fallos corregidos
│   └── 06-registro-de-cambios.md    versiones y pendientes
├── references/
│   ├── muletillas.md         lista negra (~90 fórmulas) con sustitutos
│   └── ejemplos.md           seis pares antes/después comentados
├── scripts/
│   └── auditar_texto.py      auditor + control de integridad
├── demo/
│   ├── antes.md              caso de prueba
│   └── despues.md            el mismo, reescrito
└── docs/
    ├── gen_charts.py         genera las gráficas del README
    └── img/                  las cuatro gráficas
```

## Entregable

Devuelve, en este orden: (1) el texto reescrito completo, listo para pegar; (2) la tabla de delta del auditor; (3) la lista de marcadores `[DATO]`/`[VERIFICAR]` que el autor debe resolver; (4) una nota de tres líneas con las decisiones tomadas. Nada de explicar la teoría dentro del documento.

## Relación con otras skills

`escritura-narrativa-humana` trabaja las decisiones de fondo en ficción y ensayo (qué historia se cuenta, desde dónde, con qué personajes). Esta trabaja la superficie y la verificabilidad del texto académico. Se pueden usar juntas: aquella decide el contenido, esta lo hace defendible.
