#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Genera las graficas del README a partir de los datos medidos por
scripts/auditar_texto.py sobre demo/antes.md y demo/despues.md.

Se generan con script a proposito: una grafica dibujada a mano no se puede
auditar. Si cambias los datos, vuelve a ejecutar esto.

    python docs/gen_charts.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img"
OUT.mkdir(parents=True, exist_ok=True)

S = 2  # escala: se dibuja al doble y se ve nitido a la mitad
W, H = 1600, 900

INK = (17, 24, 39)
MUTED = (107, 114, 128)
LINE = (229, 231, 235)
ACCENT = (15, 118, 110)
ACCENT_SOFT = (204, 251, 241)
GREY = (203, 213, 225)
GREY_SOFT = (241, 245, 249)
WHITE = (255, 255, 255)

FONTS = r"C:\Windows\Fonts"


def font(size, bold=False):
    nombre = "segoeuib.ttf" if bold else "segoeui.ttf"
    try:
        return ImageFont.truetype(str(Path(FONTS) / nombre), size)
    except Exception:
        return ImageFont.load_default()


def lienzo(w, h):
    img = Image.new("RGB", (w, h), WHITE)
    return img, ImageDraw.Draw(img)


def texto(d, xy, s, size=24, bold=False, color=INK, anchor="la"):
    d.text(xy, s, font=font(size, bold), fill=color, anchor=anchor)


def ancho_texto(d, s, size=24, bold=False):
    caja = d.textbbox((0, 0), s, font=font(size, bold))
    return caja[2] - caja[0]


def caja(d, xy, w, h, relleno=WHITE, borde=LINE, radio=18, grosor=2):
    d.rounded_rectangle([xy[0], xy[1], xy[0] + w, xy[1] + h],
                        radius=radio, fill=relleno, outline=borde, width=grosor)


def envolver(d, s, size, maxw):
    palabras, lineas, actual = s.split(), [], ""
    for p in palabras:
        pruebo = (actual + " " + p).strip()
        if ancho_texto(d, pruebo, size) <= maxw:
            actual = pruebo
        else:
            if actual:
                lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


# ---------------------------------------------------------------- 01 flujo ---

def grafica_protocolo():
    img, d = lienzo(W, 780)
    texto(d, (80, 60), "El protocolo", 46, True)
    texto(d, (80, 120), "Cuatro pasadas de reescritura y un candado que no se negocia", 26, False, MUTED)

    pasos = [
        ("1", "Plantillas", "Fuera “es importante destacar”, “en conclusión”, “no solo… sino también”. Lo que no aporta información, se va."),
        ("2", "Ritmo", "Frases de 6 y de 45 palabras. Sin tríadas. Un párrafo de una línea, otro de nueve."),
        ("3", "Especificidad", "Cada párrafo con un dato: cifra, fecha, lugar, autor con año. Si falta, se marca [DATO: …]."),
        ("4", "Voz", "Primera persona de campo, duda calibrada, un adversario al que responder."),
    ]
    y = 200
    for num, titulo, desc in pasos:
        d.ellipse([80, y, 80 + 56, y + 56], fill=ACCENT)
        texto(d, (108, y + 28), num, 28, True, WHITE, anchor="mm")
        texto(d, (160, y + 4), titulo, 30, True)
        for i, linea in enumerate(envolver(d, desc, 23, 780)[:2]):
            texto(d, (160, y + 42 + i * 30), linea, 23, False, MUTED)
        y += 120

    # candado
    cx, cy, cw = 1090, 190, 430
    d.rounded_rectangle([cx, cy, cx + cw, cy + 460], radius=24, fill=ACCENT_SOFT, outline=ACCENT, width=3)
    texto(d, (cx + 32, cy + 34), "Candado", 30, True, ACCENT)
    texto(d, (cx + 32, cy + 74), "de integridad", 30, True, ACCENT)
    for i, linea in enumerate(envolver(
            d, "Cifras, nombres, fechas y citas no se tocan. Un script compara original y reescritura "
               "y lista cada dato perdido o añadido.", 22, cw - 64)):
        texto(d, (cx + 32, cy + 130 + i * 30), linea, 22)
    texto(d, (cx + 32, cy + 330), "0 pérdidas", 34, True, ACCENT)
    texto(d, (cx + 32, cy + 376), "es la única puerta que no se negocia", 21, False, MUTED)

    texto(d, (80, 720), "Si el candado se rompe, el texto da igual: un TFG con la muestra cambiada es un fraude, no una mejora de estilo.", 21, False, MUTED)
    img.save(OUT / "01-protocolo.png", "PNG", optimize=True)


# ------------------------------------------------------- 02 antes/despues ---

