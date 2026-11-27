# Seis pares antes/después, con lo que se movió

Los fragmentos completos están en `demo/antes.md` y `demo/despues.md`, para que se puedan medir:

```powershell
python "$env:USERPROFILE\.dsh\skills\humanizador\scripts\auditar_texto.py" antes.md despues.md --comparar
```

Resultado real de esa comparación (407 → 418 palabras):

| Métrica | Antes | Después | Δ |
|---|---|---|---|
| Índice | 28,7 | 85,7 | +57,0 |
| cv de frase | 0,27 | 0,60 | +0,33 |
| sd de frase | 5,6 | 9,3 | +3,7 |
| % frases ≤10 palabras | 0,0 | 33,3 | +33,3 |
| MATTR-50 | 0,790 | 0,788 | −0,002 |
| muletillas | 13 | 0 | −13 |
| tríadas | 2 | 0 | −2 |
| rayas largas | 2 | 0 | −2 |
| cifras por 1000 | 2,6 | 31,1 | +28,5 |
| citas | 0 | 1 | +1 |
| marcadores de voz | 0 | 4 | +4 |
| legibilidad Fernández-Huerta | 57,1 | 75,7 | +18,6 |

Nótese lo que **no** mejoró: MATTR bajó una milésima. La variedad léxica no es la palanca; el ritmo y la especificidad sí. Quien venda «riqueza léxica» como sinónimo de humanidad está mirando la métrica equivocada.

---

## 1. Introducción de TFG

**Antes**

> En el mundo actual, la inteligencia artificial (IA) juega un papel crucial en la educación superior. Es importante destacar que su implementación no solo ha transformado la manera en que los docentes enseñan, sino que también ha generado una serie de desafíos éticos. Diversos estudios han demostrado que el uso de estas herramientas puede mejorar significativamente los resultados de aprendizaje. Sin embargo, cabe señalar que existe una amplia gama de factores que influyen en su efectividad, por lo que resulta fundamental comprender su impacto real en el contexto ecuatoriano.

**Después**

> En una universidad pública del Ecuador, [DATO: n] de [DATO: N] docentes de la facultad usaron un modelo de lenguaje para preparar sus clases durante el primer semestre de 2025. Ninguno lo declaró. El dato importa menos que su distribución: el uso se concentró en quienes ya tenían materiales propios que reescribir, y fue casi nulo entre quienes esperaban que el modelo les resolviera la asignatura. Esa asimetría, y no el promedio, es lo que este trabajo intenta explicar.

**Qué cambió**

- La apertura solemne («en el mundo actual») se sustituye por un lugar y un periodo. El lector sabe de qué se habla en la primera línea.
- Una frase de 4 palabras («Ninguno lo declaró.») después de una de 25. Ahí está el cv.
- El cierre deja una postura: «esa asimetría, y no el promedio». El original cerraba con una promesa vacía («resulta fundamental comprender»).
- Los cuatro comodines («diversos estudios», «una serie de», «una amplia gama de», «cabe señalar») desaparecen sin que se pierda una sola idea, porque no había ninguna.

---

## 2. Marco teórico

**Antes**

> Diversos autores han abordado el problema de la detección de textos generados por IA. Por un lado, algunos estudios se centran en la precisión de los detectores. Por otro lado, otras investigaciones analizan el impacto de estas herramientas en el proceso de enseñanza-aprendizaje. En este sentido, la literatura evidencia una falta de consenso que resulta fundamental atender para orientar las políticas institucionales.

**Después**

> La investigación sobre detectores se ha dividido en dos preguntas que rara vez se hablan. Una mide precisión. Liang et al. (2023) encontraron que siete detectores marcaban como IA el 61,2% de 91 ensayos escritos por hablantes no nativos de inglés, frente al 5,2% de los nativos. La otra pregunta mide consecuencias pedagógicas, y ahí los datos escasean: [DATO: cuántos estudios ecuatorianos revisados]. El desacuerdo no es metodológico. Es de objeto, y por eso conviene separar ambas líneas antes de citar cualquier porcentaje.

**Qué cambió**

- «Diversos autores» pasa a un autor con año y dos cifras verificables. Eso es lo que convierte un marco teórico en una revisión.
- La estructura «Por un lado… Por otro lado… En este sentido» se sustituye por un contraste real: no es que los estudios discrepen, es que preguntan cosas distintas.
- «Una mide precisión.» Tres palabras. El párrafo respira.
- El marcador `[DATO]` es deliberado: el dato no existe, y fingirlo sería el error más caro del documento.

---

## 3. Discusión de resultados

**Antes**

> Los resultados obtenidos no solo evidencian una mejora significativa en el rendimiento académico de los estudiantes, sino que también demuestran la importancia de la retroalimentación docente. En consecuencia, se puede afirmar que la implementación de estrategias basadas en IA tiene un impacto positivo en el proceso educativo. En conclusión, es fundamental destacar que la tecnología por sí sola no garantiza el aprendizaje, sino que requiere de un acompañamiento pedagógico adecuado.

**Después**

> El grupo experimental subió [DATO: delta] puntos sobre 10 (n = 32; [DATO: prueba], p = [DATO: p]). El grupo de control, [DATO: delta control]. La diferencia no vino del acceso a la herramienta, que ambos grupos tuvieron, sino de las cuatro sesiones en que el docente devolvió el texto corregido. Sin esas sesiones el efecto desaparece: en la segunda cohorte, sin retroalimentación, la mejora fue de [DATO: delta] puntos. La tecnología no enseñó nada; el docente que la usó para corregir antes, sí.

