# 06 · Registro de cambios y mantenimiento

---

## Versiones

### v1.0 · 27 nov 2026 · primera versión (`humanizador`)

- Protocolo de cuatro pasadas, lista negra de muletillas, seis pares de ejemplo.
- Auditor con 20+ señales, índice 0-100, `--comparar`.
- Instalada en `~/.dsh/skills/humanizador`.

**Problemas detectados:** índice saturado, cabeceras contaminando métricas, sin control de integridad automático.

### v2.0 · 27 nov 2026 · recalibración

- `_band()` / `_ramp()` con salida 0-1 y pesos aplicados después.
- `limpiar()`: fuera cabeceras, separadores y filas de tabla.
- Detección de `tipo: esquema`; el ritmo se excluye y se avisa.
- Con menos de 8 párrafos de prosa, el peso de la simetría se reparte.

### v2.1 · 27 nov 2026 · integridad

- Nuevo `--integridad` y control automático dentro de `--comparar`.
- Extracción de cifras, nombres propios, citas (parentéticas y narrativas) y comillas.
- Etiquetas `PERDIDO` / `ANADIDO` en lugar del ambiguo «REVISAR».
- El propio caso de prueba se corrigió al detectar cifras inventadas por mí (fallo nº 7 de [05](05-pruebas-y-resultados.md)).

### v2.2 · 27 nov 2026 · robustez de lectura

- Segmentación por línea además de por signo: arregla las viñetas de `.docx`.
- Desacentuación 1:1 con `str.translate`: los hallazgos se citan con tildes y los offsets siguen alineados.
- Lector `.docx` con `python-docx`, incluida la primera fila de tablas.
- Aviso explícito en el informe cuando el documento no es prosa.

### v2.6 · 27 nov 2026 · esta versión (`super-humanizador26`)

- **Renombrada** a `super-humanizador26`, que es como se invoca: `/super-humanizador26`.
- **Reubicada** en `C:\deepseek_harness\skills2026\super_humanizador26` como única fuente, con una unión de directorios en `~/.dsh/skills/super-humanizador26`.
- **Estructura nueva**: `analisis/` con siete documentos revisables; `references/` sólo con material de escritura; `demo/` con el caso reproducible.
- La evidencia sale de `references/` y pasa a `analisis/02`, que es donde se revisa.
- `README.md` con mapa y guía de revisión en diez minutos.

### Nota sobre el nombre: guion bajo no es válido

El encargo pedía invocarla como `/super_humanizador26`. DSH valida el campo `name` del frontmatter como kebab-case y **descarta la skill sin aviso** si lleva guion bajo; no aparece en el catálogo y no hay mensaje de error.

Se aisló con sondas el 27/11/2026:

| Carpeta | `name` declarado | Resultado |
|---|---|---|
| `zz-a` | `zz-a` | aparece |
| unión a otra carpeta | `zz-b` | aparece (las uniones se siguen) |
| `zz_c` | `zz_c` | **no aparece** |
| `zz_e` | `zz-e` | aparece (la carpeta puede llevar guion bajo) |
| `zz-f` | `zz_f` | **no aparece** |

Decisión: el nombre declarado es `super-humanizador26` y la carpeta conserva `super_humanizador26`. La diferencia es de un carácter y no afecta a nada excepto a cómo se teclea el comando.

---

## Qué se movió y por qué

| Antes | Ahora | Motivo |
|---|---|---|
| `references/evidencia.md` | `analisis/02-evidencia-sobre-detectores.md` | La evidencia no es material de escritura: es el argumento que hay que poder auditar |
| Un `INFORME.md` suelto en el workspace | `analisis/00` a `analisis/06` | Un informe único no se puede revisar por partes ni actualizar sin reescribirlo entero |
| Copia instalada independiente | Unión de directorios a esta carpeta | Una sola fuente; sin deriva entre versiones |
| `name: humanizador` | `name: super_humanizador26` | Invocación pedida por el usuario |

---

## Cómo proponer un cambio

1. **Si es de criterio** (qué se considera humano, qué se elimina): editar el documento de `analisis/` que corresponda y, si cambia una regla operativa, la [SKILL.md](../SKILL.md).
2. **Si es de umbral** (pesos, mesetas, ventanas): editar `scripts/auditar_texto.py` y **volver a correr el caso de prueba**. Un cambio de umbral sin medición nueva es una regresión silenciosa.
3. **Si es una muletilla nueva**: añadirla a `references/muletillas.md` con su categoría, por qué debilita y qué poner en su lugar. Después, al diccionario `MULETILLAS` del script, en forma **sin tildes y en minúsculas** (el script normaliza así).
4. **Si es una fuente nueva**: añadirla con URL directa y una frase que resuma qué sostiene. Si contradice algo del documento, no borrar lo anterior: añadir el matiz y decir qué queda en duda.

---

## Pendientes conocidos

Ordenados por relación valor/esfuerzo:

1. **Validación externa.** Pedir a tres o cuatro personas que reescriban el mismo fragmento y comparar la dispersión de sus índices. Hoy sólo hay un caso de prueba.
2. **Ampliación del léxico andino.** La lista actual es de español general. Modismos ecuatorianos, quichuismos y fórmulas locales del español andino no están cubiertos.
3. **Detección de citas en normas distintas de APA** (IEEE, Vancouver), hoy sólo se reconocen patrones autor-año.
4. **Modo `--solo-integridad` para documentos largos**, que ya existe, pero sin informe de resumen para `.docx` de más de 50 páginas.
5. **Comparación de dos reescrituras** para elegir la mejor, no sólo original contra reescritura.
6. **Prueba contra un detector real.** No es posible desde este entorno y no debería prometerse sin hacerla.

---

## Estado de las afirmaciones

| Afirmación de la skill | Estado |
|---|---|
| «Las herramientas comerciales alteran datos en 35-65% de los documentos» | Verificada en la fuente ([arXiv:2611.00359](https://arxiv.org/abs/2611.00359)) |
| «Compilatio declara 94-99% y admite que un humano puede escribir como IA» | Verificada en la fuente del fabricante |
| «El test independiente de Compilatio no superó el azar» | Verificada en [HAL](https://hal.science/hal-04578682); un solo estudio, dos modelos de 2023 |
| «Los falsos positivos en no nativos llegan al 61,22%» | Verificada en [Liang et al., 2023](https://doi.org/10.1016/j.patter.2023.100779) |
| «El benchmark de 7 herramientas del hilo es publicidad» | Inferencia a partir de estructura y autoría; argumentada en [01](01-fuentes-analizadas.md), no demostrada |
| «El índice 0-100 mide variación y especificidad» | Definición propia, no validada externamente |
