# Humanizador de texto académico en español

**Un droide que reescribe tu TFG sin romper un solo dato.**

Un protocolo de cuatro pasadas y un auditor que verifica, dato por dato, que la reescritura no perdió ni inventó una cifra. No promete un porcentaje en ningún detector, porque nadie puede.

![Licencia MIT](https://img.shields.io/badge/licencia-MIT-0f766e)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-0f766e)
![Sin dependencias](https://img.shields.io/badge/dependencias-stdlib-0f766e)
![Idioma](https://img.shields.io/badge/idioma-espa%C3%B1ol-0f766e)

---

## El problema, en una imagen

![Falsos positivos de siete detectores sobre textos humanos](docs/img/03-falsos-positivos.png)

Mismo idioma, mismos ensayos, mismos detectores. El texto no cambió: cambió quién lo escribió. Si escribes en una segunda lengua, el riesgo no es hipotético.

Y el mercado que promete resolverlo tiene un problema: **las 11 herramientas comerciales de humanización alteran o borran un número, fecha, nombre o cita en el 35-65% de los documentos** que contienen alguno ([arXiv:2611.00359](https://arxiv.org/abs/2611.00359)). Te bajan el porcentaje cambiando la muestra.

Este proyecto hace lo contrario: mueve el estilo y **bloquea** los datos.

---

## Qué hace y qué no

| Sí | No |
|---|---|
| Quita plantillas de relleno y recompone el ritmo | Garantizar un porcentaje en Compilatio, Turnitin ni GPTZero |
| Ancla el texto en cifras, fechas, nombres y citas reales | Inventar datos: si falta algo, escribe `[DATO: …]` |
| Recupera la voz: primera persona de campo, duda, límites | Convertir en humano un texto que no tiene nada que decir |
| **Verifica** que no se perdió ni se añadió un solo dato | Sembrar errores para «parecer humano» |
| Mide la mejora con un script reproducible | Sustituir sinónimos en cadena |

---

## El protocolo

![El protocolo: cuatro pasadas y un candado de integridad](docs/img/01-protocolo.png)

Cuatro pasadas con una obsesión cada una: **plantillas**, **ritmo**, **especificidad**, **voz**. Y un candado que no se negocia: cifras, nombres, fechas y citas no se tocan. El script compara original y reescritura y lista cada dato perdido o añadido.

---

## Resultado medido

![Comparación antes y después en seis métricas](docs/img/02-antes-despues.png)

Seis fragmentos típicos de TFG, 407 palabras, reescritos con el protocolo. Reproducible:

```bash
python scripts/auditar_texto.py demo/antes.md demo/despues.md --comparar
```

Dos cosas que la gráfica no dice y conviene saber: **la variedad léxica no mejoró** (MATTR 0,790 → 0,788), porque no es la palanca; y **esto no se probó contra ningún detector**, porque no hay forma de hacerlo desde aquí. Todo el detalle está en [analisis/05](analisis/05-pruebas-y-resultados.md), incluidos los siete fallos que encontré y corregí durante el desarrollo.

---

## Qué mide el índice

![Pesos de cada dimensión del índice](docs/img/04-pesos.png)

El índice (0-100) no es un detector: mide variación, variedad, plantillas y especificidad. ≥80 sólido · 65-79 aceptable · 50-64 plano · <50 zona LLM. «Plano» es un diagnóstico de estilo, no una acusación. Los pesos y las mesetas están documentados en [analisis/04](analisis/04-diseno-de-la-skill.md) para que se puedan discutir.

---

## Instalación

Es una skill de agente: una carpeta con un `SKILL.md`. Cópiala donde tu agente lea skills.

El repositorio se llama `humanizador-droide`; la skill se instala como `super-humanizador26`, que es el nombre con el que se invoca (DSH exige guiones, no guiones bajos, en el nombre declarado).

**DeepSeek Harness**

```powershell
Copy-Item . "$env:USERPROFILE\.dsh\skills\super-humanizador26" -Recurse
```

**Claude Code / otros agentes que lean `SKILL.md`**

```bash
cp -r . ~/.claude/skills/super-humanizador26
```

**Sin agente, sólo el auditor**

```bash
git clone https://github.com/jbarrosn/humanizador-droide
cd humanizador-droide
python scripts/auditar_texto.py mi_tfg.docx
```

El auditor usa sólo la biblioteca estándar. Para `.docx` necesita `python-docx`; si no está, exporta a `.txt`.

---

## Uso

```bash
# diagnóstico de un documento
python scripts/auditar_texto.py mi_tfg.docx

# umbrales de artículo de revista
python scripts/auditar_texto.py articulo.md --estricto

# comparación antes/después + control de integridad
python scripts/auditar_texto.py antes.md despues.md --comparar

# sólo integridad: ¿qué cifras, nombres o citas desaparecieron?
python scripts/auditar_texto.py antes.docx despues.docx --integridad
```

Con `--json` devuelve todo para encadenar con otros scripts.

En la sesión del agente: `/super-humanizador26 sobre mi_tfg.docx`.

---

## Estructura

```
super-humanizador26/
├── SKILL.md              lo que hay que hacer (se carga al invocar)
├── analisis/             el porqué, con fuentes: 7 documentos
├── references/           lista negra de ~90 fórmulas · 6 pares antes/después
├── scripts/              auditor + control de integridad
├── demo/                 el caso de prueba reproducible
└── docs/                 gráficas y el script que las genera
```

---

## El análisis detrás

Lo que hace útil a este repo no es el script: es que documenta por qué hace lo que hace, y qué no sabe.

| Documento | Qué encontrarás |
|---|---|
| [00 · Resumen ejecutivo](analisis/00-resumen-ejecutivo.md) | Qué se encontró, qué se construyó, qué no se promete |
| [01 · Fuentes analizadas](analisis/01-fuentes-analizadas.md) | Cómo se desmonta un «benchmark» promocional, registro por registro |
| [02 · Evidencia sobre detectores](analisis/02-evidencia-sobre-detectores.md) | Qué se sabe y con qué solidez, con fuente por afirmación |
| [03 · Marcadores en español](analisis/03-marcadores-en-espanol.md) | Qué está validado y qué es humo |
| [04 · Diseño](analisis/04-diseno-de-la-skill.md) | Las decisiones y las alternativas descartadas |
| [05 · Pruebas y resultados](analisis/05-pruebas-y-resultados.md) | Mediciones, límites y los fallos corregidos |
| [06 · Registro de cambios](analisis/06-registro-de-cambios.md) | Versiones y estado de cada afirmación |

---

## Preguntas frecuentes

**¿Esto hace que mi texto pase Compilatio?**
No lo sabemos, y quien te diga que sí te está vendiendo algo. El único test independiente publicado de Compilatio Magister+ encontró que su detección de IA **no superaba el azar** en 86 documentos ([HAL](https://hal.science/hal-04578682)), pero no existe ningún estudio que mida el efecto de una reescritura humana competente. Lo que sí controlas: que el texto afirme cosas verificables y que puedas defender cada párrafo.

**¿Me cambia las cifras?**
No. Y no es una promesa: `--integridad` compara cifras, nombres, citas y comillas entre original y reescritura, y lista cada `PERDIDO` o `ANADIDO`.

**¿Sirve para Word?**
Sí, `.docx` directamente (con `python-docx`). También `.md`, `.txt` y entrada estándar.

**¿Y si me acusan igual?**
Un reporte de detector es un indicio, no una prueba. Lo que decide un comité es el expediente de autoría: versiones fechadas, datos, instrumentos, el correo a tu tutor. La [SKILL.md](SKILL.md) explica qué guardar y qué decir.

---

## Proyecto hermano

Esto trabaja la **superficie** del texto. Para el **fondo** de la escritura narrativa (qué se cuenta, desde dónde, con qué decisiones), está [**escritura-narrativa-humana**](https://github.com/jbarrosn/escritura-narrativa-humana): 37 reglas derivadas de StoryScope (COLM 2026) para que un cuento no parezca escrito por el promedio de cinco modelos.

Se complementan: aquel no puede arreglar un párrafo que no dice nada, y este no puede arreglar una historia mal concebida.

---

## Si te sirvió

<div align="center">

Este proyecto es libre, sin publicidad y sin registro.<br>
Si te ahorró tiempo:

<br>

[![Invitame un café](https://img.shields.io/badge/Invitame_un_caf%C3%A9-0f766e?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/BarrosNaranjo)

<br>

<sub>No hace falta. El código va a estar igual.</sub>

</div>

---

## Licencia

MIT. Se puede usar, copiar, modificar y distribuir citando la fuente. Ver [LICENSE](LICENSE).

## Nota sobre terceros

Este repositorio menciona por su nombre herramientas comerciales y sistemas de detección (Compilatio, Turnitin, GPTZero, HumanizeMyPaper, Phrasly) con fines de **análisis y crítica**. No existe afiliación, patrocinio ni relación comercial con ninguna de ellas.

Las afirmaciones sobre sus productos se apoyan en fuentes públicas enlazadas y en la documentación de los propios fabricantes. Son opinión fundamentada sobre la calidad de la evidencia disponible, no imputaciones de fraude ni de conducta ilegal. Donde el repositorio califica un estudio de «promocional», lo hace describiendo su estructura editorial (autoría única, registro de metadatos, ausencia de revisión por pares), no la veracidad de sus cifras.

Si representas a alguna de estas organizaciones y consideras que un dato es incorrecto, abre un issue: se revisa y se corrige con la misma trazabilidad que todo lo demás.

El nombre «droide» se usa en su sentido genérico del español («autómata»). Este proyecto no tiene relación con Lucasfilm, Disney ni la saga Star Wars.

## Uso responsable

Herramienta para escribir mejor un trabajo propio. No sirve para apropiarse del trabajo de otro ni para ocultar que no se hizo. Si tu institución exige declarar el uso de IA, decláralo: es más barato que discutir un porcentaje.
