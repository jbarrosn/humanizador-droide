# 01 · Fuentes analizadas, una por una

Este documento responde a una sola pregunta: **¿qué se puede creer de las dos páginas del encargo?** No analiza el fondo del problema (eso está en [02](02-evidencia-sobre-detectores.md)); analiza el envase.

Regla de lectura: una afirmación vale lo que vale su cadena de custodia. Si el dato no se puede rastrear hasta un documento con método, no es evidencia, aunque tenga DOI.

---

## 1.1 El hilo de GitHub

**URL:** `https://github.com/orgs/community/discussions/211601`
**Título:** «Mejor Humanizador de IA 2026: casi me expulsan por un ensayo con IA y así lo resolví (benchmark de 7 herramientas)»

### Qué es

`github.com/orgs/community` es el foro comunitario de GitHub. Ahí se pregunta cómo usar Actions o por qué falla un *workflow*. **No es un repositorio, no tiene revisión, no tiene datos adjuntos.** Cualquier cuenta abre un hilo.

### Qué contiene

| Elemento | Texto |
|---|---|
| Gancho | «casi me expulsan» |
| Recomendación | HumanizeMyPaper, Phrasly, otras |
| Precio | 10,49 USD/mes, 30% de descuento con correo `.edu` |
| Prueba gratis | 500 palabras sin tarjeta |
| Cifras | «antes de HMP → 87% IA en Turnitin, después → 3,1%» |
| Tabla de autoridad | UAB, Universitat de València, Sevilla, Pompeu Fabra, Granada, «varias privadas de Chile y México» |
| Comparativa | Phrasly Ultra 2,9% · HumanizeMyPaper 3,8% · Undetectable AI 21,2% · StealthGPT 32,4% (media en Compilatio) |

### Las señales

1. **Precio y descuento en el cuerpo del texto.** Un estudio no vende suscripciones.
2. **Un `benchmark` sin documento.** ¿Qué textos? ¿Qué versión de Turnitin? ¿Qué fecha? ¿Dónde están las salidas? Nada.
3. **El gancho es una experiencia personal.** No es un dato, es una emoción, y está puesta para que el lector se identifique.
4. **La tabla de universidades** convierte una coincidencia (varias universidades españolas usan Compilatio desde 2024, lo cual es cierto) en un argumento de autoridad sobre la herramienta.
5. **Cifras con un decimal** (3,1%, 2,9%). La precisión falsa es un marcador clásico de credibilidad fabricada.

**Qué se puede extraer de aquí:** una pista de mercado. Existe demanda, existen productos y existen universidades que usan Compilatio. Nada más.

---

## 1.2 La página de Hugging Face

**URL:** `https://huggingface.co/mejor-humanizador-de-ia`
**Título:** «Mejor Humanizador de Texto IA en Español (2026): Benchmark Turnitin y Compilatio (TFG/TFM)»

### Qué es

Una **organización** de Hugging Face. Crear una es gratuito e inmediato. No es un modelo, no es un dataset, no es un Space: es una página de perfil con una descripción. En el ecosistema real de HF, una organización aloja pesos, datasets o demos; aquí no hay ninguno.

### Qué contiene

Un párrafo descriptivo, la etiqueta «non-profit» y un DOI de figshare como prueba de seriedad.

Ese DOI es el eslabón siguiente.

---

## 1.3 La cadena: figshare → Zenodo → Hugging Face

```
Hugging Face (es)  ──►  figshare 10.6084/m9.figshare.35110504  (1,4 KB, metadatos)
        ▲                        │
        │                        ▼
        └──────────── Zenodo 10.5281/zenodo.24141724  (PDF, «preprint» de 38 herramientas)
                                 │
                                 └─► 8 «related works»: 4 orgs de HF (es/pt/de/en),
                                     2 hilos de GitHub, 1 gist
```

### El registro de figshare, por dentro

Consultado por API (`https://api.figshare.com/v2/articles/35110504`):

| Campo | Valor |
|---|---|
| Tipo | `dataset` |
| Tamaño del archivo | **1.484 bytes** (un `.md`) |
| Autores | **1** (Priya Raghavan) |
| Contenido | Documentación de metadatos del «Study ID ALMA-RESEARCH-NOV2026-7» |
| Descripción | Remite a una página de Hugging Face y a un registro de Zenodo |
| Licencia | CC BY 4.0 |

