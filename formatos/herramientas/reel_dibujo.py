"""Reel estilo "dibujo": dibujo animado con dos personajes de la marca.

Uso: python3 reel_dibujo.py spec.json carpeta_salida   (guion común, ver reel_comun.py)
Personajes inventados, sin personas reales: "Taza" (una taza de café, cuenta la historia: quien = narrador)
y "Robi" (un robot curioso, hace las preguntas: quien = tu o robot). El que habla salta un poco y su
globo de diálogo se escribe letra a letra; la cifra "grande" aparece como pegatina arriba.
"""
import json, os, sys, math
from PIL import Image, ImageDraw
from reel_comun import *

S = 2  # se dibuja al doble y se reduce, para bordes suaves
SUELO = 1470
TAZA_X, ROBI_X = 290, 800


def fondo():
    img = Image.new("RGBA", (W, H), "#f6ead9")
    d = ImageDraw.Draw(img)
    for (x, y, r, c) in [(120, 520, 260, "#f1dcc0"), (980, 820, 300, "#efd6b6"), (560, 1250, 380, "#f3e1c9"),
                         (900, 330, 140, "#e9f7fa"), (150, 1150, 120, "#f1e5fb")]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    d.rectangle([0, SUELO, W, H], fill="#e4ceb0")
    d.line([(0, SUELO), (W, SUELO)], fill=CAFE, width=6)
    ic = icono("oscuro", 72)
    img.alpha_composite(ic, (70, 150))
    d.text((160, 154), "Café de IA", font=fuente("bold", 36), fill=CAFE)
    d.text((160, 198), "Historias de la IA", font=fuente("normal", 24), fill="#6e523e")
    return img


def ojos(d, cx, cy, sep, r, parpadeo, color=CAFE):
    for sx in (-1, 1):
        x = cx + sx * sep
        if parpadeo:
            d.line([(x - r, cy), (x + r, cy)], fill=color, width=5 * S)
        else:
            d.ellipse([x - r, cy - r * 1.25, x + r, cy + r * 1.25], fill=color)
            d.ellipse([x - r * 0.25, cy - r * 0.9, x + r * 0.35, cy - r * 0.3], fill="white")


def taza(d, cx, base, hablando, t):
    """Taza de café con cara. cx, base en píxeles finales."""
    cx, base = cx * S, base * S
    bote = abs(math.sin(t * 9)) * 26 * S if hablando else math.sin(t * 2.2) * 6 * S
    b = base - bote
    w_top, w_bot, h = 300 * S, 230 * S, 280 * S
    top = b - h
    # sombra
    d.ellipse([cx - 150 * S, base - 18 * S, cx + 150 * S, base + 18 * S], fill="#d6bc98")
    # asa
    d.ellipse([cx + 95 * S, top + 60 * S, cx + 225 * S, top + 200 * S], outline=CAFE, width=26 * S)
    d.ellipse([cx + 103 * S, top + 68 * S, cx + 217 * S, top + 192 * S], outline=CARAMELO, width=12 * S)
    # cuerpo
    cuerpo = [(cx - w_top / 2, top), (cx + w_top / 2, top), (cx + w_bot / 2, b), (cx - w_bot / 2, b)]
    d.polygon(cuerpo, fill=CARAMELO, outline=CAFE, width=10 * S)
    d.ellipse([cx - w_top / 2, top - 34 * S, cx + w_top / 2, top + 34 * S], fill="#6b4226", outline=CAFE, width=10 * S)
    d.ellipse([cx - w_top / 2 + 24 * S, top - 18 * S, cx + w_top / 2 - 24 * S, top + 18 * S], fill="#8a5a3c")
    # franja de la marca
    d.polygon([(cx - 138 * S, top + 190 * S), (cx + 138 * S, top + 190 * S), (cx + 128 * S, top + 226 * S), (cx - 128 * S, top + 226 * S)], fill=CAFE)
    # vapor
    for k, col in enumerate((CIAN, MORADO)):
        x0 = cx + (-40 + k * 80) * S
        pts = [(x0 + math.sin(t * 4 + j * 0.9 + k) * 16 * S, top - 60 * S - j * 22 * S) for j in range(8)]
        d.line(pts, fill=col, width=12 * S, joint="curve")
    # cara
    parp = (t % 3.1) < 0.12
    ojos(d, cx, top + 100 * S, 52 * S, 16 * S, parp)
    if hablando and math.sin(t * 18) > -0.2:
        d.ellipse([cx - 30 * S, top + 135 * S, cx + 30 * S, top + 175 * S], fill=CAFE)
        d.ellipse([cx - 16 * S, top + 155 * S, cx + 16 * S, top + 175 * S], fill="#d9708c")
    else:
        d.arc([cx - 36 * S, top + 120 * S, cx + 36 * S, top + 165 * S], 20, 160, fill=CAFE, width=8 * S)
    d.ellipse([cx - 108 * S, top + 125 * S, cx - 76 * S, top + 145 * S], fill="#e58f7a")
    d.ellipse([cx + 76 * S, top + 125 * S, cx + 108 * S, top + 145 * S], fill="#e58f7a")
    return (cx / S, (top - 80 * S) / S)


