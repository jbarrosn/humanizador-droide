# 04 · Diseño: por qué la skill es así

Este documento justifica las decisiones. Si algo hay que cambiar, se cambia aquí primero y luego en la [SKILL.md](../SKILL.md).

---

## 4.1 El problema, formulado bien

La petición literal era «reducir la probabilidad de detección». Formulada así, la solución aparente es un cambiador de sinónimos: alto riesgo, resultado incierto y daño colateral (datos alterados).

La formulación que adopté:

> Un texto se lee como humano cuando contiene decisiones que un modelo no toma por defecto: qué dato pone, qué frase deja corta, qué afirma sin red, qué no explica. Trabajar sobre esas decisiones mejora el texto **y**, como efecto secundario, lo aleja del promedio con el que se entrenan los clasificadores.

Ventaja: el objetivo es verificable sin depender de ningún detector. Desventaja: no se puede prometer un porcentaje. Se acepta.

---

## 4.2 Las cuatro palancas y el candado

| Palanca | Qué se toca | Señal medible | Por qué funciona |
|---|---|---|---|
| **Variación** | Longitud de frase y párrafo, arranques | `cv` de frase, `% frases ≤10`, `cv` de párrafo | Los clasificadores y la perplejidad castigan la regularidad; la varianza es la regularidad más fácil de romper sin tocar el contenido |
| **Especificidad** | Cifras, fechas, nombres, citas, instrumentos | `cifras_por_1000`, `citas` | Un dato concreto no es predecible desde el contexto; la abstracción sí |
| **Voz** | Primera persona de campo, duda, desacuerdo, límites | `marcadores_voz` | Un modelo tiende a la tercera persona neutra y a la certeza; un autor se compromete y se equivoca |
| **Asimetría** | Secciones desiguales, sin cierre que resuma | `parrafos_cv`, `% párrafos de una frase` | La estructura simétrica es plantilla; la estructura desigual es decisión |
| **Candado** | Cifras, nombres, citas, comillas | `PERDIDO` / `ANADIDO` | Es el daño real que hacen las herramientas comerciales (35-65% de los documentos) |

**Por qué el candado va último en la tabla pero primero en la lista de comprobación:** porque un dato alterado invalida todo lo demás. Un texto perfecto con la muestra cambiada es un fraude, no una mejora.

---

## 4.3 El índice: qué mide y qué no

### Composición

| Dimensión | Peso | Qué mira |
|---|---|---|
| Ritmo | 0,30 | cv de frase, % de frases cortas, cv de párrafo, % de párrafos de una frase |
| Léxico | 0,18 | MATTR-50, nominalizaciones por 100 palabras, longitud media de palabra |
| Plantillas | 0,32 | muletillas por 1000, tríadas, conectores de arranque, 5-gramas repetidos, rayas |
| Especificidad | 0,14 | cifras por 1000, citas por 1000, marcadores de voz |
| Voz | 0,06 | marcadores de primera persona de campo |

### Decisiones de calibración

1. **Funciones de meseta, no rampas.** Cada señal tiene una zona buena con techo y suelo. Antes de la primera versión, una rampa mal escalada saturaba todo a 100; se corrigió con `_band(x, plena_ini, plena_fin, cero_ini, cero_fin)` (ver [05](05-pruebas-y-resultados.md), fallo nº 1).
2. **El léxico pesa poco a propósito.** MATTR apenas distingue humano de IA (en la demo: 0,790 → 0,788, una bajada). Darle peso habría movido el índice sin mover la calidad.
3. **Plantillas pesa mucho** porque es la señal más limpia y la más fácil de corregir.
4. **Umbrales de artículo con `--estricto`**: el margen se estrecha un 10% y se exigen más datos.
5. **Documentos que no son prosa**: si más del 25% de las líneas son viñetas o la media de párrafo baja de 25 palabras, el script marca `tipo: esquema`, avisa y **excluye el ritmo** del índice. Medir ritmo en una tabla es inventar.
6. **Menos de 8 párrafos de prosa**: la simetría de párrafo no es interpretable y su peso se reparte entre las otras señales.

### Lo que el índice no es