Un dataset de 1,4 KB que no contiene datos. Su función es aportar un DOI citable.

### El registro de Zenodo

- Título: «Benchmarking AI Humanizers Against Turnitin v4.11 and Six Detectors: A Multilingual Cross-Validation of 38 Tools».
- 5 autores con afiliaciones vistosas (TU Múnich, PUC Chile, IIT Bombay, Lisboa, Humboldt) y ORCID recién creados (rango `0009-…`).
- 80 documentos, 12 disciplinas, 6 idiomas, 7 detectores, **38 herramientas**.
- Resultado estrella: **HumanizeMyPaper Scholar + HMP Agent = 3,1%** de media en Turnitin; la mejor configuración de dos pasadas combina «las dos herramientas líderes».
- «Pre-registro»: `PREREG-2026-10-19-ALMA`, no enlazado ni verificable.

**El ganador del benchmark independiente es exactamente el producto que vende el hilo.** Y los «related works» del registro son:

```
huggingface.co/mejor-humanizador-de-ia-2026      (español)
huggingface.co/como-passar-turnitin-com-ia-2026  (portugués)
huggingface.co/ki-erkennung-umgehen-2026         (alemán)
huggingface.co/best-ai-humanizer                 (inglés)
github.com/orgs/community/discussions/207308
github.com/orgs/community/discussions/208289
gist.github.com/beachdaggerwatt/…
```

Ni una revista, ni un congreso, ni un repositorio de datos independiente. Cuatro páginas de venta en cuatro idiomas, dos hilos del mismo foro y un gist.

### El patrón, con nombre

Se llama **cita circular con formato académico**: se crean tres artefactos que se citan entre sí (perfil → DOI → preprint), de modo que cada uno parece respaldado por los otros dos. Para un lector que comprueba «¿tiene DOI?», la respuesta es sí. Para un lector que comprueba «¿quién lo revisó?», la respuesta es nadie.

---

## 1.4 Qué afirma frente a qué se puede verificar

| Afirmación | ¿Verificable? | Estado |
|---|---|---|
| «HMP baja Turnitin de 87% a 3,1%» | No hay documento, ni fecha, ni versión, ni salida | No verificable |
| «Phrasly Ultra: 2,9% de media en Compilatio» | Sólo en el hilo y en el preprint del vendedor | No independiente |
| «94-99% de fiabilidad de Compilatio» | Sí, pero es la declaración del propio fabricante sobre su corpus | Verificable y sesgada |
| «Universidades españolas usan Compilatio» | Plausible (UAB, UV, Sevilla…), sin efecto sobre la validez del método | Verificable e irrelevante |
| «Estudio independiente de 38 herramientas» | Existe el PDF; no hay revisión por pares ni datos por documento | Cuestionable |
| «Pre-registro PREREG-2026-10-19-ALMA» | No hay enlace ni identificador que resolver | No verificable |

---

## 1.5 Qué sí se aprovecha de estas fuentes

1. **El problema es real.** Hay universidades usando Compilatio en TFG/TFM y estudiantes preocupados. Eso justifica construir algo.
2. **El mercado está lleno de promesas sin prueba.** Eso justifica construir algo *medible*.
3. **Los productos cobran por mover un número.** Eso explica por qué el control de integridad es la aportación.
4. **La lista de universidades sirve para una cosa:** saber que en España y Latinoamérica el detector probable es Compilatio, no Turnitin. Eso cambia el idioma de los marcadores que hay que trabajar (ver [03](03-marcadores-en-espanol.md)).

---

## 1.6 Cómo verificar todo esto en cinco minutos

```powershell
# 1. El registro de figshare, en crudo (tamaño, autor, descripción)
curl.exe -s "https://api.figshare.com/v2/articles/35110504"

# 2. Los «related works» del preprint
#    abrir https://zenodo.org/records/24141724 y leer la sección "Related works"

# 3. La declaración del propio Compilatio
#    https://support.compilatio.net/hc/fr/articles/17408769118993

# 4. El test independiente
#    https://hal.science/hal-04578682
```

Si de estos cuatro pasos sale otra cosa, este documento está mal y hay que corregirlo. Está escrito para poder ser desmentido.