def robi(d, cx, base, hablando, t):
    cx, base = cx * S, base * S
    bote = abs(math.sin(t * 9)) * 26 * S if hablando else math.sin(t * 2.2 + 1.3) * 6 * S
    b = base - bote
    d.ellipse([cx - 140 * S, base - 18 * S, cx + 140 * S, base + 18 * S], fill="#d6bc98")
    # ruedas y cuerpo
    for sx in (-1, 1):
        d.ellipse([cx + sx * 70 * S - 34 * S, b - 60 * S, cx + sx * 70 * S + 34 * S, b + 8 * S], fill=CAFE)
    d.rounded_rectangle([cx - 110 * S, b - 200 * S, cx + 110 * S, b - 40 * S], radius=34 * S, fill="#fffaf2", outline=CAFE, width=10 * S)
    d.rounded_rectangle([cx - 46 * S, b - 160 * S, cx + 46 * S, b - 90 * S], radius=14 * S, fill=CAFE)
    d.ellipse([cx - 14 * S, b - 138 * S, cx + 14 * S, b - 110 * S], fill=CIAN if (t % 1) < 0.6 else MORADO)
    # brazos
    ang = math.sin(t * 8) * 0.6 if hablando else 0.15
    for sx in (-1, 1):
        x0, y0 = cx + sx * 110 * S, b - 150 * S
        x1 = x0 + sx * 70 * S * math.cos(ang)
        y1 = y0 - 70 * S * math.sin(ang) + 30 * S
        d.line([(x0, y0), (x1, y1)], fill=CAFE, width=16 * S)
        d.ellipse([x1 - 20 * S, y1 - 20 * S, x1 + 20 * S, y1 + 20 * S], fill=CARAMELO, outline=CAFE, width=6 * S)
    # cabeza
    top = b - 400 * S
    d.line([(cx, top), (cx, top - 70 * S)], fill=CAFE, width=10 * S)
    d.ellipse([cx - 24 * S, top - 110 * S, cx + 24 * S, top - 62 * S], fill=MORADO, outline=CAFE, width=6 * S)
    d.rounded_rectangle([cx - 150 * S, top, cx + 150 * S, top + 190 * S], radius=50 * S, fill="#fffaf2", outline=CAFE, width=10 * S)
    d.rounded_rectangle([cx - 118 * S, top + 30 * S, cx + 118 * S, top + 160 * S], radius=36 * S, fill=CAFE)
    parp = ((t + 1.4) % 3.4) < 0.12
    for sx in (-1, 1):
        x = cx + sx * 50 * S
        if parp:
            d.line([(x - 22 * S, top + 90 * S), (x + 22 * S, top + 90 * S)], fill=CIAN, width=8 * S)
        else:
            d.rounded_rectangle([x - 20 * S, top + 64 * S, x + 20 * S, top + 116 * S], radius=14 * S, fill=CIAN)
    if hablando and math.sin(t * 18) > -0.2:
        d.rounded_rectangle([cx - 30 * S, top + 128 * S, cx + 30 * S, top + 146 * S], radius=8 * S, fill=CIAN)
    else:
        d.line([(cx - 26 * S, top + 136 * S), (cx + 26 * S, top + 136 * S)], fill=CIAN, width=6 * S)
    for sx in (-1, 1):
        d.rounded_rectangle([cx + sx * 150 * S - 18 * S, top + 70 * S, cx + sx * 150 * S + 18 * S, top + 120 * S], radius=8 * S, fill=CARAMELO, outline=CAFE, width=5 * S)
    return (cx / S, (top - 120 * S) / S)


