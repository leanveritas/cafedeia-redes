"""Carrusel "Habilidad del día" de Café de IA (1080x1350, una tarjeta por paso).

Uso: python3 carrusel.py spec.json carpeta_salida

spec.json:
{
  "slug": "crear-checklist-ia",
  "url": "https://cafedeia.com/crear-checklist-ia/",
  "titulo": "Crear checklist con IA",           # portada, en grande
  "subtitulo": "Evita olvidos en 10 minutos",   # portada
  "datos": ["Principiante", "10 minutos", "IA gratuita"],  # chips de la portada (de la ficha rápida)
  "pasos": [{"t": "Elige un solo proceso.", "d": "Texto del paso tal como está en el artículo"}],
  "cierre": {"titulo": "...", "texto": "...", "reto": "..."},
  "texto_redes": {"hook": "...", "body": "...", "tags": "#..."}
}
Genera NN-slug.jpg (portada, pasos y cierre), textos-carrusel.txt y carrusel.zip.
Solo usa Pillow (no necesita navegador).
"""
import json, os, sys, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FU = os.path.join(HERE, "fuentes")
ICONOS = os.path.join(HERE, "..", "..", "herramientas")
W, H = 1080, 1350

CAFE, CARAMELO, CREMA, CIAN, MORADO = "#2b1b14", "#c8894b", "#f3e6d3", "#2ee6ff", "#b44cff"
VERDE = "#7eaa78"  # color de la categoría HABILIDAD DEL DÍA en tarjeta.py
TEMA = {
    "dark": dict(bg=CAFE, fg=CREMA, mu="#bea891", ring="#462e21", foot="#3d271c", acc=CARAMELO,
                 icon="icon_claro.png", barra=CIAN),
    "light": dict(bg=CREMA, fg=CAFE, mu="#6e523e", ring="#e2ccb0", foot="#e4d0b6", acc="#965c28",
                  icon="icon_oscuro.png", barra=MORADO),
}


def F(peso, size):
    return ImageFont.truetype(os.path.join(FU, f"Poppins-{peso}.ttf"), size)


def envolver(draw, texto, fuente, ancho):
    lineas, linea = [], ""
    for palabra in texto.split():
        prueba = (linea + " " + palabra).strip()
        if draw.textlength(prueba, font=fuente) <= ancho:
            linea = prueba
        else:
            if linea:
                lineas.append(linea)
            linea = palabra
    if linea:
        lineas.append(linea)
    return lineas


def bloque(draw, xy, texto, peso, size, color, ancho, interlineado=1.25, min_size=30, max_lineas=None, medir=False):
    """Escribe un párrafo envuelto; reduce la letra si no cabe en max_lineas. Devuelve la y final.
    Con medir=True no dibuja nada (sirve para centrar)."""
    while True:
        f = F(peso, size)
        lineas = envolver(draw, texto, f, ancho)
        if max_lineas is None or len(lineas) <= max_lineas or size <= min_size:
            break
        size -= 2
    x, y = xy
    for ln in lineas:
        if not medir:
            draw.text((x, y), ln, font=f, fill=color)
        y += int(size * interlineado)
    return y


def flecha(d, texto, color, y):
    """Texto + flecha dibujada a la derecha del pie (Poppins no trae el carácter de flecha)."""
    f = F("Bold", 32)
    xf = W - 90
    d.line([(xf - 44, y + 22), (xf, y + 22)], fill=color, width=6)
    d.line([(xf - 18, y + 6), (xf, y + 22), (xf - 18, y + 38)], fill=color, width=6, joint="curve")
    d.text((xf - 62 - d.textlength(texto, font=f), y), texto, font=f, fill=color)


def brillo(img, dibujar, color, radio=18):
    """Dibuja algo con resplandor de neón (como el box-shadow de las tarjetas)."""
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dibujar(ImageDraw.Draw(capa), color)
    glow = capa.filter(ImageFilter.GaussianBlur(radio))
    img.alpha_composite(glow)
    img.alpha_composite(glow)
    img.alpha_composite(capa)