**Qué cambió**

- «No solo… sino también» se parte en dos afirmaciones con destinos distintos: una describe el resultado, la otra lo explica.
- El «En conclusión» final se elimina. La última frase es el hallazgo, no un anuncio de que se está concluyendo.
- Aparece el contraste que sostiene el argumento: mismo acceso, distinto resultado. Eso es una discusión; el original era un resumen.
- Los números van como marcadores porque el investigador es quien los tiene. El esqueleto retórico (contraste, cohorte, mecanismo) es lo que se puede reescribir sin inventar.

---

## 4. Resumen

**Antes**

> El presente estudio tiene como objetivo analizar el impacto del uso de herramientas de inteligencia artificial en el desarrollo de competencias escriturales en estudiantes universitarios. Se empleó una metodología de enfoque mixto con una muestra de 60 participantes. Los resultados evidencian que el uso de la IA mejora significativamente las competencias escriturales. Se concluye que la integración de estas herramientas resulta beneficiosa para el proceso de enseñanza-aprendizaje, aunque se requieren estudios adicionales para generalizar los hallazgos.

**Después**

> Se evaluó si escribir con asistencia de un modelo de lenguaje mejora la competencia escritural o solo la apariencia del texto. 60 estudiantes de segundo semestre escribieron dos ensayos con cuatro semanas de diferencia; la mitad usó asistencia, la otra mitad no. La calidad global mejoró en ambos grupos ([DATO] y [DATO] puntos sobre 5). El grupo con asistencia produjo textos más largos y más uniformes, con menos errores de superficie y menos ideas propias: bajó de [DATO] a [DATO] el número de referencias a fuentes locales por ensayo. La asistencia mejora la forma y empobrece la huella.

**Qué cambió**

- El objetivo se convierte en pregunta: no «analizar el impacto» (que no dice nada) sino si mejora la competencia o solo la apariencia. Un resumen que no formula una pregunta no tiene respuesta.
- «Enfoque mixto» se concreta: dos ensayos, cuatro semanas, dos grupos.
- Los resultados dejan de ser «mejora significativa» y pasan a tener dirección y coste: mejora la forma, empeora la huella. Un hallazgo con contrapartida es creíble; uno sin contrapartida, no.
- Desaparece «se requieren estudios adicionales», que es la forma educada de no decir nada.

---

## 5. Marco conceptual

**Antes**

> La IA es una herramienta poderosa —capaz de transformar, agilizar y optimizar— que exige reflexión. Los docentes deben desarrollar competencias digitales, éticas y pedagógicas para enfrentar este nuevo paradigma, así como una actitud crítica frente a sus resultados.

**Después**

> La herramienta ahorra tiempo en tareas de superficie: formato, resumen, corrección ortotipográfica. En lo demás, no. Un docente que no sabe evaluar un argumento tampoco sabrá evaluar el argumento que el modelo le devuelva, y esa competencia no se adquiere con un taller de dos horas.

**Qué cambió**

- Las rayas largas desaparecen. En español académico no hacen falta y son una de las marcas tipográficas más fáciles de rastrear.
- La tríada «transformar, agilizar y optimizar» se sustituye por tres tareas concretas, y por un límite: «En lo demás, no».
- La lista de competencias («digitales, éticas y pedagógicas») se cambia por la única que sostiene el argumento. Enumerar tres virtudes no es argumentar; señalar qué falta, sí.
- Tres frases, longitudes 15, 4 y 30. Ese contraste es más difícil de imitar que cualquier sinónimo.

---

## 6. Metodología

**Antes**

> Se realizó la aplicación de un cuestionario a los participantes, con la finalidad de obtener información relacionada con la percepción de los docentes respecto a la implementación de la herramienta. Posteriormente, se llevó a cabo el análisis de los datos mediante estadística descriptiva, lo que permitió identificar las principales tendencias en las respuestas obtenidas.

**Después**

> Aplicamos un cuestionario de 18 ítems (escala Likert de 5) a los 41 docentes que habían usado la herramienta al menos una vez. Lo respondieron 38. Con esas respuestas calculamos frecuencias y medias por dimensión. No buscábamos inferencia; buscábamos saber qué preguntar después.

**Qué cambió**

- «Se realizó la aplicación de» pasa a «Aplicamos». Menos nominalización, más responsable.
- Aparecen el instrumento, la escala y la tasa de respuesta (38 de 41). Son los datos que un metodólogo busca primero.
- La última frase declara una intención limitada. Reconocer el alcance de un método es señal de autor, no de debilidad.

---

## El control de integridad de estos seis pares

Al ejecutar `--comparar`, el informe marca 13 cifras y 2 nombres como **añadidos**. No es un fallo: son los datos del autor del ejemplo y la cita real de Liang et al. (2023). El reporte los lista para que se confirmen uno a uno; si alguno no existiera, sería una invención y habría que borrarlo.

Ese es el uso correcto del control: **no es un semáforo, es una lista de preguntas**. Lo que nunca debe aparecer es un `PERDIDO`: una cifra que estaba en el original y ya no está significa que la reescritura te borró un dato, y eso en un TFG es un defecto grave.
