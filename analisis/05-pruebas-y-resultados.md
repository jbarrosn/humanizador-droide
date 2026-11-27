# 05 · Pruebas, resultados y fallos encontrados

Todo lo de aquí es reproducible con los archivos del repositorio. Si un número no cuadra, esta sección es la que hay que corregir.

---

## 5.1 Protocolo de prueba

1. **Caso de prueba construido:** seis fragmentos típicos de TFG (introducción, marco teórico, discusión, resumen, marco conceptual, metodología), 407 palabras, escritos con el registro que produce un modelo por defecto. Archivo: `demo/antes.md`.
2. **Reescritura con el protocolo:** cuatro pasadas, sin datos inventados (los que faltan van como `[DATO: …]`). Archivo: `demo/despues.md`.
3. **Medición:** `scripts/auditar_texto.py antes.md despues.md --comparar`.
4. **Validación cruzada:** ejecución sobre documentos reales del entorno (`.docx` de 4.467 palabras, `.md` de 1.979) para detectar sobreajuste a mi propio estilo.

---

## 5.2 Resultado del caso de prueba

407 → 418 palabras.

| Métrica | Antes | Después | Δ |
|---|---|---|---|
| Índice global | 28,7 | 85,7 | +57,0 |
| cv de frase | 0,27 | 0,60 | +0,33 |
| sd de frase | 5,6 | 9,3 | +3,7 |
| % frases ≤10 palabras | 0,0 | 33,3 | +33,3 |
| % frases ≥40 palabras | 0,0 | 0,0 | 0,0 |
| cv de párrafo | 0,25 | 0,29 | +0,04 |
| MATTR-50 | 0,790 | 0,788 | −0,002 |
| Muletillas | 13 | 0 | −13 |
| Tríadas | 2 | 0 | −2 |
| 5-gramas repetidos | 0 | 0 | 0 |
| Rayas largas | 2 | 0 | −2 |
| Cifras por 1000 | 2,6 | 31,1 | +28,5 |
| Citas | 0 | 1 | +1 |
| Marcadores de voz | 0 | 4 | +4 |
| Legibilidad Fernández-Huerta | 57,1 | 75,7 | +18,6 |

### Lo que estos números dicen y lo que no

- **Dicen** que el ritmo y la especificidad se movieron mucho, que las plantillas desaparecieron y que el texto se volvió más legible.
- **No dicen** que ningún detector vaya a puntuar distinto. No se probó contra Compilatio ni Turnitin, y no hay forma de hacerlo desde aquí.
- **El dato incómodo:** MATTR bajó. La variedad léxica no es la palanca. Quien venda «riqueza léxica» como sinónimo de humanidad está mirando la métrica equivocada.
- **El cv de párrafo apenas subió** (0,25 → 0,29) porque el caso de prueba son seis fragmentos de extensión parecida. El script lo detecta y, con menos de 8 párrafos, ignora esa señal. Es un ejemplo de por qué la calibración tiene condiciones.

---

## 5.3 Validación con documentos reales

| Documento | Palabras | Índice | Tipo | Qué reveló |
|---|---|---|---|---|
| Informe de consultoría (`.docx`) | 4.467 | 68,3 | prosa | El lector de `.docx` funciona; segmentación correcta tras corregir el salto de línea (366 oraciones, rango 1-77) |
| Mapa competitivo (`.md`) | 1.979 | 58,0 | esquema | Documento de tablas y viñetas: sin la detección de tipo, el ritmo daba un veredicto falso |
| Análisis de negocio (`.md`) | 4.946 | 54,8 | prosa | Texto denso en cifras: la especificidad no premia más allá de 16 cifras por 1000 |
| Auditoría interna (`.md`) | 925 | 63,4 | prosa | Sin marcadores de voz: el índice lo refleja aunque las plantillas estén limpias |

Estos documentos son del entorno del usuario y no tienen verdad de referencia conocida. Sirven para **calibrar**, no para validar contra un detector.

---

## 5.4 Fallos encontrados durante el desarrollo (y su corrección)

Esta es la parte más útil para revisar. Todos estos errores existieron en versiones intermedias.

