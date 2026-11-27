# 00 · Resumen ejecutivo

**Encargo:** construir el mejor humanizador de texto en español, a partir de un hilo de GitHub y una página de Hugging Face, para reducir la probabilidad de detección por herramientas como Compilatio.

**Versión:** `super_humanizador26` · 27 de noviembre de 2026.

---

## Qué encontré

Las dos fuentes del encargo **no son investigación**. Son publicidad con formato académico:

| Fuente | Qué es | Qué aporta como evidencia |
|---|---|---|
| Hilo `github/orgs/community/discussions/211601` | Anuncio con testimonio personal, precios, descuento `.edu` y porcentajes sin respaldo | Nada verificable |
| Página `huggingface.co/mejor-humanizador-de-ia` | Organización de Hugging Face (gratuita, sin modelo ni datos) que apunta a un DOI | Un puntero |
| DOI `10.6084/m9.figshare.35110504` | Registro de metadatos de **1,4 KB**, un autor, sin datos ni código | Un puntero a otro puntero |
| Zenodo `10.5281/zenodo.24141724` | Preprint de 507 KB que corona a **HumanizeMyPaper**, el producto del hilo; sus 8 «related works» son páginas de marketing en 4 idiomas | Publicidad, no revisión por pares |

El detalle está en [01-fuentes-analizadas.md](01-fuentes-analizadas.md).

## Qué dice la evidencia que sí existe

- Ningún detector es fiable al 100%, y lo admite el propio Compilatio ([fuente](https://support.compilatio.net/hc/fr/articles/17408769118993-Le-d%C3%A9tecteur-d-IA-Compilatio-est-il-fiable)).
- El único test independiente publicado de Compilatio Magister+ encontró que su detección de IA **no superaba el azar** ([HAL](https://hal.science/hal-04578682)).
- Los falsos positivos sobre hablantes no nativos llegan al **61,22%** ([Liang et al., 2023](https://doi.org/10.1016/j.patter.2023.100779)).
- Las 11 herramientas comerciales de humanización **alteran o borran datos verificables en el 35-65% de los documentos** ([arXiv:2611.00359](https://arxiv.org/abs/2611.00359)).
- En español, Turnitin detecta generación pero **no** reescritura: su detección de paráfrasis de IA sólo existe para inglés ([Turnitin](https://helpcenter.turnitin.com/hc/en-us/articles/46468418712461-Why-can-t-I-see-the-AI-writing-detection-report)).

El detalle está en [02-evidencia-sobre-detectores.md](02-evidencia-sobre-detectores.md).

## Qué se construyó

Un protocolo de reescritura con **cuatro palancas y un candado**:

1. **Variación**: dispersión de la longitud de frase y de párrafo.
2. **Especificidad**: cifras, fechas, nombres, citas reales.
3. **Voz**: primera persona de campo, duda, desacuerdo.
4. **Asimetría**: secciones desiguales, sin cierre que resuma.
5. **Candado: integridad**. Cifras, nombres y citas no se tocan, y hay un script que lo verifica.

La diferencia con las herramientas que revisamos no es el porcentaje: es que **este protocolo no te rompe el documento**. Un humanizador comercial mueve el número cambiando la muestra; aquí el control de integridad lista cada dato perdido o añadido.

## Resultado medido

Seis fragmentos típicos de TFG, 407 palabras, reescritos con el protocolo:

| Métrica | Antes | Después |
|---|---|---|
| Índice de variación y especificidad | 28,7 | **85,7** |
| Dispersión de frase (cv) | 0,27 | **0,60** |
| Frases de ≤10 palabras | 0% | **33,3%** |
| Muletillas | 13 | **0** |
| Tríadas | 2 | **0** |
| Rayas largas | 2 | **0** |
| Cifras por 1000 palabras | 2,6 | **31,1** |
| Marcadores de voz | 0 | **4** |

Reproducible: `scripts/auditar_texto.py demo/antes.md demo/despues.md --comparar`. El protocolo de prueba y los fallos encontrados están en [05-pruebas-y-resultados.md](05-pruebas-y-resultados.md).

## Qué no se puede prometer

- **No hay porcentaje garantizado.** Ni esta skill ni ninguna. Los números que circulan por ahí salen de folletos de venta.
- **El índice no es un detector.** Mide variación, variedad y especificidad; no predice Compilatio.
- **Sin datos propios no hay humanización.** La reescritura sólo puede ser tan específica como el material del autor. Sin material, es maquillaje.

## Las cinco decisiones que conviene revisar

1. **No perseguir el score, sino el texto que se sostiene.** Es la apuesta central; si se discute, se discute [aquí](04-diseno-de-la-skill.md).
2. **Candado de integridad obligatorio.** Es lo que ninguna herramienta comercial ofrece, y lo que evita el daño real.
3. **Marcadores de IA puestos en duda.** Varias de las fórmulas «delatoras» son español académico nativo ([03](03-marcadores-en-espanol.md)). Se quitan por relleno, no por detector.
4. **Medir con un script propio** en vez de confiar en impresiones.
5. **Renunciar a la promesa comercial.** Si el usuario quiere un 3% garantizado, esta skill no es lo que busca, y decirlo forma parte del producto.