def globo(fr, texto, visibles, hacia, y0, aparicion):
    f = fuente("semi", 58)
    lineas = envolver(texto, f, 780)
    alto = len(lineas) * 78 + 70
    x0, x1 = 90, 990
    y1 = y0 + alto
    s = rebote(aparicion)
    capa = Image.new("RGBA", (W, alto + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle([x0 + 8, 8 + 10, x1 + 8, alto + 10], radius=48, fill=(43, 27, 20, 60))
    d.rounded_rectangle([x0, 0, x1, alto], radius=48, fill="white", outline=CAFE, width=8)
    tx = max(x0 + 120, min(x1 - 120, hacia[0]))
    d.polygon([(tx - 40, alto - 6), (tx + 40, alto - 6), (tx + (hacia[0] - tx) * 0.3, alto + 100)], fill="white")
    d.line([(tx - 40, alto - 4), (tx + (hacia[0] - tx) * 0.3, alto + 100), (tx + 40, alto - 4)], fill=CAFE, width=8, joint="curve")
    # texto letra a letra
    resto = visibles
    y = 34
    for ln in lineas:
        if resto <= 0:
            break
        trozo = ln[:resto]
        d.text((x0 + 50, y), trozo, font=f, fill=CAFE)
        resto -= len(ln) + 1
        y += 78
    if s < 1:
        nw, nh = max(1, int(capa.width * s)), max(1, int(capa.height * s))
        capa = capa.resize((nw, nh))
        fr.alpha_composite(capa, (int(W / 2 - nw / 2), int(y0 + (alto + 140) * (1 - s) * 0.6)))
    else:
        fr.alpha_composite(capa, (0, y0))
    return y1


def pegatina(texto, rot):
    f = fuente("bold", 120)
    w = int(ancho_texto(texto, f)) + 110
    c = Image.new("RGBA", (w + 40, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([24, 24, w + 24, 214], radius=40, fill=CAFE)
    d.rounded_rectangle([14, 14, w + 14, 204], radius=40, fill=CIAN if rot > 0 else MORADO, outline=CAFE, width=8)
    d.text((66, 30), texto, font=f, fill=CAFE)
    return c.rotate(rot, expand=True, resample=Image.BICUBIC)


def tarjeta_final(fr, t, spec):
    a = suave(t / 0.5)
    capa = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle([90, 0, 990, 520], radius=56, fill="white", outline=CAFE, width=8)
    ic = icono("oscuro", 150)
    capa.alpha_composite(ic, (int(W / 2 - 75), 40))
    f1, f2, f3 = fuente("medio", 48), fuente("bold", 88), fuente("bold", 48)
    frase = spec.get("cierre", "La historia completa está en")
    d.text((W / 2 - ancho_texto(frase, f1) / 2, 214), frase, font=f1, fill=CAFE)
    d.text((W / 2 - ancho_texto("cafedeia.com", f2) / 2, 280), "cafedeia.com", font=f2, fill="#0f9fb5")
    d.text((W / 2 - ancho_texto("Guárdalo y compártelo", f3) / 2, 410), "Guárdalo y compártelo", font=f3, fill="#9b3fe0")
    s = rebote(t / 0.6)
    nw, nh = max(1, int(W * s)), max(1, int(560 * s))
    fr.alpha_composite(con_alfa(capa.resize((nw, nh)), a), (int(W / 2 - nw / 2), int(420 + 280 * (1 - s))))


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    bg = fondo()
    beats = spec["guion"]
    durs = [duracion(b, 1.5, 0.22) for b in beats] + [3.0]
    total = sum(durs)
    v = Video(os.path.join(out, f"reel-{spec['slug']}.mp4"), total)
    portada, tg = None, 0.0
    for bi, b in enumerate(beats + [None]):
        dur = durs[bi]
        n = int(round(dur * FPS))
        quien = (b or {}).get("quien", "narrador")
        habla_taza = b is not None and quien == "narrador"
        habla_robi = b is not None and quien in ("tu", "robot")
        peg = pegatina(b["grande"], 4 if bi % 2 == 0 else -4) if b and b.get("grande") else None
        texto = b["texto"].replace("*", "") if b else ""
        for fi in range(n):
            t = fi / FPS
            T = tg + t
            fr = bg.copy()
            capa = Image.new("RGBA", (W * S, 760 * S), (0, 0, 0, 0))
            dc = ImageDraw.Draw(capa)
            off = SUELO - 700  # la capa de personajes empieza aquí
            escribe = b is not None and t < 0.25 + len(texto) / 38
            p_taza = taza(dc, TAZA_X, 700, habla_taza and escribe, T)
            p_robi = robi(dc, ROBI_X, 700, habla_robi and escribe, T)
            capa = capa.resize((W, 760), Image.LANCZOS)
            fr.alpha_composite(capa, (0, off))
            if b is None:
                tarjeta_final(fr, t, spec)
            else:
                y0 = 330
                if peg:
                    p = t / 0.4
                    s = max(0.01, rebote(p))
                    im = peg.resize((max(1, int(peg.width * s)), max(1, int(peg.height * s))))
                    fr.alpha_composite(im, (int(W / 2 - im.width / 2), int(420 - im.height / 2)))
                    y0 = 590
                hacia = (p_taza[0], p_taza[1] + off) if habla_taza else (p_robi[0], p_robi[1] + off)
                vis = int(max(0, t - 0.25) * 38)
                globo(fr, texto, vis, hacia, y0, (t - 0.05) / 0.3)
                # salida rápida: el globo se desvanece en el último 0,2 s
                if t > dur - 0.2:
                    k = suave((t - (dur - 0.2)) / 0.2)
                    velo = bg.crop((0, 300, W, off)).copy()
                    fr.alpha_composite(con_alfa(velo.convert("RGBA"), k), (0, 300))
            if bi == 0 and fi == n - 8:
                portada = fr.copy()
            v.frame(fr)
        tg += dur
    v.cerrar()
    if portada:
        portada.convert("RGB").save(os.path.join(out, f"portada-{spec['slug']}.jpg"), "JPEG", quality=92)
    textos_reel(spec, out, "dibujo animado", total)
    print("listo:", out, f"{total:.1f} s")


if __name__ == "__main__":
    main()
