"""Reel estilo "chat": la historia contada como una conversación de mensajería.

Uso: python3 reel_chat.py spec.json carpeta_salida   (guion común, ver reel_comun.py)
quien = narrador: mensaje de Café de IA a la izquierda, con "escribiendo…" antes.
quien = tu: pregunta del lector a la derecha (solo preguntas, nunca datos nuevos).
La cifra "grande" va en neón dentro del mensaje. Los mensajes suben como en un chat real.
"""
import json, os, sys, math
from PIL import Image, ImageDraw
from reel_comun import *

ARRIBA, ABAJO = 400, 1470
ESCRIBIENDO = 0.7


def fondo():
    img = Image.new("RGBA", (W, H), "#efe2cf")
    d = ImageDraw.Draw(img)
    for y in range(390, H, 90):  # puntos tenues de fondo, como un papel tapiz de chat
        for x in range((y // 90) % 2 * 45 + 20, W, 90):
            d.ellipse([x, y, x + 10, y + 10], fill="#e6d6bf")
    d.rectangle([0, 0, W, 370], fill=CAFE)
    ic = icono("claro", 96)
    img.alpha_composite(ic, (70, 248))
    d.text((190, 250), "Café de IA", font=fuente("bold", 42), fill=CREMA)
    d.ellipse([190, 318, 206, 334], fill="#7eaa78")
    d.text((216, 306), "en línea · Historias de la IA", font=fuente("normal", 28), fill="#bea891")
    return img


def burbuja(beat):
    """Devuelve (imagen, lado) de un mensaje ya maquetado."""
    tu = beat.get("quien") == "tu"
    f = fuente("medio", 54)
    texto = beat["texto"].replace("*", "")
    lineas = envolver(texto, f, 720)
    g = beat.get("grande")
    fg = fuente("bold", 120) if g else None
    ancho = max([ancho_texto(l, f) for l in lineas] + ([ancho_texto(g, fg)] if g else [])) + 80
    alto = len(lineas) * 70 + 56 + (150 if g else 0)
    im = Image.new("RGBA", (int(ancho) + 20, alto + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 10, ancho + 6, alto + 10], radius=38, fill=(43, 27, 20, 40))
    fondo_b = CARAMELO if tu else "#fffaf2"
    d.rounded_rectangle([0, 0, ancho, alto], radius=38, fill=fondo_b)
    if tu:
        d.polygon([(ancho - 40, alto - 40), (ancho + 14, alto + 4), (ancho - 70, alto - 2)], fill=fondo_b)
    else:
        d.polygon([(40, alto - 40), (-14, alto + 4), (70, alto - 2)], fill=fondo_b)
    y = 28
    if g:
        cap = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(cap).text((40, 6), g, font=fg, fill="#0f9fb5")
        im.alpha_composite(glow(cap, 8, 1))
        y += 150
    for l in lineas:
        d.text((40, y), l, font=f, fill="white" if tu else CAFE)
        y += 70
    return im, ("der" if tu else "izq")


def puntos(t):
    im = Image.new("RGBA", (190, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 180, 90], radius=40, fill="#fffaf2")
    for k in range(3):
        a = 0.35 + 0.65 * max(0, math.sin(t * 9 - k * 0.9))
        c = (110, 82, 62, int(255 * a))
        d.ellipse([38 + k * 40, 34, 62 + k * 40, 58], fill=c)
    return im


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    bg = fondo()
    beats = spec["guion"]
    burbujas = [burbuja(b) for b in beats]
    durs = []
    for b in beats:
        d = duracion(b, 1.2, 0.22) + (ESCRIBIENDO if b.get("quien") != "tu" else 0)
        durs.append(round(d, 2))
    durs.append(3.2)
    total = sum(durs)
    v = Video(os.path.join(out, f"reel-{spec['slug']}.mp4"), total)
    GAP = 34
    alturas = [im.height + GAP for im, _ in burbujas]
    portada = None
    scroll = 0.0
    for bi in range(len(beats) + 1):
        dur = durs[bi]
        n = int(round(dur * FPS))
        for fi in range(n):
            t = fi / FPS
            fr = bg.copy()
            if bi == len(beats):  # tarjeta final sobre el chat
                visibles = list(range(len(beats)))
                aparece, escribiendo = None, False
            else:
                tu = beats[bi].get("quien") == "tu"
                retraso = 0 if tu else ESCRIBIENDO
                escribiendo = (not tu) and t < retraso
                visibles = list(range(bi)) + ([] if escribiendo else [bi])
                aparece = None if escribiendo else (t - retraso) / 0.35
            # altura total de lo visible (+ los puntos de "escribiendo")
            contenido = sum(alturas[k] for k in visibles) + (124 if escribiendo else 0)
            objetivo = max(0, contenido - (ABAJO - ARRIBA))
            scroll += (objetivo - scroll) * 0.25
            y = ARRIBA - scroll
            for k in visibles:
                im, lado = burbujas[k]
                if y + im.height > ARRIBA - 200:
                    x = W - 70 - im.width if lado == "der" else 70
                    if k == bi and aparece is not None and aparece < 1:
                        s = max(0.05, rebote(aparece))
                        sm = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
                        ax = x + (im.width - sm.width) * (1 if lado == "der" else 0)
                        fr.alpha_composite(con_alfa(sm, suave(aparece * 1.5)), (int(ax), int(y + im.height - sm.height)))
                    else:
                        fr.alpha_composite(im, (int(x), int(y)))
                y += alturas[k]
            if escribiendo:
                fr.alpha_composite(puntos(t), (70, int(y)))
            # la cabecera tapa lo que sube
            fr.alpha_composite(bg.crop((0, 0, W, 370)), (0, 0))
            if bi == len(beats):
                a = suave(t / 0.5)
                velo = Image.new("RGBA", (W, H), (43, 27, 20, int(255 * a)))
                fr.alpha_composite(velo)
                capa = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
                dc = ImageDraw.Draw(capa)
                capa.alpha_composite(icono("claro", 220), (int(W / 2 - 110), 0))
                f1, f2, f3 = fuente("medio", 54), fuente("bold", 96), fuente("bold", 52)
                frase = spec.get("cierre", "La historia completa está en")
                dc.text((W / 2 - ancho_texto(frase, f1) / 2, 290), frase, font=f1, fill=CREMA)
                dc.text((W / 2 - ancho_texto("cafedeia.com", f2) / 2, 370), "cafedeia.com", font=f2, fill=CIAN)
                dc.text((W / 2 - ancho_texto("Guárdalo y compártelo", f3) / 2, 540), "Guárdalo y compártelo", font=f3, fill=MORADO)
                fr.alpha_composite(con_alfa(glow(capa, 10, 1), suave((t - 0.2) / 0.5)), (0, int(560 + 40 * (1 - a))))
            if bi == 2 and fi == n - 6:
                portada = fr.copy()
            v.frame(fr)
    v.cerrar()
    if portada:
        portada.convert("RGB").save(os.path.join(out, f"portada-{spec['slug']}.jpg"), "JPEG", quality=92)
    textos_reel(spec, out, "chat", total)
    print("listo:", out, f"{total:.1f} s")


if __name__ == "__main__":
    main()
