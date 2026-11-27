#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditor de variacion y especificidad de un texto en espanol, con control de
integridad entre un original y su reescritura.

NO es un detector de IA. Mide propiedades del texto que separan la prosa con
autor de la prosa de registro promedio: dispersion de la longitud de frase,
proporcion de frases cortas, variedad lexica, densidad de plantillas, simetria
de parrafos, densidad de datos concretos y presencia de voz autoral.

Uso:
    python auditar_texto.py texto.md
    python auditar_texto.py tesis.docx --json
    python auditar_texto.py antes.md despues.md --comparar
    python auditar_texto.py antes.md despues.md --integridad
    echo "texto" | python auditar_texto.py -

--comparar incluye el control de integridad (cifras, nombres, citas que
desaparecen o aparecen de la nada).
"""

import argparse
import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- lectura ---

def leer_texto(ruta: str) -> str:
    if ruta == "-":
        return sys.stdin.read()
    p = Path(ruta)
    if not p.exists():
        raise SystemExit(f"No existe el archivo: {ruta}")
    if p.suffix.lower() == ".docx":
        try:
            import docx  # python-docx
        except ImportError:
            raise SystemExit("Para .docx hace falta python-docx. Exporta a .txt o .md.")
        d = docx.Document(str(p))
        partes = [par.text for par in d.paragraphs]
        for tabla in d.tables:
            for fila in tabla.rows:
                partes.append(" | ".join(c.text.strip() for c in fila.cells))
        return "\n".join(partes)
    if p.suffix.lower() == ".pdf":
        raise SystemExit("PDF no soportado: exporta a .docx o .txt.")
    return p.read_text(encoding="utf-8", errors="replace")


def limpiar(texto: str) -> str:
    """Quita andamiaje markdown para que no contamine las metricas."""
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    lineas = []
    for ln in texto.split("\n"):
        s = ln.strip()
        if s.startswith("#"):
            continue
        if re.fullmatch(r"[-*_]{3,}", s):
            continue
        if re.fullmatch(r"\|?[:\-\s|]+\|?", s) and "|" in s:
            continue
        if s.startswith("|"):
            continue  # fila de tabla: no es prosa
        lineas.append(ln)
    texto = "\n".join(lineas)
    texto = re.sub(r"\*\*(.+?)\*\*", r"\1", texto)
    texto = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", texto)
    texto = texto.replace("`", "")
    return texto


# ------------------------------------------------------------ segmentacion ---

ABREVIATURAS = [
    "EE. UU.", "ee. uu.", "et al.", "p. ej.", "a. C.", "d. C.", "etc.", "vs.",
    "num.", "n.o", "vol.", "fig.", "figs.", "art.", "apdo.", "cap.", "sec.",
    "pag.", "pags.", "Dr.", "Dra.", "Sr.", "Sra.", "Sres.", "D.", "Dna.", "Ud.",
    "Uds.", "aprox.", "max.", "min.", "tel.", "Av.", "Sta.", "Sto.",
]


def _proteger(texto: str):
    mapa = {}
    for i, ab in enumerate(ABREVIATURAS):
        if ab in texto:
            marca = f"\u0001{i}\u0002"
            mapa[marca] = ab
            texto = texto.replace(ab, marca)
    return texto, mapa


def segmentar_oraciones(texto: str):
    texto, mapa = _proteger(texto)
    oraciones = []
    # el salto de linea duro tambien cierra oracion: en un .docx cada vineta
    # llega como linea, y sin esto una lista entera se lee como una frase.
    for linea in texto.split("\n"):
        if not linea.strip():
            continue
        trozos = re.split(r"(?<=[.!?\u2026])[\"'\u00bb)\]]?\s+", linea)
        buffer = ""
        for t in trozos:
            buffer = (buffer + " " + t).strip() if buffer else t
            if not buffer:
                continue
            if re.match(r"^[a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc(]", t.strip()) and buffer != t:
                continue
            oraciones.append(buffer)
            buffer = ""
        if buffer:
            oraciones.append(buffer)
    for marca, ab in mapa.items():
        oraciones = [o.replace(marca, ab) for o in oraciones]
    return [o.strip() for o in oraciones if o.strip()]


PAL = r"[A-Za-z\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00fc\u00f1]+"


def palabras(texto: str):
    return re.findall(PAL + r"(?:[-']" + PAL + r")*", texto)


def silabas(palabra: str) -> int:
    w = unicodedata.normalize("NFD", palabra.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    grupos = re.findall(r"[aeiou\u00fc]+", w)
    return max(1, sum(2 if re.fullmatch(r"[\u00ed\u00fa]", g) else 1 for g in grupos))


# ------------------------------------------------------------- plantillas ---

MULETILLAS = {
    "apertura-solemne": [
        r"en (el|la) (mundo|sociedad|era|actualidad|contexto) (actual|digital|moderna|contemporanea)",
        r"en (los|estos) (ultimos|nuevos) (anos|tiempos)",
        r"hoy (en dia|mas que nunca)",
        r"a lo largo de la historia",
        r"vivimos en una (epoca|era)",
    ],
    "enfasis-hueco": [
        r"es (importante|fundamental|esencial|crucial|vital|necesario) (destacar|senalar|mencionar|resaltar|comprender|reconocer|tener en cuenta)",
        r"cabe (destacar|senalar|mencionar|resaltar|recordar|precisar)",
        r"resulta (crucial|esencial|fundamental|vital|importante)",
        r"no cabe duda de que",
        r"sin lugar a dudas",
        r"es indiscutible que",
        r"vale la pena (mencionar|senalar|destacar)",
        r"resulta (fundamental|necesario) (comprender|entender)",
    ],
    "papel-protagonico": [
        r"(juega|desempena) un papel (crucial|fundamental|vital|clave|central|importante|decisivo)",
        r"(piedra angular|pieza clave|pilar fundamental|eje central)",
        r"sienta las bases para",
    ],
    "comodines-de-cantidad": [
        r"un (abanico|sinfin|amplio abanico|amplio espectro) de",
        r"una (amplia|gran) (gama|variedad|diversidad) de",
        r"una serie de",
        r"diversos (estudios|autores|factores|investigadores)",
        r"multiples (factores|aspectos|dimensiones)",
        r"(ciertos|algunos) (sectores|expertos|autores)",
        r"de alguna manera",
    ],
    "cierre-vacio": [
        r"^en (conclusion|resumen|sintesis|definitiva)\b",
        r"^para (concluir|finalizar|terminar)\b",
        r"en ultima instancia",
        r"(invita|nos invita) a (reflexionar|repensar|cuestionar)",
        r"el futuro (es|se presenta) (prometedor|esperanzador)",
        r"abre nuevas (lineas|vias|perspectivas) de investigacion",
        r"solo el tiempo dir[áa]",
    ],
    "verbo-hueco": [
        r"\b(profundizar|ahondar|indagar) en\b",
        r"\bdesentranar\b",
        r"\b(sumergirse|sumergete|adentrarse|adentremonos) en\b",
        r"\b(explorar|analizar) (en profundidad|detenidamente)\b",
        r"\bdilucidar\b",
        r"\baprovechar al maximo\b",
        r"\bsacar el maximo partido\b",
    ],
    "jerga-inflada": [
        r"\b(robusto|robusta|holistic[oa]|sinergia|sinergic[oa]|paradigmatic[oa])\b",
        r"\btransform(ado|o|ar|a) la (manera|forma) en que\b",
        r"\brevolucion(ado|o|ar|a)\b",
        r"\bdisrup(tivo|cional)\b",
        r"\becosistema\b",
        r"\bempoder(ar|amiento)\b",
    ],
    "conector-automatico": [
        r"^(ademas|asimismo|por otro lado|por otra parte|en este sentido|en esa linea|de igual manera|igualmente)\b",
        r"^(en consecuencia|por consiguiente|por ende|de este modo|asi pues)\b",
    ],
}

# Se aplican sobre texto normalizado sin tildes, en minusculas, con ^ por linea.
PATRONES_ESTRUCTURALES = [
    (r"\bno solo\b[^.!?]{2,80}?\bsino tambien\b", "no-solo-sino-tambien"),
    (r"\bno solamente\b[^.!?]{2,80}?\bsino\b", "no-solamente-sino"),
    (r"\bno se trata (solo|solamente) de\b[^.!?]{2,80}?\bsino\b", "no-se-trata-sino"),
    (r"\b(imagina|imaginate|piensa en)\b", "invitacion-imaginar"),
    (r"(alguna vez|te has preguntado|que pasaria si)", "pregunta-retorica"),
    (r"\b(en|a) (el|los) (ambito|terreno|campo) de\b", "ambito-de"),
    (r"\bdesde una perspectiva\b", "desde-perspectiva"),
    (r"\ben aras de\b", "en-aras-de"),
    (r"\bcon el (objetivo|proposito|fin) de\b", "con-el-objetivo-de"),
]

CITA = re.compile(r"\([A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00c1\u00c9\u00cd\u00d3\u00da\u00d1.\- ]+,?\s*(19|20)\d\d[a-z]?(,\s*pp?\.\s*\d+[\u2013\-]?\d*)?\)")
CITA_NARRATIVA = re.compile(r"\b[A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00c1\u00c9\u00cd\u00d3\u00da\u00d1\-]+ (et al\.|y [A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1]+)?\s*\((19|20)\d\d\)")
NUMERO = re.compile(r"\b\d+(?:[.,]\d+)*\b")

VOZ = re.compile(
    r"\b(considero|sostengo|observ[e\u00e9]|observo|encontr[e\u00e9]|encontramos|comprob[e\u00e9]|"
    r"dir[i\u00ed]a|creo|pienso|admito|reconozco|discrepo|me parece|a mi juicio|en mi experiencia|"
    r"revis[e\u00e9]|revisamos|document[e\u00e9]|constat[e\u00e9]|apliqu[e\u00e9]|aplicamos|calcul[e\u00e9]|"
    r"calculamos|med[i\u00ed]|medimos|entrevist[e\u00e9]|entrevistamos|hicimos|hicimos|"
    r"nosotros|nuestro|nuestra|nuestros|nuestras|no logro|no alcanzo|me pregunto|me equivoqu[e\u00e9])\b",
    re.I,
)
VOZ_VERBO_1P = re.compile(
    r"\b(aplicamos|calculamos|medimos|entrevistamos|revisamos|escribimos|analizamos|"
    r"comparamos|observamos|encontramos|obtuvimos|hicimos|pudimos|usamos|utilizamos|"
    r"esperabamos|suponiamos|creiamos|partimos|discutimos|concluimos|registramos)\b",
    re.I,
)


_DEACENT = str.maketrans({
    "\u00e1": "a", "\u00e9": "e", "\u00ed": "i", "\u00f3": "o", "\u00fa": "u",
    "\u00c1": "A", "\u00c9": "E", "\u00cd": "I", "\u00d3": "O", "\u00da": "U",
    "\u00fc": "u", "\u00dc": "U", "\u00f1": "n", "\u00d1": "N",
})


def sin_tildes(s: str) -> str:
    """Quita tildes conservando la longitud: los indices siguen alineados con
    el texto original, asi el hallazgo se puede citar literal."""
    return s.translate(_DEACENT)


def plano_de(texto: str) -> str:
    return sin_tildes(texto).lower()


# ------------------------------------------------------------------ metrica ---

def mattr(tokens, ventana=50):
    if len(tokens) < ventana:
        return len(set(tokens)) / max(1, len(tokens))
    return sum(len(set(tokens[i:i + ventana])) / ventana
               for i in range(len(tokens) - ventana + 1)) / (len(tokens) - ventana + 1)


def fernandez_huerta(n_palabras, n_oraciones, n_silabas):
    if n_palabras == 0:
        return 0.0
    return 206.84 - 0.60 * (n_silabas * 100.0 / n_palabras) - 1.02 * (n_oraciones * 100.0 / n_palabras)


def pct(x, total):
    return 0.0 if total == 0 else 100.0 * x / total


def analizar(texto_bruto: str, estricto: bool = False) -> dict:
    texto = limpiar(texto_bruto)
    plano = plano_de(texto)

    parrafos = [p.strip() for p in re.split(r"\n\s*\n", texto) if p.strip()]
    oraciones = segmentar_oraciones(texto)
    toks = palabras(texto)
    n_pal = len(toks)
    if n_pal < 40:
        raise SystemExit("Texto demasiado corto (<40 palabras): los indices no significan nada.")

    long_oras = [len(palabras(o)) for o in oraciones]
    long_oras = [n for n in long_oras if n > 0]
    # para metricas de parrafo, solo parrafos de prosa (>=12 palabras)
    parrafos_prosa = [p for p in parrafos if len(palabras(p)) >= 12]
    long_paras = [len(palabras(p)) for p in parrafos_prosa] or [n_pal]
    bajas = [t.lower() for t in toks]

    med = statistics.mean(long_oras)
    sd = statistics.pstdev(long_oras) if len(long_oras) > 1 else 0.0
    cv = sd / med if med else 0.0
    pmed = statistics.mean(long_paras)
    paras_cv = (statistics.pstdev(long_paras) / pmed) if len(long_paras) > 1 and pmed else 0.0

    cortas = sum(1 for n in long_oras if n <= 10)
    largas = sum(1 for n in long_oras if n >= 40)
    una_frase = sum(1 for p in parrafos_prosa if len(segmentar_oraciones(p)) == 1)

    fh = fernandez_huerta(n_pal, len(oraciones), sum(silabas(t) for t in toks))

    nominal = sum(1 for t in bajas if re.search(r"(cion|ciones|miento|mientos|amiento|idad|idades)$", t))
    largas9 = sum(1 for t in toks if len(t) >= 9)

    guiones = len(re.findall(r"[\u2014\u2013]", texto))

    hallazgos = []
    for cat, patrones in MULETILLAS.items():
        for pat in patrones:
            for m in re.finditer(pat, plano, flags=re.M):
                ini, fin = max(0, m.start() - 45), min(len(texto), m.end() + 45)
                hallazgos.append({
                    "categoria": cat,
                    "texto": re.sub(r"\s+", " ", texto[m.start():m.end()]),
                    "contexto": re.sub(r"\s+", " ", texto[ini:fin]).strip(),
                })

    estructuras = []
    for pat, nombre in PATRONES_ESTRUCTURALES:
        for m in re.finditer(pat, plano):
            estructuras.append({"patron": nombre, "texto": re.sub(r"\s+", " ", m.group(0))[:90]})

    # triadas: A, B y C (sin contar comas internas de cifras)
    triadas = re.findall(
        r"\b[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+(?:\s+[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+){0,2},\s+"
        r"[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+(?:\s+[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+){0,2}\s+y\s+"
        r"[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+(?:\s+[\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]+){0,2}",
        texto, flags=re.I)

    arranques = {}
    primeros = []
    for o in oraciones:
        w = palabras(o)
        if not w:
            continue
        primeros.append(w[0].lower())
        if len(w) > 1:
            k = (w[0].lower(), w[1].lower())
            arranques[k] = arranques.get(k, 0) + 1
    arranques_rep = {f"{a} {b}": c for (a, b), c in arranques.items() if c > 1}

    STOP_CONECTORES = {
        "ademas", "asimismo", "por", "en", "sin", "finalmente", "igualmente",
        "consecuentemente", "asi", "de", "para", "cabe", "es", "resulta"}
    conectores_inicio = sum(1 for p in primeros if p in STOP_CONECTORES)

    cont = [t for t in bajas if len(t) > 3 and t not in {
        "para", "como", "este", "esta", "esto", "estos", "estas", "entre", "desde",
        "sobre", "cuando", "donde", "porque", "aunque", "tambien", "puede", "pueden",
        "hacia", "segun", "traves", "partir", "tanto", "sino", "cada", "otro", "otra"}]
    cont = [sin_tildes(t) for t in cont]
    gramos = {}
    for i in range(len(cont) - 4):
        g = " ".join(cont[i:i + 5])
        gramos[g] = gramos.get(g, 0) + 1
    repetidos = {g: c for g, c in gramos.items() if c > 1}

    citas = len(CITA.findall(texto)) + len(CITA_NARRATIVA.findall(texto))
    numeros = len(NUMERO.findall(texto))
    voz = len(VOZ.findall(texto)) + len(VOZ_VERBO_1P.findall(texto))

    p_conector = pct(sum(1 for p in parrafos_prosa
                         if p.split()[0].lower() in STOP_CONECTORES), len(parrafos_prosa))

    lineas = [l for l in texto.split("\n") if l.strip()]
    esq = sum(1 for l in lineas if re.match(r"^\s*([-*\u2022]|\d+[.)]\s)", l))
    if (esq / max(1, len(lineas)) > 0.25) or pmed < 25:
        tipo = "esquema"
    else:
        tipo = "prosa"

    m = {
        "tipo": tipo,
        "n_palabras": n_pal,
        "n_oraciones": len(oraciones),
        "n_parrafos": len(parrafos_prosa),
        "palabras_por_oracion_media": round(med, 1),
        "palabras_por_oracion_sd": round(sd, 1),
        "palabras_por_oracion_cv": round(cv, 2),
        "oracion_max": max(long_oras),
        "oracion_min": min(long_oras),
        "pct_frases_cortas_le10": round(pct(cortas, len(long_oras)), 1),
        "pct_frases_largas_ge40": round(pct(largas, len(long_oras)), 1),
        "palabras_por_parrafo_media": round(pmed, 1),
        "parrafos_cv": round(paras_cv, 2),
        "pct_parrafos_una_frase": round(pct(una_frase, len(parrafos_prosa)), 1),
        "mattr50": round(mattr(bajas), 3),
        "ttr": round(len(set(bajas)) / len(bajas), 3),
        "long_media_palabra": round(sum(len(t) for t in toks) / n_pal, 2),
        "pct_palabras_ge9": round(pct(largas9, n_pal), 1),
        "nominalizaciones_por_100": round(nominal * 100.0 / n_pal, 1),
        "guiones_largos": guiones,
        "guiones_por_1000": round(guiones * 1000.0 / n_pal, 1),
        "legibilidad_fernandez_huerta": round(fh, 1),
        "muletillas_total": len(hallazgos),
        "muletillas_por_1000": round(len(hallazgos) * 1000.0 / n_pal, 1),
        "muletillas_por_categoria": _contar(hallazgos, "categoria"),
        "muletillas_hallazgos": hallazgos[:40],
        "patrones_estructurales": estructuras[:20],
        "triadas": triadas[:12],
        "n_triadas": len(triadas),
        "arranques_repetidos": dict(sorted(arranques_rep.items(), key=lambda kv: -kv[1])[:10]),
        "conectores_inicio_pct": round(pct(conectores_inicio, len(primeros)), 1),
        "parrafos_con_conector_pct": round(p_conector, 1),
        "ngramas_repetidos": dict(sorted(repetidos.items(), key=lambda kv: -kv[1])[:10]),
        "n_ngramas_repetidos": len(repetidos),
        "citas": citas,
        "citas_por_1000": round(citas * 1000.0 / n_pal, 1),
        "numeros": numeros,
        "numeros_por_1000": round(numeros * 1000.0 / n_pal, 1),
        "marcadores_voz": voz,
        "preguntas": texto.count("?"),
    }
    m["dimensiones"] = _puntuar(m, estricto)
    m["indice"] = round(sum(d["puntos"] * d["peso"] for d in m["dimensiones"].values()), 1)
    m["estricto"] = estricto
    return m


def _contar(hallazgos, clave):
    out = {}
    for h in hallazgos:
        out[h[clave]] = out.get(h[clave], 0) + 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def _c01(x):
    return max(0.0, min(1.0, x))


def _ramp(x, a, b):
    """0 por debajo de a, 1 por encima de b."""
    return _c01((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)


def _band(x, plena_ini, plena_fin, cero_ini, cero_fin):
    """Meseta: 0 en cero_ini, sube a 1 en plena_ini, se mantiene hasta
    plena_fin, baja a 0 en cero_fin."""
    if x < plena_ini:
        return _ramp(x, cero_ini, plena_ini)
    if x > plena_fin:
        return 1.0 - _ramp(x, plena_fin, cero_fin)
    return 1.0


def _puntuar(m, estricto):
    k = 1.0 if estricto else 0.85
    aj = 0.0 if estricto else 0.10  # margen extra en umbrales exigentes

    # Ritmo: dispersion de frase, frases cortas, parrafos desiguales. Con pocos
    # parrafos de prosa la simetria no es interpretable: se reparte su peso.
    w_par = 1.0 if m["n_parrafos"] >= 8 else 0.0
    if w_par:
        w_cv, w_corta, w_pcv, w_una = 0.45, 0.25, 0.15, 0.15
    else:
        w_cv, w_corta, w_pcv, w_una = 0.58, 0.32, 0.0, 0.10
    p_ritmo = 100 * (
        w_cv * _band(m["palabras_por_oracion_cv"], 0.40 - aj, 0.95, 0.22, 1.60)
        + w_corta * _band(m["pct_frases_cortas_le10"], 13 - 3 * aj, 38, 4, 62)
        + w_pcv * _band(m["parrafos_cv"], 0.38 - aj, 0.95, 0.16, 1.30)
        + w_una * _band(m["pct_parrafos_una_frase"], 4, 18, 0, 40)
    )

    # Lexico: variedad y sencillez
    p_lex = 100 * (
        0.40 * _ramp(m["mattr50"], 0.64, 0.78)
        + 0.35 * _ramp(7.5 - m["nominalizaciones_por_100"], 0.5, 3.5)
        + 0.25 * _ramp(4.75 - m["long_media_palabra"], 0.15, 0.65)
    )

    # Plantillas
    base = 1.0
    base -= min(0.72, m["muletillas_por_1000"] * 0.055 * k)
    base -= min(0.18, m["n_triadas"] * 0.035 * k)
    base -= min(0.16, max(0.0, m["parrafos_con_conector_pct"] - 15) * 0.008 * k)
    base -= min(0.14, m["n_ngramas_repetidos"] * 0.010 * k)
    base -= min(0.10, m["guiones_por_1000"] * 0.020 * k)
    p_plantillas = 100 * _c01(base)

    # Especificidad
    p_esp = 100 * (
        0.45 * _ramp(m["numeros_por_1000"], 1.5, 16.0)
        + 0.40 * _ramp(m["citas_por_1000"], 0.5, 7.0)
        + 0.15 * _ramp(m["marcadores_voz"], 0.5, 5.0)
    )

    # Voz
    p_voz = 100 * _ramp(m["marcadores_voz"], 0, 6)

    dims = {
        "ritmo": {"puntos": round(p_ritmo, 1), "peso": 0.30},
        "lexico": {"puntos": round(p_lex, 1), "peso": 0.18},
        "plantillas": {"puntos": round(p_plantillas, 1), "peso": 0.32},
        "especificidad": {"puntos": round(p_esp, 1), "peso": 0.14},
        "voz": {"puntos": round(p_voz, 1), "peso": 0.06},
    }
    if m.get("tipo") == "esquema":
        dims.pop("ritmo", None)
        total = sum(d["peso"] for d in dims.values())
        for d in dims.values():
            d["peso"] = round(d["peso"] / total, 3)
    return dims


# --------------------------------------------------------------- integridad ---

STOP_NOMBRES = {
    "segun", "ademas", "asimismo", "sin", "pero", "aunque", "cuando", "porque",
    "tambien", "entonces", "mientras", "durante", "tras", "antes", "despues",
    "asi", "ese", "esa", "este", "esta", "estos", "estas", "los", "las", "para",
    "con", "como", "sobre", "entre", "desde", "hasta", "hay", "son", "puede",
    "tiene", "todavia", "solo", "ya", "aqui", "alli", "cada", "otro", "otra",
    "solo", "nada", "todo", "todos", "todas", "quien", "quienes", "cual",
}


def _nombres(texto):
    out = []
    for m in re.finditer(r"(?<![\w\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00c1\u00c9\u00cd\u00d3\u00da\u00d1])"
                         r"([A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc]{2,})", texto):
        j = m.start() - 1
        while j >= 0 and texto[j] in " \t\n":
            j -= 1
        if j < 0 or texto[j] in ".!?\u2026:;":
            continue  # inicio de oracion o tras dos puntos
        w = m.group(1)
        if sin_tildes(w).lower() in STOP_NOMBRES:
            continue
        out.append(w)
    return out


def _comillas(texto):
    out = []
    for pat in (r"\u00ab([^\u00bb]{3,140})\u00bb", r"\u201c([^\u201d]{3,140})\u201d", r'"([^"]{3,140})"'):
        out += [re.sub(r"\s+", " ", x).strip() for x in re.findall(pat, texto)]
    return out


def _cifras(texto):
    return re.findall(r"(?<![\w.])\d+(?:[.,]\d+)*(?![\w])", texto)


def _citas(texto):
    out = []
    for pat in (CITA, CITA_NARRATIVA):
        out += [re.sub(r"\s+", " ", m.group(0)).strip() for m in pat.finditer(texto)]
    return out


def integridad(original: str, reescrito: str) -> dict:
    a, b = limpiar(original), limpiar(reescrito)
    res = {}
    for nombre, fn in (("cifras", _cifras), ("nombres", _nombres),
                       ("citas", _citas), ("comillas", _comillas)):
        ca, cb = fn(a), fn(b)
        sa, sb = set(ca), set(cb)
        res[nombre] = {
            "en_original": len(ca),
            "en_reescritura": len(cb),
            "perdidos": sorted(sa - sb)[:25],
            "nuevos": sorted(sb - sa)[:25],
        }
    return res


# ------------------------------------------------------------------ informe ---

def barra(x, ancho=20):
    n = int(round(x / 100 * ancho))
    return "[" + "#" * n + "." * (ancho - n) + "]"


def veredicto(x):
    if x >= 80:
        return "solido"
    if x >= 65:
        return "aceptable"
    if x >= 50:
        return "plano"
    return "en zona LLM"


def informe(m, nombre=""):
    L = []
    add = L.append
    add("")
    add(f"AUDITORIA DE VARIACION Y ESPECIFICIDAD{'  ' + nombre if nombre else ''}")
    add("=" * 62)
    add(f"{m['n_palabras']} palabras | {m['n_oraciones']} oraciones | {m['n_parrafos']} parrafos de prosa")
    add(f"Indice global: {m['indice']}/100  ({veredicto(m['indice'])})")
    if m.get("tipo") == "esquema":
        add("  AVISO: el documento es una lista o tabla, no prosa. El ritmo no se")
        add("  puede interpretar y el indice se calcula sin esa dimension.")
    add("-" * 62)
    for nombre_d, d in m["dimensiones"].items():
        add(f"  {nombre_d:<14} {barra(d['puntos'])} {d['puntos']:>5.1f}  peso {d['peso']:.2f}")

    add("")
    add("RITMO")
    add(f"  frase: media {m['palabras_por_oracion_media']} | sd {m['palabras_por_oracion_sd']} "
        f"| cv {m['palabras_por_oracion_cv']} | rango {m['oracion_min']}-{m['oracion_max']}")
    add(f"  frases <=10 palabras: {m['pct_frases_cortas_le10']}%   frases >=40: {m['pct_frases_largas_ge40']}%")
    add(f"  parrafo: media {m['palabras_por_parrafo_media']} | cv {m['parrafos_cv']} "
        f"| parrafos de una frase {m['pct_parrafos_una_frase']}%")
    add(f"  legibilidad Fernandez-Huerta: {m['legibilidad_fernandez_huerta']}")

    add("")
    add("LEXICO")
    add(f"  MATTR-50 {m['mattr50']} | TTR {m['ttr']} | palabra media {m['long_media_palabra']} letras "
        f"| >=9 letras {m['pct_palabras_ge9']}%")
    add(f"  nominalizaciones por 100 palabras: {m['nominalizaciones_por_100']}")

    add("")
    add("PLANTILLAS")
    add(f"  muletillas: {m['muletillas_total']} ({m['muletillas_por_1000']} por 1000 palabras)")
    for cat, n in m["muletillas_por_categoria"].items():
        add(f"    - {cat}: {n}")
    add(f"  triadas enumerativas: {m['n_triadas']} | 5-gramas repetidos: {m['n_ngramas_repetidos']}")
    add(f"  parrafos que abren con conector: {m['parrafos_con_conector_pct']}% "
        f"| oraciones: {m['conectores_inicio_pct']}%")
    add(f"  rayas largas: {m['guiones_largos']} ({m['guiones_por_1000']} por 1000)")

    add("")
    add("ESPECIFICIDAD Y VOZ")
    add(f"  cifras: {m['numeros']} ({m['numeros_por_1000']} por 1000) | citas: {m['citas']} "
        f"| marcadores de voz: {m['marcadores_voz']}")

    if m["muletillas_hallazgos"]:
        add("")
        add("HALLAZGOS (texto literal, para localizar en el documento)")
        for h in m["muletillas_hallazgos"][:15]:
            add(f"  [{h['categoria']}] \"{h['texto']}\"")
    if m["patrones_estructurales"]:
        add("")
        add("PATRONES ESTRUCTURALES")
        vistos = set()
        for p in m["patrones_estructurales"]:
            if p["patron"] in vistos:
                continue
            vistos.add(p["patron"])
            add(f"  [{p['patron']}] \"{p['texto']}\"")
    if m["arranques_repetidos"]:
        add("")
        add("ARRANQUES REPETIDOS")
        for kk, v in list(m["arranques_repetidos"].items())[:6]:
            add(f"  \"{kk}...\" x{v}")
    if m["ngramas_repetidos"]:
        add("")
        add("5-GRAMAS REPETIDOS")
        for kk, v in list(m["ngramas_repetidos"].items())[:6]:
            add(f"  \"{kk}\" x{v}")
    add("")
    add("-" * 62)
    add("Este indice mide variacion, variedad y especificidad. No es un detector")
    add("de IA y no predice el resultado de Compilatio ni de Turnitin.")
    return "\n".join(L)


def informe_integridad(r):
    L = ["", "CONTROL DE INTEGRIDAD", "=" * 62]
    etiquetas = {"cifras": "cifras", "nombres": "nombres propios",
                 "citas": "citas", "comillas": "comillas"}
    alarmas = 0
    for clave, d in r.items():
        estado = "ok"
        if d["perdidos"]:
            estado = "PERDIDO"
            alarmas += 1
        if d["nuevos"]:
            estado = "ANADIDO" if not d["perdidos"] else "PERDIDO+ANADIDO"
            alarmas += 1
        L.append(f"  {etiquetas[clave]:<16} {d['en_original']:>3} -> {d['en_reescritura']:>3}   [{estado}]")
        if d["perdidos"]:
            L.append(f"      perdidos: {', '.join(d['perdidos'][:10])}")
        if d["nuevos"]:
            L.append(f"      anadidos: {', '.join(d['nuevos'][:10])}")
    L.append("")
    if alarmas == 0:
        L.append("  Sin perdidas ni anadidos. Cifras, nombres y citas coinciden.")
    else:
        L.append("  'PERDIDO' = estaba en el original y desaparecio: puede ser un error grave.")
        L.append("  'ANADIDO' = no estaba y ahora esta: si no es un dato tuyo verificado, se")
        L.append("  borra. La cita real que anadas a proposito tambien sale aqui: confirmala.")
    return "\n".join(L), alarmas


def main():
    ap = argparse.ArgumentParser(description="Auditor de variacion y especificidad (es)")
    ap.add_argument("archivos", nargs="+", help="texto, .md, .txt o .docx ('-' para stdin)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--estricto", action="store_true", help="umbrales de articulo de revista")
    ap.add_argument("--comparar", action="store_true", help="dos archivos: antes y despues")
    ap.add_argument("--integridad", action="store_true", help="solo control de cifras/nombres/citas")
    a = ap.parse_args()

    if a.integridad or a.comparar:
        if len(a.archivos) != 2:
            raise SystemExit("necesita exactamente dos archivos: original y reescritura")
        orig, rees = leer_texto(a.archivos[0]), leer_texto(a.archivos[1])
        integ = integridad(orig, rees)
        if a.integridad:
            if a.json:
                print(json.dumps(integ, ensure_ascii=False, indent=2))
            else:
                print(informe_integridad(integ)[0])
            return

        antes, despues = analizar(orig, a.estricto), analizar(rees, a.estricto)
        if a.json:
            print(json.dumps({"antes": antes, "despues": despues, "integridad": integ},
                             ensure_ascii=False, indent=2))
            return
        print(informe(antes, Path(a.archivos[0]).name))
        print(informe(despues, Path(a.archivos[1]).name))
        print()
        print("DELTA")
        print("=" * 62)
        campos = [
            ("indice", "indice global", 1),
            ("palabras_por_oracion_cv", "cv de frase", 2),
            ("palabras_por_oracion_sd", "sd de frase", 1),
            ("pct_frases_cortas_le10", "% frases cortas", 1),
            ("pct_frases_largas_ge40", "% frases largas", 1),
            ("parrafos_cv", "cv de parrafo", 2),
            ("mattr50", "MATTR-50", 3),
            ("muletillas_total", "muletillas", 0),
            ("n_triadas", "triadas", 0),
            ("n_ngramas_repetidos", "5-gramas repetidos", 0),
            ("guiones_largos", "rayas largas", 0),
            ("numeros_por_1000", "cifras por 1000", 1),
            ("citas", "citas", 0),
            ("marcadores_voz", "marcadores de voz", 0),
            ("legibilidad_fernandez_huerta", "legibilidad FH", 1),
        ]
        print(f"{'metrica':<24}{'antes':>10}{'despues':>10}{'delta':>10}")
        for clave, etiqueta, dec in campos:
            va, vd = antes[clave], despues[clave]
            print(f"{etiqueta:<24}{va:>{10}.{dec}f}{vd:>{10}.{dec}f}{vd - va:>+10.{dec}f}")
        texto_integ, alarmas = informe_integridad(integ)
        print(texto_integ)
        return

    ruta = a.archivos[0]
    m = analizar(leer_texto(ruta), a.estricto)
    if a.json:
        print(json.dumps(m, ensure_ascii=False, indent=2))
    else:
        print(informe(m, "" if ruta == "-" else Path(ruta).name))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