- No es un detector de IA.
- No está validado contra Compilatio ni Turnitin.
- No distingue «escrito por un humano» de «escrito por un humano aburrido». Un texto plano puede puntuar 60 y ser auténtico.

Por eso el veredicto se llama **plano**, no «sospechoso».

---

## 4.4 Alternativas descartadas

| Alternativa | Por qué se descartó |
|---|---|
| **Cambio de sinónimos** | Sube la perplejidad y rompe colocaciones: sale prosa de diccionario de sinónimos, que se lee peor que el original |
| **Sembrar errores** | Deshonesto, detectable como incoherencia, y empobrece el trabajo. Hay guías que lo aconsejan; están equivocadas |
| **Reescribir con otro modelo** | Reproduce el mismo registro con otro vocabulario. Además destruye datos con probabilidad alta (35-65%) |
| **Prometer «modo indetectable»** | No es controlable. Venderlo es el negocio del hilo de GitHub que analizamos |
| **Un detector propio** | Construir un clasificador para «saber si pasas» requeriría el corpus objetivo. No lo tenemos, y uno malo sería peor que ninguno |
| **Ajuste fino de estilo** | Desproporcionado para el problema, y no resuelve la integridad de datos |
| **Añadir anécdotas inventadas** | Convierte un problema de estilo en un problema de fraude |

---

## 4.5 Arquitectura de archivos

```
super_humanizador26/
├── SKILL.md              ← instrucciones operativas; se carga en cada uso
├── README.md             ← mapa y guía de revisión (no se carga)
├── analisis/             ← el porqué, para revisar (no se carga)
├── references/           ← material de consulta durante el trabajo
├── scripts/              ← el instrumento de medida
└── demo/                 ← el caso de prueba reproducible
```

**Por qué `SKILL.md` no lo contiene todo:** el cuerpo se carga en contexto en cada invocación. Cada párrafo de teoría ahí es un párrafo que no cabe en el trabajo real. La regla que apliqué: `SKILL.md` sólo lleva lo que hay que hacer, en orden; el porqué vive en `analisis/` y se lee bajo demanda.

**Por qué `analisis/` es legible por humanos:** si el usuario discute una decisión, quiere el argumento y las fuentes, no el prompt.

---

## 4.6 Decisiones de implementación del auditor

| Decisión | Motivo |
|---|---|
| **Desacentuación 1:1** (`str.translate`) | `unicodedata` normaliza y cambia la longitud, y entonces los índices del hallazgo no apuntan al texto original. Con un mapa 1:1, el hallazgo se cita literal con sus tildes |
| **Segmentación por línea + por signo** | En `.docx` cada viñeta llega como línea; sin cortar por salto, una lista entera se leía como una sola frase de 268 palabras |
| **Protección de abreviaturas** («et al.», «EE. UU.») | Sin esto, «Liang et al. (2023)» se parte en dos oraciones y se pierde la cita |
| **Cabeceras Markdown y filas de tabla fuera del análisis** | Contaminaban cifras, párrafos y segmentación (fallo nº 2, ver [05](05-pruebas-y-resultados.md)) |
| **Filtro de párrafos de prosa (≥12 palabras)** | Los títulos y rótulos no son párrafos |
| **Integridad por conjuntos, no por posición** | Al reescribir cambia el orden; lo que importa es si el dato sigue existiendo |
| **`--json`** | Permite encadenar el auditor con otros scripts sin parsear texto |
| **Salida sólo ASCII en el informe** | La consola de Windows en español rompe los acentos y las barras Unicode |

---

## 4.7 Riesgos conocidos del diseño

| Riesgo | Mitigación |
|---|---|
| El usuario persigue el índice y escribe peor | Cuatro puertas de calidad, dos de ellas cualitativas (lectura en voz alta, prueba del tribunal) |
| La reescritura inventa datos para subir especificidad | Marcador `[DATO]` obligatorio + control de integridad + regla explícita de no inventar |
| El texto se vuelve telegráfico | La meseta de `% frases cortas` penaliza pasar de 38% |
| Falsa sensación de seguridad | Tres avisos explícitos: no es detector, no predice, no garantiza |
| Deriva entre esta copia y la instalada | La instalada es una unión de directorios a esta carpeta (una sola fuente) |
