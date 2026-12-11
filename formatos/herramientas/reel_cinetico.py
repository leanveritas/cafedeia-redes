"""Reel estilo "cinetico": texto en movimiento con la paleta neón de la marca, sobre fondo café.

Uso: python3 reel_cinetico.py spec.json carpeta_salida   (guion común, ver reel_comun.py)
Cada beat: la cifra "grande" entra con rebote y brillo neón; luego las palabras suben una a una.
"""
import json, os, sys, math
from PIL import Image, ImageDraw
from reel_comun import *

NEON = [CIAN, MORADO, CARAMELO]


def fondo():
    img = Image.new("RGBA", (W, H), CAFE)
    d = ImageDraw.Draw(img)
    d.ellipse([560, -260, 1340, 520], outline="#462e21", width=34)
    d.ellipse([-380, 1380, 360, 2120], outline="#3d271c", width=34)
    for k in range(0, H, 64):  # líneas muy tenues para dar textura
        d.line([(0, k), (W, k)], fill="#2f1e16", width=2)
    ic = icono("claro", 72)
    img.alpha_composite(ic, (70, 150))
    d.text((160, 154), "Café de IA", font=fuente("bold", 36), fill=CREMA)
    d.text((160, 198), "Historias de la IA", font=fuente("normal", 24), fill="#bea891")
    return img


def capa_grande(texto, color):
    f = fuente("bold", 230)
    w = int(ancho_texto(texto, f)) + 120
    while w > W - 40:
        f = fuente("bold", f.size - 10)
        w = int(ancho_texto(texto, f)) + 120
    c = Image.new("RGBA", (w, f.size + 140), (0, 0, 0, 0))
    ImageDraw.Draw(c).text((60, 30), texto, font=f, fill=color)
    return glow(c, 22, 2)


def palabras(texto, color_destacado):
    """Coloca las palabras centradas; las que llevan *asteriscos* van en neón."""
    f = fuente("bold", 78)
    limpio = texto.replace("*", "")
    lineas = envolver(limpio, f, 900)
    limpiar = lambda w: w.strip("*.,:;¿?¡!")
    marcadas = {limpiar(w) for w in texto.split() if w.startswith("*")}
    out, y = [], 0
    alto = int(f.size * 1.22)
    for ln in lineas:
        ws = ln.split()
        total = ancho_texto(ln, f)
        x = W / 2 - total / 2
        for w in ws:
            col = color_destacado if limpiar(w) in marcadas else CREMA
            ww = ancho_texto(w, f)
            img = Image.new("RGBA", (int(ww) + 20, f.size + 40), (0, 0, 0, 0))
            ImageDraw.Draw(img).text((10, 6), w, font=f, fill=col)
            out.append((img, x - 10, y))
            x += ww + ancho_texto(" ", f)
        y += alto
    return out, y


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    bg = fondo()
    beats = spec["guion"]
    durs = [duracion(b, 1.3, 0.2) for b in beats] + [3.0]
    total = sum(durs)
    v = Video(os.path.join(out, f"reel-{spec['slug']}.mp4"), total)
    portada = None
    t_global = 0
    for bi, b in enumerate(beats + [None]):
        dur = durs[bi]
        n = int(round(dur * FPS))
        color = NEON[bi % 2]
        if b is None:  # tarjeta final
            ic = icono("claro", 240)
            f1, f2 = fuente("medio", 56), fuente("bold", 96)
            frase = spec.get("cierre", "La historia completa está en")
        else:
            g = capa_grande(b["grande"], color) if b.get("grande") else None
            ws, alto_txt = palabras(b["texto"], color)
            y_txt = 760 if g else 820 - alto_txt // 2
        for fi in range(n):
            t = fi / FPS
            fr = bg.copy()
            d = ImageDraw.Draw(fr)
            # barra de progreso neón bajo la marca
            prog = (t_global + t) / total
            d.rounded_rectangle([70, 250, 70 + int((W - 140) * prog), 258], radius=4, fill=CIAN)
            salida = suave((t - (dur - 0.3)) / 0.3) if b is not None else 0
            dy = int(-140 * salida)
            if b is None:
                a = suave(t / 0.5)
                s = rebote(t / 0.6)
                im = ic.resize((max(1, int(240 * s)), max(1, int(240 * s))))
                fr.alpha_composite(con_alfa(im, a), (int(W / 2 - im.width / 2), int(560 - im.height / 2 + 120)))
                a2 = suave((t - 0.4) / 0.5)
                tw = ancho_texto(frase, f1)
                capa = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
                dc = ImageDraw.Draw(capa)
                dc.text((W / 2 - tw / 2, 0), frase, font=f1, fill=CREMA)
                tw2 = ancho_texto("cafedeia.com", f2)
                dc.text((W / 2 - tw2 / 2, 90), "cafedeia.com", font=f2, fill=CIAN)
                fr.alpha_composite(con_alfa(glow(capa, 10, 1), a2), (0, int(900 + 40 * (1 - a2))))
                a3 = suave((t - 1.2) / 0.5)
                f3 = fuente("bold", 52)
                txt = "Guárdalo y compártelo"
                c3 = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
                ImageDraw.Draw(c3).text((W / 2 - ancho_texto(txt, f3) / 2, 10), txt, font=f3, fill=MORADO)
                fr.alpha_composite(con_alfa(glow(c3, 10, 1), a3), (0, 1180))
            else:
                if g:
                    p = t / 0.45
                    s = max(0.01, rebote(p))
                    im = g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))))
                    fr.alpha_composite(con_alfa(im, suave(p) * (1 - salida)),
                                       (int(W / 2 - im.width / 2), int(560 - im.height / 2) + dy))
                inicio = 0.45 if g else 0.1
                paso = min(0.16, (dur - inicio - 1.2) / max(1, len(ws)))
                for k, (im, x, y) in enumerate(ws):
                    p = (t - inicio - k * paso) / 0.28
                    if p <= 0:
                        continue
                    a = suave(p) * (1 - salida)
                    fr.alpha_composite(con_alfa(im, a), (int(x), int(y_txt + y + 50 * (1 - suave(p))) + dy))
            if b is not None and bi == 0 and fi == n - 12:
                portada = fr.copy()
            v.frame(fr)
        t_global += dur
    v.cerrar()
    if portada:
        portada.convert("RGB").save(os.path.join(out, f"portada-{spec['slug']}.jpg"), "JPEG", quality=92)
    textos_reel(spec, out, "cinético", total)
    print("listo:", out, f"{total:.1f} s")


if __name__ == "__main__":
    main()
