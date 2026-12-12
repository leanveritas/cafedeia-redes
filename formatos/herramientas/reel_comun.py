"""Piezas comunes de los reels de Café de IA (1080x1920, 30 fps).

Guion común (spec.json), que leen todos los estilos:
{
  "slug": "maquina-menace",
  "url": "https://cafedeia.com/maquina-menace/",
  "guion": [
    {"grande": "1961", "texto": "Un científico construyó una IA con cajas de fósforos", "quien": "narrador", "dur": 4.5},
    {"texto": "...", "quien": "tu"}          # "quien": narrador | tu | robot (cada estilo lo usa a su manera)
  ],
  "cierre": "La historia completa está en",  # (opcional) frase de la tarjeta final
  "texto_redes": {"hook": "...", "body": "...", "tags": "#..."}
}
"grande" (opcional) es una cifra o palabra corta destacada. Cada dato tiene que estar en el artículo.
El estilo pizarra también acepta "escenas" con dibujos a mano (ver reel_pizarra.py).
"""
import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FU = os.path.join(HERE, "fuentes")
ICONOS = os.path.join(HERE, "..", "..", "herramientas")
W, H, FPS = 1080, 1920, 30
CAFE, CARAMELO, CREMA, CIAN, MORADO = "#2b1b14", "#c8894b", "#f3e6d3", "#2ee6ff", "#b44cff"
SEGURA = (250, 1500)  # zona que no tapa la interfaz de Reels


def fuente(nombre, size):
    if nombre in ("mano", "mano_fina"):
        f = ImageFont.truetype(os.path.join(FU, "Caveat.ttf"), size)
        f.set_variation_by_name("Bold" if nombre == "mano" else "Regular")
        return f
    archivo = {"bold": "Poppins-Bold.ttf", "semi": "Poppins-SemiBold.ttf", "medio": "Poppins-Medium.ttf",
               "normal": "Poppins-Regular.ttf"}[nombre]
    return ImageFont.truetype(os.path.join(FU, archivo), size)


_dm = ImageDraw.Draw(Image.new("L", (1, 1)))


def envolver(texto, f, ancho):
    lineas = []
    for parrafo in texto.split("\n"):
        linea = ""
        for p in parrafo.split():
            prueba = (linea + " " + p).strip()
            if _dm.textlength(prueba, font=f) <= ancho or not linea:
                linea = prueba
            else:
                lineas.append(linea)
                linea = p
        lineas.append(linea)
    return lineas


def ancho_texto(t, f):
    return _dm.textlength(t, font=f)


def icono(tema="claro", size=120):
    nombre = "icon_claro.png" if tema == "claro" else "icon_oscuro.png"
    return Image.open(os.path.join(ICONOS, nombre)).convert("RGBA").resize((size, size), Image.LANCZOS)


def con_alfa(im, a):
    if a >= 1:
        return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, a))))
    return im


def glow(capa, radio=16, veces=2):
    """Devuelve la capa con resplandor de neón detrás."""
    g = capa.filter(ImageFilter.GaussianBlur(radio))
    out = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    for _ in range(veces):
        out.alpha_composite(g)
    out.alpha_composite(capa)
    return out


def suave(p):
    p = max(0.0, min(1.0, p))
    return 0.5 - 0.5 * math.cos(math.pi * p)


def rebote(p):
    """easeOutBack: entra, se pasa un poco y vuelve."""
    p = max(0.0, min(1.0, p))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def duracion(beat, base=1.6, por_palabra=0.28):
    """Duración por defecto de un beat según lo que hay que leer."""
    if "dur" in beat:
        return beat["dur"]
    n = len(beat.get("texto", "").split())
    return round(base + n * por_palabra + (0.6 if beat.get("grande") else 0), 2)


class Video:
    def __init__(self, ruta, total):
        self.ruta = ruta
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
               "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", ruta]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.n = 0

    def frame(self, img):
        self.p.stdin.write(img.convert("RGB").tobytes())
        self.n += 1

    def cerrar(self):
        self.p.stdin.close()
        self.p.wait()
        if self.p.returncode:
            raise SystemExit("ffmpeg falló")


def textos_reel(spec, out, estilo, segundos):
    tr = spec["texto_redes"]
    base = "#CafeDeIA #InteligenciaArtificial #IAenEspañol"
    ig = (f"{tr['hook']}\n\n{tr['body']}\n\n💾 Guárdalo y compártelo con alguien curioso.\n"
          f"👉 La historia completa está en cafedeia.com (enlace en la bio) ☕\n\n{base} {tr['tags']}")
    fb = f"{tr['hook']}\n\n{tr['body']}\n\n👉 Léela en cafedeia.com: {spec['url']}\n\n{base} {tr['tags']}"
    open(os.path.join(out, "textos-reel.txt"), "w").write("\n".join([
        f"TEXTOS DEL REEL — Café de IA (estilo {estilo})",
        f"Artículo: {spec['url']}",
        f"Video: reel-{spec['slug']}.mp4 ({segundos:.0f} s, sin música: añade un audio desde Instagram)",
        f"Portada sugerida: portada-{spec['slug']}.jpg", "",
        "— INSTAGRAM (reel) —", ig, "", "— FACEBOOK / THREADS —", fb, ""]))