def grafica_antes_despues():
    img, d = lienzo(W, 860)
    texto(d, (80, 56), "El caso de prueba", 46, True)
    texto(d, (80, 116), "Seis fragmentos de TFG, 407 palabras, reescritos con el protocolo", 26, False, MUTED)

    datos = [
        ("Índice global", "28,7", "85,7", 28.7, 85.7, 100),
        ("Dispersión de frase (cv)", "0,27", "0,60", 0.27, 0.60, 0.70),
        ("Frases de ≤10 palabras", "0 %", "33,3 %", 0, 33.3, 40),
        ("Muletillas", "13", "0", 13, 0, 14),
        ("Cifras por 1000 palabras", "2,6", "31,1", 2.6, 31.1, 34),
        ("Legibilidad Fernández-Huerta", "57,1", "75,7", 57.1, 75.7, 80),
    ]

    x0, y0 = 80, 190
    cw, ch = 720, 190
    for i, (titulo, va, vd, a, b, tope) in enumerate(datos):
        col, fila = i % 2, i // 2
        x = x0 + col * (cw + 40)
        y = y0 + fila * ch
        caja(d, (x, y), cw, ch - 20, WHITE, LINE, 14, 2)
        texto(d, (x + 28, y + 20), titulo, 24, True)
        base = x + 250
        ancho_max = cw - 300
        for j, (lab, val, v, relleno) in enumerate((("antes", va, a, GREY), ("después", vd, b, ACCENT))):
            by = y + 62 + j * 44
            texto(d, (x + 28, by + 10), lab, 20, False, MUTED)
            if v <= 0:
                texto(d, (base + 6, by + 15), val, 22, True, MUTED, anchor="lm")
                continue
            w = max(6, int(ancho_max * v / tope))
            d.rounded_rectangle([base, by, base + w, by + 30], radius=8, fill=relleno)
            texto(d, (base + w + 14, by + 15), val, 22, True, INK if j else MUTED, anchor="lm")

    texto(d, (80, 800), "Medido con scripts/auditar_texto.py · reproducible con --comparar", 21, False, MUTED)
    img.save(OUT / "02-antes-despues.png", "PNG", optimize=True)


# ---------------------------------------------------- 03 falsos positivos ---

def grafica_falsos_positivos():
    img, d = lienzo(W, 720)
    texto(d, (80, 56), "El problema de fondo", 46, True)
    texto(d, (80, 116), "Falsos positivos medios de siete detectores sobre textos escritos por humanos", 26, False, MUTED)

    barras = [
        ("Ensayos TOEFL de hablantes no nativos", 61.22, "61,22 %", ACCENT, 230),
        ("Ensayos de hablantes nativos", 5.19, "5,19 %", GREY, 400),
    ]
    for titulo, v, etiqueta, color, y in barras:
        texto(d, (80, y), titulo, 26)
        w = max(8, int(1150 * v / 70))
        d.rounded_rectangle([80, y + 46, 80 + w, y + 106], radius=10, fill=color)
        texto(d, (80 + w + 24, y + 76), etiqueta, 40, True, INK, anchor="lm")

    d.line([80, 560, 1520, 560], fill=LINE, width=2)
    for i, linea in enumerate(envolver(
            d, "Mismo idioma, mismos ensayos, mismos detectores. El texto no cambió: cambió quién lo escribió. "
               "Escribir en una segunda lengua te pone en riesgo estructural.", 23, 1380)):
        texto(d, (80, 588 + i * 32), linea, 23, False, MUTED)
    texto(d, (80, 668), "Liang et al. (2023), Patterns 4(7):100779 · doi.org/10.1016/j.patter.2023.100779", 20, False, MUTED)
    img.save(OUT / "03-falsos-positivos.png", "PNG", optimize=True)


# -------------------------------------------------------------- 04 pesos ---

def grafica_pesos():
    img, d = lienzo(W, 420)
    texto(d, (80, 56), "Qué mide el índice", 46, True)
    texto(d, (80, 116), "Pesos de cada dimensión sobre el total de 100", 26, False, MUTED)

    partes = [
        ("Plantillas", 32, ACCENT),
        ("Ritmo", 30, (13, 148, 136)),
        ("Léxico", 18, (45, 212, 191)),
        ("Especificidad", 14, (153, 246, 228)),
        ("Voz", 6, GREY),
    ]
    x, ancho_total, y = 80, 1440, 220
    for nombre, peso, color in partes:
        w = int(ancho_total * peso / 100)
        d.rectangle([x, y, x + w, y + 90], fill=color)
        if peso >= 14:
            texto(d, (x + 18, y + 45), f"{peso}%", 30, True, WHITE if peso > 20 else INK, anchor="lm")
        x += w
    x = 80
    for nombre, peso, color in partes:
        w = int(ancho_total * peso / 100)
        d.rectangle([x, y + 110, x + 26, y + 136], fill=color)
        texto(d, (x + 38, y + 123), f"{nombre} · {peso}%", 22, False, MUTED, anchor="lm")
        x += w

    texto(d, (80, 390), "No es un detector de IA: mide variación, variedad y especificidad. No predice Compilatio ni Turnitin.", 21, False, MUTED)
    img.save(OUT / "04-pesos.png", "PNG", optimize=True)


if __name__ == "__main__":
    grafica_protocolo()
    grafica_antes_despues()
    grafica_falsos_positivos()
    grafica_pesos()
    for p in sorted(OUT.glob("*.png")):
        print(f"{p.name}  {p.stat().st_size // 1024} KB")
