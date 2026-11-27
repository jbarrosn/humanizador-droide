# 03 · Los marcadores en español: qué está validado y qué no

Esta sección existe porque casi todas las herramientas y guías venden una lista de «palabras de IA» sin decir de dónde sale. Aquí se separa lo medido de lo inventado.

---

## 3.1 Lo que sí está medido

| Hallazgo | Solidez | Fuente |
|---|---|---|
| 17 variables lingüísticas separan autores humanos de GPT-3.5/GPT-4 en un corpus comparable en español | Estudio con corpus y prueba estadística | [RAEL 23, 2024](https://matrix.aesla.org.es/RAEL/article/view/666) |
| El estilo de ChatGPT-4o es distintivo y **persiste tras la traducción** al español | Estudio paralelo EN/PT/ES | [StylGenAI, ACL 2026](https://aclanthology.org/2026.stygenai-1.5.pdf) |
| Riqueza léxica (MATTR/MTLD) y varianza de longitud son las medidas que usa la estilometría forense | Convención metodológica, no umbral | Literatura de estilometría |
| El detector de Compilatio decide «por estilo de escritura» | Declaración del fabricante | [Compilatio](https://support.compilatio.net/hc/fr/articles/17408769118993) |

**Lo que estos trabajos dicen:** hay diferencia **de grupo**. **Lo que no dicen:** que exista un umbral para un texto individual. Confundir ambas cosas es el error de casi todas las guías de «detectar IA».

---

## 3.2 Lo que no está medido (y circula como si lo estuviera)

| Afirmación habitual | Estado real |
|---|---|
| «En conclusión», «cabe señalar», «en el presente estudio» delatan IA | **Falso como marcador.** Son fórmulas **nativas del discurso académico español**, catalogadas en inventarios de corpus ([CLARIAH-GAL / ILG-USC](http://ilg.usc.es/sites/default/files/img/clariah_gal_alonso_ramos.pdf)) |
| «No solo… sino también» es de IA | Sin validación. Es una estructura retórica clásica del español ensayístico |
| «Desempeña un papel crucial» es de IA | Sin validación. Es perífrasis de relleno, y mala escritura, que no es lo mismo |
| La tríada «A, B y C» delata | Heurístico sin validación. El abuso se nota; la presencia, no |
| El guion largo (—) delata | Heurístico sin validación, pero es la marca tipográfica más fácil de contar, y en español académico no hace falta |
| Párrafos de longitud uniforme delatan | Heurístico razonable, sin umbral publicado |
| «Sumérgete», «profundicemos», «desentrañar» | Marcadores de **registro divulgativo**, no de IA. En un TFG no deben aparecer de todos modos |

Fuente de la fila 1: inventario de fórmulas discursivas del español académico (CLARIAH-GAL / ILG-USC).

---

## 3.3 Cómo los usa esta skill

| Marcador | ¿Lo quita? | Por qué |
|---|---|---|
| «Es importante destacar que» | Sí, siempre | Énfasis hueco: anuncia importancia en vez de mostrarla |
| «En conclusión» | Sí, como apertura de párrafo | Anuncia un resumen que el lector ya ve venir. El cierre debe traer el hallazgo, no el anuncio |
| «Una serie de» | Sí | Esconde el número. Si no hay número, hay un hueco que marcar |
| «No solo X sino también Y» | Sí, se parte en dos | Simetría perfecta: dos ideas en una frase, ninguna desarrollada |
| «Cabe señalar» | Sí, salvo dosis mínima justificada | En un artículo de 6.000 palabras, una vez es invisible; cinco es un tic |
| «El presente estudio» | **No** | Es la fórmula del género. Quitarla empeora el texto |
| «Sin embargo», «no obstante» | **No**, si hay contraste real | Es el conector que sí trabaja |
| «En primer lugar / en segundo lugar» | **No**, si hay orden real | Describen estructura, no la decoran |
| «Los resultados muestran» | **No** | Es lo que hace un resultado |

La regla que gobierna la tabla: **se quita lo que no aporta información**. Que además baje el parecido con un corpus de IA es una consecuencia, no el criterio.

---

## 3.4 Por qué merece la pena quitarlas aunque no fueran «de IA»

Tres razones, en orden de importancia:

1. **Ocupan espacio sin decir nada.** «Es importante destacar que los resultados mejoraron» contiene la misma información que «los resultados mejoraron».
2. **Esconden la falta de dato.** «Diversos estudios» y «una serie de factores» son formas de no haber buscado. Al obligar a nombrar, el hueco se hace visible, y eso es bueno: se convierte en una tarea, no en una frase.
3. **Bajan el parecido con el promedio.** Un texto sin plantillas se parece menos a todo el mundo, y por tanto a la media de los modelos. Ese es el efecto secundario que buscamos, no la causa.

---

## 3.5 La línea que esta skill no cruza

- **No siembra errores.** «Humanizar» con faltas o frases rotas es deshonesto, se detecta como incoherencia y empeora el trabajo. Hay guías que lo recomiendan; están equivocadas.
- **No inventa anécdotas.** Si el autor no tiene experiencia de campo, se escribe `[DATO: …]`, no una historia falsa.
- **No imita a una persona concreta.** Es otra forma de falsificación, y además se nota.
- **No convierte en humano un texto vacío.** Un texto sin dato, sin postura y sin fuente sigue siendo vacío con mejor ritmo. Eso se dice al usuario antes de empezar, en el Paso 0 de la skill.

---

## 3.6 Cómo revisar esta sección

Si alguien discute que «en conclusión» sea español nativo y no marca de IA:

1. Abrir el inventario de CLARIAH-GAL y buscar la fórmula.
2. Abrir cualquier manual de escritura académica en español y comprobar que la recomienda.
3. Concluir lo obvio: si la recomienda el manual y la usa el corpus, no puede ser un marcador de IA. Lo que delata es la **densidad**, y contra la densidad se lucha quitando relleno.

Si alguien discute que las listas de muletillas no están validadas: tiene razón, y por eso la [SKILL.md](../SKILL.md) dice explícitamente que se quitan por relleno, no por detector.
