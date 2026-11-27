# 02 · Qué se sabe de los detectores (y con qué solidez)

Cada afirmación lleva su fuente. Lo que no la tiene está marcado como **sin respaldo**.

---

## 2.1 Cómo detecta un sistema

| Mecanismo | Idea | Fuente |
|---|---|---|
| **Perplejidad / burstiness** | Se puntúa la probabilidad media de los tokens; el texto de máquina es más predecible y más uniforme en longitud de frase | Base de GPTZero; formalización en [DetectGPT](https://arxiv.org/abs/2301.11305) |
| **Curvatura de la probabilidad** | El texto generado vive en regiones de curvatura negativa: se perturba el pasaje y se mide la caída (AUROC 0,95 frente a 0,81 del mejor baseline zero-shot) | [DetectGPT, ICML 2023](https://arxiv.org/abs/2301.11305) |
| **Clasificador entrenado** | Un modelo supervisado aprende estilo contra un corpus de humanos y de IA | Es lo que declara Compilatio; base de [RAID](https://aclanthology.org/2024.acl-long.674/) |
| **Marca de agua** | El proveedor sesga el muestreo hacia un vocabulario «verde» y luego lo verifica con un test estadístico | [Kirchenbauer et al.](https://arxiv.org/abs/2301.10226); [SynthID-Text, *Nature* 2024](https://www.nature.com/articles/s41586-024-08025-4) |
| **Ratio perplejidad / cross-perplexity** | Compara el texto con la salida de un modelo de referencia | [Binoculars](https://arxiv.org/abs/2401.12070) |

**Consecuencia para el diseño:** una reescritura humana no lleva marca de agua, y los clasificadores se entrenan mayormente con generaciones *sin* reescritura. Ahí está el margen real. **No** está en cambiar sinónimos, que es lo que hace la mayoría de las herramientas.

---

## 2.2 Compilatio: declaración contra medición

### Lo que declara

- Modelo de lenguaje propio que decide **por estilo de escritura**, multilingüe (español incluido).
- Versión 4.6.2 desde octubre de 2026.
- **94-99% de fiabilidad** y **falsos positivos < 1%**, medidos sobre ~7.400 textos (3.700 humanos / 3.700 IA) en más de 35 lenguas, con prompts simples y sin consignas de estilo.
- Y en la misma página: «puede ocurrir que un humano tenga un estilo similar al de una inteligencia artificial», «ningún detector es 100% fiable», y las tasas entre proveedores **no son comparables**.
- El análisis de documentos mixtos es «herramienta de ayuda a la decisión», no un score de rendimiento.

Fuente: [support.compilatio.net](https://support.compilatio.net/hc/fr/articles/17408769118993-Le-d%C3%A9tecteur-d-IA-Compilatio-est-il-fiable)

### Lo que se midió

El único test independiente publicado que localicé:

- **86 documentos**: escritos por humanos, por GPT-4 y por Claude 2 / 2.1, con composiciones cercanas a las académicas.
- Resultado: detectó el **100%** de los escritos humanos como humanos.
- Pero su detección de IA **no fue mejor que el azar**, y el F1 indica **más de 10 errores por cada acierto**.
- Los autores lo relacionan con la decisión de varias universidades estadounidenses de desactivar la detección.

Fuente: [Dessus & Seyve, 2024, HAL](https://hal.science/hal-04578682)

### Cómo conciliar ambas cosas sin hacer trampa

No se contradicen del todo: el test independiente usó dos modelos de 2023 y textos cortos; el fabricante usa su propio corpus y sus propios prompts. Lo defendible es:

> Las cifras de fiabilidad dependen del corpus, y el corpus del fabricante no es el tuyo.

Lo que **no** es defendible es citar 94-99% como si fuera una propiedad universal del sistema, ni citar 3,1% como si fuera un resultado reproducible.

---

## 2.3 Turnitin y el español

| Hecho | Fuente |
|---|---|
| Marca sólo cuando está «98% seguro» | [Purdue, citando a Turnitin](https://www.purdue.edu/online/turnitin-adding-ai-writing-detection-but-instructors-should-use-it-with-caution/) |
| Desde julio de 2024 **no muestra puntuaciones entre 1% y 19%** para evitar falsos positivos | [release notes](https://guides.turnitin.com/hc/en-us/articles/28294949544717-AI-writing-detection-model) |
| Incorporó detección de «AI bypasser tools» (agosto 2025) y de «AI word spinner» (diciembre 2023) | [release notes](https://guides.turnitin.com/hc/en-us/articles/28294949544717-AI-writing-detection-model) |
| Su detección de **paráfrasis de IA** sólo existe para inglés | [help center](https://helpcenter.turnitin.com/hc/en-us/articles/46468418712461-Why-can-t-I-see-the-AI-writing-detection-report) |
| No publica cómo de precisos son realmente sus scores | [Langara, 2025](https://iweb.langara.ca/edtech/files/2026/02/Turnitin_AI_Detection_Accuracy-Sept2025.pdf) |

**Consecuencia para el español:** el reporte detecta generación, no humanización. Eso no significa que reescribir no sirva; significa que el mecanismo que penaliza la reescritura (clasificador entrenado en paráfrasis) está menos desarrollado en español que en inglés.

---

## 2.4 Falsos positivos y sesgo

- **91 ensayos TOEFL escritos por humanos** recibieron de media **61,22% de falsos positivos** con siete detectores, frente a **5,19%** en ensayos de nativos; en el **19,78%** de los casos los siete coincidieron en acusar. [Liang et al., *Patterns* 4(7):100779, 2023](https://doi.org/10.1016/j.patter.2023.100779)
- **RAID** (6,2 millones de generaciones, 11 modelos, 8 dominios, 11 ataques): los detectores «se engañan fácilmente» con paráfrasis, cambios de muestreo y modelos no vistos; los falsos positivos por defecto de los sistemas abiertos son «peligrosamente altos». [ACL 2024](https://aclanthology.org/2024.acl-long.674/)
- **DIPPER**: un parafraseador de 11B baja la detección de DetectGPT de **70,3% a 4,6%** a igual tasa de falsos positivos, sin cambiar el significado. [NeurIPS 2023](https://arxiv.org/abs/2303.13408)
- Sobre la imposibilidad de detectores «fuertes» y de marcas de agua robustas: [ICML 2024](https://dl.acm.org/doi/10.5555/3692070.3694499)

**Consecuencia:** escribir en una segunda lengua te pone en riesgo estructural. Muchos de los usuarios de esta skill son exactamente esos hablantes. El problema no es que su texto «parezca IA»: es que su texto es más regular, y los clasificadores castigan la regularidad.

---

## 2.5 Las herramientas comerciales de humanización

El dato que decidió el diseño de esta skill:

> Auditoría independiente del ciclo de octubre de 2026 sobre **11 herramientas comerciales**: todas alteraron o eliminaron al menos un número, fecha, nombre o cita en el **35-65%** de los documentos que contenían alguno. Contando sólo cifras y nombres, 10 de 11 alteraron algo en ≥20% de los documentos. Retención de datos y evasión **no** correlacionan (ρ = −0,46; IC 95% −0,65 a 0,08).

Y además:

- Un modelo juez zero-shot separa originales humanos de reescrituras humanizadas con AUROC 0,864, pero llama «IA» al **24% de los originales humanos**.
- Ante reescrituras de 2026, los detectores de perplejidad quedan **por debajo del azar** (AUROC 0,37 y 0,39).

Fuente: [arXiv:2611.00359](https://arxiv.org/abs/2611.00359)

**Lectura:** el humanizador comercial típico mueve el número **cambiando el documento**. Eso no es mejorar el estilo, es crear un problema nuevo. De ahí el candado de integridad y el control automático de cifras, nombres y citas.

---

## 2.6 Los «marcadores de IA» en español

Esto se trata aparte en [03-marcadores-en-espanol.md](03-marcadores-en-espanol.md), porque es donde más humo se vende.

---

## 2.7 Qué implica todo esto para el diseño

| Evidencia | Decisión en la skill |
|---|---|
| Los clasificadores castigan regularidad | Palanca 1: variación de frase y párrafo, medida con cv |
| La paráfrasis hunde la detección pero también el contenido | No se reescribe por sinonimia; se reescribe por estructura y dato |
| Las herramientas comerciales corrompen datos | Candado de integridad con verificación automática |
| Los detectores no son prueba | Sección de expediente de autoría y guion para responder a una acusación |
| El sesgo contra no nativos es enorme | La skill no promete «pasar», promete escribir mejor: eso también protege al hablante no nativo |
| Compilatio reconoce que un humano puede escribir como una IA | El objetivo es el texto, no el detector; y se dice en voz alta |

---

## 2.8 Lo que no está establecido

Para que nadie cite esta skill como si supiera más de lo que sabe:

- **No hay estudio que mida** cuánto baja Compilatio con una reescritura hecha por un humano competente. El único dato cercano es cualitativo, en Dessus & Seyve: revisar un documento (por máquina o por humano) lo hace más difícil de detectar.
- **No hay umbrales calibrados** de riqueza léxica o de varianza para español académico. Los papers reportan diferencias de grupo, no reglas individuales.
- **No hay validación psicométrica** de las listas de «muletillas de IA» que circulan. Esta skill las usa por su efecto en la calidad, no porque estén validadas como detector.
- **El índice del auditor no está validado contra ningún detector.** Es una herramienta de mejora, no de predicción.