### Fallo 1 · El índice saturaba a 100

**Síntoma:** un texto con 13 muletillas puntuaba 72 en ritmo.
**Causa:** las funciones de puntuación multiplicaban un porcentaje (0-100) por el peso, en vez de una fracción (0-1). Todo se recortaba al máximo.
**Corrección:** `_band()` y `_ramp()` devuelven 0-1, y el peso se aplica después.
**Lección:** un instrumento que nunca suspende no mide nada.

### Fallo 2 · Las cabeceras Markdown contaminaban las métricas

**Síntoma:** 17 cifras por 1000 palabras en un texto que sólo tenía una.
**Causa:** los títulos (`## 1. Introducción`) cuentan como cifras, párrafos y oraciones.
**Corrección:** `limpiar()` elimina cabeceras, separadores y filas de tabla antes de analizar.

### Fallo 3 · Las citas narrativas no se contaban

**Síntoma:** se añadió «Liang et al. (2023)» y el contador de citas seguía en 0.
**Causa:** el patrón sólo reconocía citas entre paréntesis que empezaran por mayúscula.
**Corrección:** se suman `CITA` y `CITA_NARRATIVA` con `finditer`.

### Fallo 4 · Las listas del `.docx` se leían como una sola frase

**Síntoma:** frase máxima de 268 palabras en un documento con viñetas.
**Causa:** la segmentación sólo cortaba por signo de puntuación, no por salto de línea; en `.docx` cada viñeta llega como línea.
**Corrección:** `segmentar_oraciones` itera línea por línea.

### Fallo 5 · Los acentos desalineaban los hallazgos

**Síntoma:** el informe citaba «cabe senalar» en vez de «cabe señalar».
**Causa:** normalizar a NFD y quitar marcas cambia la longitud; los índices del `match` dejaban de apuntar al texto original.
**Corrección:** mapa `str.translate` 1:1, offsets alineados, hallazgo citado del texto original.

### Fallo 6 · Un documento de tablas recibía veredicto de prosa

**Síntoma:** «plano» en un documento que no tiene prosa.
**Causa:** no había detección de tipo.
**Corrección:** `tipo: esquema` cuando >25% de líneas son viñetas o la media de párrafo baja de 25 palabras; se excluye el ritmo y se avisa.

### Fallo 7 · Mi propio ejemplo «después» inventaba cifras

**Síntoma:** el control de integridad marcó 13 cifras añadidas, y tenía razón: yo había escrito «1,8 puntos, n=32, p=0,004» sin que existieran.
**Corrección:** se sustituyeron por `[DATO: …]`. Conservé «60 estudiantes» del original y la cita real.
**Lección:** el candado también funciona contra el que escribe la skill. Es el mejor argumento de que el control sirve.

---

## 5.5 Límites de esta validación

Para que nadie la lea como más de lo que es:

1. **No hay verdad de referencia.** No sé si los documentos del entorno son humanos o generados; se usaron para calibrar rangos, no para medir aciertos.
2. **No se probó contra Compilatio ni Turnitin.** Sería el único test que importa para el encargo original, y no es posible desde este entorno.
3. **El caso de prueba lo escribí yo**, así que comparte mi estilo. Es el sesgo clásico de validar con datos propios. Mitigación parcial: los seis fragmentos del «antes» imitan el registro promedio, no mi voz.
4. **Los umbrales son heurísticos.** Están documentados en [04](04-diseno-de-la-skill.md) para poder discutirlos, no porque estén publicados.

---

## 5.6 Cómo reproducir todo

```powershell
$py = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$s  = "$env:USERPROFILE\..\..\deepseek_harness\skills2026\super_humanizador26"

# caso de prueba
& $py "$s\scripts\auditar_texto.py" "$s\demo\antes.md" "$s\demo\despues.md" --comparar

# sólo integridad
& $py "$s\scripts\auditar_texto.py" "$s\demo\antes.md" "$s\demo\despues.md" --integridad

# JSON completo
& $py "$s\scripts\auditar_texto.py" "$s\demo\despues.md" --json
```