def base(tema, etiqueta, n, total):
    t = TEMA[tema]
    img = Image.new("RGBA", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    # anillo de la marca, arriba a la derecha (igual que tarjeta.py)
    d.ellipse([640, -220, 1260, 400], outline=t["ring"], width=26)
    # píldora de categoría
    f = F("Medium", 34)
    w = d.textlength(etiqueta, font=f)
    d.rounded_rectangle([90, 70, 90 + w + 56, 70 + 58], radius=29, fill=VERDE)
    d.text((118, 76), etiqueta, font=f, fill=CAFE)
    # contador de diapositiva
    f2 = F("Medium", 30)
    c = f"{n}/{total}"
    d.text((W - 90 - d.textlength(c, font=f2), 80), c, font=f2, fill=t["mu"])
    # pie
    d.rectangle([0, H - 190, W, H], fill=t["foot"])
    ic = Image.open(os.path.join(ICONOS, t["icon"])).convert("RGBA").resize((104, 104), Image.LANCZOS)
    img.alpha_composite(ic, (90, H - 190 + 43))
    d.text((225, H - 190 + 36), "cafedeia.com", font=F("Bold", 46), fill=t["fg"])
    d.text((225, H - 190 + 100), "@cafedeia_oficial", font=F("Regular", 32), fill=t["mu"])
    return img, d, t


def puntos(d, t, actual, total_pasos, y):
    """Barra de progreso de pasos: el actual en neón."""
    x = 90
    for i in range(1, total_pasos + 1):
        if i == actual:
            d.rounded_rectangle([x, y, x + 70, y + 16], radius=8, fill=t["barra"])
            x += 86
        else:
            d.ellipse([x, y, x + 16, y + 16], fill=t["ring"] if i > actual else t["acc"])
            x += 32


def portada(spec, total):
    img, d, t = base("dark", "HABILIDAD DEL DÍA", 1, total)
    # tarjeta de lista con casillas (motivo de "paso a paso")
    def lista(dr, col):
        dr.rounded_rectangle([600, 250, 960, 640], radius=26, outline=col, width=6)
    brillo(img, lista, CIAN)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([606, 256, 954, 634], radius=22, fill="#1a100c")
    for k in range(4):
        y = 300 + k * 82
        d.rounded_rectangle([640, y, 684, y + 44], radius=8, outline=CARAMELO, width=5)
        if k < 3:
            d.line([(648, y + 22), (660, y + 34), (680, y + 8)], fill=CIAN, width=7, joint="curve")
        d.rounded_rectangle([706, y + 14, 706 + (210 - k * 30), y + 30], radius=8, fill="#6e523e")
    f = F("Bold", 104)
    d.text((90, 250), f"{len(spec['pasos'])}", font=f, fill=CIAN)
    d.text((90 + d.textlength(f"{len(spec['pasos'])}", font=f) + 20, 300), "pasos", font=F("Bold", 54), fill=CREMA)
    d.text((90, 380), "para hacerlo hoy", font=F("Medium", 38), fill=t["mu"])
    # chips con la ficha rápida
    y = 470
    for dato in spec.get("datos", [])[:3]:
        fc = F("Bold", 30)
        w = d.textlength(dato, font=fc)
        d.rounded_rectangle([90, y, 90 + w + 52, y + 60], radius=18, fill="#1a100c", outline=MORADO, width=3)
        d.text((116, y + 10), dato, font=fc, fill=CREMA)
        y += 76
    # título
    y = bloque(d, (90, 720), spec["titulo"], "Bold", 92, CREMA, 900, 1.12, 60, 2)
    d.rounded_rectangle([90, y + 22, 210, y + 30], radius=4, fill=CIAN)
    bloque(d, (90, y + 60), spec["subtitulo"], "Regular", 42, t["mu"], 900, 1.25, 32, 2)
    flecha(d, "Desliza", CARAMELO, H - 190 + 72)
    return img


def paso(spec, i, total):
    p = spec["pasos"][i]
    n = i + 2
    img, d, t = base("light", f"PASO {i + 1} DE {len(spec['pasos'])}", n, total)
    # número grande con neón
    num = str(i + 1)
    fn = F("Bold", 190)

    def numero(dr, col):
        dr.ellipse([90, 190, 370, 470], outline=col, width=10)
    brillo(img, numero, MORADO, 16)
    d = ImageDraw.Draw(img)
    d.ellipse([100, 200, 360, 460], fill=CAFE)
    wn = d.textlength(num, font=fn)
    d.text((230 - wn / 2, 205), num, font=fn, fill=CIAN)
    puntos(d, t, i + 1, len(spec["pasos"]), 520)
    # centra título + texto en el espacio libre entre la barra de pasos y el pie
    y_t = bloque(d, (90, 0), p["t"], "Bold", 76, t["fg"], 900, 1.15, 52, 3, medir=True)
    y_d = bloque(d, (90, 0), p["d"], "Regular", 46, t["mu"], 900, 1.32, 32, 7, medir=True)
    alto = y_t + 64 + y_d
    y0 = max(580, 580 + (H - 190 - 60 - 580 - alto) // 2)
    y = bloque(d, (90, y0), p["t"], "Bold", 76, t["fg"], 900, 1.15, 52, 3)
    d.rounded_rectangle([90, y + 22, 210, y + 30], radius=4, fill=MORADO)
    bloque(d, (90, y + 64), p["d"], "Regular", 46, t["mu"], 900, 1.32, 32, 7)
    flecha(d, "Sigue", t["acc"], H - 190 + 72)
    return img


def cierre(spec, total):
    c = spec["cierre"]
    img, d, t = base("dark", "HABILIDAD DEL DÍA", total, total)

    def marcador(dr, col):
        dr.polygon([(120, 200), (300, 200), (300, 470), (210, 410), (120, 470)], outline=col, width=8)
    brillo(img, marcador, CIAN)
    d = ImageDraw.Draw(img)
    d.polygon([(128, 208), (292, 208), (292, 455), (210, 398), (128, 455)], fill="#1a100c")
    d.text((176, 262), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90), fill=CIAN)
    y = bloque(d, (90, 540), c["titulo"], "Bold", 70, CREMA, 900, 1.14, 52, 3)
    d.rounded_rectangle([90, y + 22, 210, y + 30], radius=4, fill=CIAN)
    y = bloque(d, (90, y + 60), c["texto"], "Regular", 40, t["mu"], 900, 1.3, 30, 4)
    if c.get("reto"):
        f = F("Bold", 30)
        y += 30
        d.rounded_rectangle([90, y, 990, y + 150], radius=22, fill="#1a100c", outline=MORADO, width=3)
        d.text((122, y + 18), "TU RETO", font=f, fill=MORADO)
        bloque(d, (122, y + 60), c["reto"], "Medium", 30, CREMA, 836, 1.3, 24, 2)
    return img


def textos(spec, out, archivos):
    tr = spec["texto_redes"]
    base_tags = "#CafeDeIA #InteligenciaArtificial #IAenEspañol"
    guardar = tr.get("guardar", "💾 Guárdalo para tenerlo a mano y compártelo con quien lo necesite.")
    ig = (f"{tr['hook']}\n\n{tr['body']}\n\n{guardar}\n"
          f"👉 El prompt completo está en cafedeia.com (enlace en la bio) ☕\n\n{base_tags} {tr['tags']}")
    fb = (f"{tr['hook']}\n\n{tr['body']}\n\n👉 Prompt completo en cafedeia.com: {spec['url']}\n\n{base_tags} {tr['tags']}")
    o = ["TEXTOS DEL CARRUSEL — Café de IA (Habilidad del día)",
         f"Artículo: {spec['url']}",
         "Orden de las imágenes: " + ", ".join(archivos), "",
         "— INSTAGRAM (carrusel) —", ig, "",
         "— FACEBOOK / THREADS —", fb, ""]
    open(os.path.join(out, "textos-carrusel.txt"), "w").write("\n".join(o))


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    total = len(spec["pasos"]) + 2
    imgs = [portada(spec, total)] + [paso(spec, i, total) for i in range(len(spec["pasos"]))] + [cierre(spec, total)]
    archivos = []
    for n, im in enumerate(imgs, 1):
        fn = f"{n:02d}-{spec['slug']}.jpg"
        im.convert("RGB").save(os.path.join(out, fn), "JPEG", quality=92, optimize=True)
        archivos.append(fn)
    textos(spec, out, archivos)
    with zipfile.ZipFile(os.path.join(out, "carrusel.zip"), "w") as z:
        for f in archivos + ["textos-carrusel.txt"]:
            z.write(os.path.join(out, f), f)
    print("listo:", out, len(archivos), "imágenes")


if __name__ == "__main__":
    main()
