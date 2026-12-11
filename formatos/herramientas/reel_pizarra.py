"""Reel animado tipo pizarra de Café de IA (1080x1920, 30 fps, MP4 H.264).

Uso: python3 reel_pizarra.py spec.json carpeta_salida
Requiere Pillow y ffmpeg (sin navegador).
Si el spec no trae "escenas", arma la pizarra sola a partir del "guion" común (ver reel_comun.py).

spec.json:
{
  "slug": "test-de-turing",
  "url": "https://cafedeia.com/...",
  "escenas": [
    {"dur": 5.0,                      # segundos; el último 0,4 s se borra la pizarra
     "borrar": true,                  # (opcional, por defecto true; la última escena no se borra)
     "elementos": [
       {"tipo": "texto", "t": "1950", "y": 330, "size": 220, "color": "azul", "ini": 0, "dur": 0.8},
       {"tipo": "trazo", "puntos": [[200,800],[880,800]], "color": "caramelo", "ini": 2.5, "dur": 0.4},
       {"tipo": "caja", "caja": [300,500,780,700], "color": "cafe", "ini": 1, "dur": 0.8},
       {"tipo": "circulo", "centro": [540,900], "r": 160, "color": "morado", "ini": 1, "dur": 0.8},
       {"tipo": "flecha", "de": [540,700], "a": [300,1000], "color": "cafe", "ini": 2, "dur": 0.5},
       {"tipo": "logo", "y": 500, "size": 260, "ini": 0, "dur": 0.6}
     ]}
  ],
  "texto_redes": {"hook": "...", "body": "...", "tags": "#..."}
}
Texto: "x" (por defecto centrado en la pantalla), "y" = parte de arriba, "size", "fuente" (mano|mano_fina|marca|marca_bold),
"ancho" (envuelve líneas, por defecto 900), "align" (center|left). Zona segura de Reels: y entre 250 y 1500.
Genera reel-slug.mp4, portada-slug.jpg (fotograma para la portada) y textos-reel.txt.
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FU = os.path.join(HERE, "fuentes")
ICONOS = os.path.join(HERE, "..", "..", "herramientas")
W, H, FPS = 1080, 1920, 30
COLOR = {"cafe": "#2b1b14", "caramelo": "#c8894b", "morado": "#9b3fe0", "azul": "#0f9fb5",
         "crema": "#f3e6d3", "gris": "#8a7a6d"}
FONDO = (251, 249, 244)
BORRADO = 0.4


def fuente(nombre, size):
    if nombre in ("mano", "mano_fina"):
        f = ImageFont.truetype(os.path.join(FU, "Caveat.ttf"), size)
        f.set_variation_by_name("Bold" if nombre == "mano" else "Regular")
        return f
    return ImageFont.truetype(os.path.join(FU, "Poppins-Bold.ttf" if nombre == "marca_bold" else "Poppins-Medium.ttf"), size)


def col(c):
    return COLOR.get(c, c)


def pizarra():
    """Fondo de pizarra blanca con brillo suave y marcas de borrado tenues."""
    img = Image.new("RGB", (W, H), FONDO)
    capa = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(capa)
    rnd = random.Random(7)
    for _ in range(14):
        x, y = rnd.randint(-100, W), rnd.randint(0, H)
        d.ellipse([x, y, x + rnd.randint(200, 520), y + rnd.randint(40, 110)], fill=rnd.randint(5, 11))
    capa = capa.filter(ImageFilter.GaussianBlur(30))
    gris = Image.new("RGB", (W, H), (200, 192, 182))
    img = Image.composite(gris, img, capa)
    d = ImageDraw.Draw(img)
    # marco de la pizarra
    d.rectangle([0, 0, W - 1, H - 1], outline="#c8894b", width=18)
    d.rectangle([18, 18, W - 19, H - 19], outline="#e9dccb", width=4)
    # marca discreta arriba
    ic = Image.open(os.path.join(ICONOS, "icon_oscuro.png")).convert("RGBA").resize((64, 64), Image.LANCZOS)
    img.paste(ic, (70, 150), ic)
    d.text((150, 158), "Café de IA", font=fuente("marca_bold", 34), fill=COLOR["cafe"])
    d.text((150, 198), "Historias de la IA", font=fuente("marca", 24), fill=COLOR["gris"])
    return img


def marcador():
    """Sprite de un rotulador inclinado; devuelve (imagen, desplazamiento de la punta)."""
    m = Image.new("RGBA", (60, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.polygon([(30, 0), (20, 26), (40, 26)], fill="#2b1b14")         # punta
    d.rectangle([18, 26, 42, 46], fill="#6e523e")
    d.rounded_rectangle([8, 46, 52, 300], radius=12, fill="#2b1b14")   # cuerpo
    d.rounded_rectangle([8, 46, 52, 110], radius=12, fill="#c8894b")   # tapa
    d.rectangle([14, 150, 46, 160], fill="#2ee6ff")
    sombra = m.filter(ImageFilter.GaussianBlur(6))
    r = m.rotate(-28, expand=True, resample=Image.BICUBIC)
    # posición de la punta tras rotar: se calcula rotando el punto (30, 0) alrededor del centro
    cx, cy = 30, 165
    a = math.radians(28)
    px, py = 30 - cx, 0 - cy
    rx = px * math.cos(a) - py * math.sin(a)
    ry = px * math.sin(a) + py * math.cos(a)
    tip = (r.width / 2 + rx, r.height / 2 + ry)
    return r, tip


def jitter(rnd, v, k=4):
    return v + rnd.uniform(-k, k)


def puntos_caja(c, seed):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = c
    esquinas = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    pts = []
    for (ax, ay), (bx, by) in zip(esquinas, esquinas[1:]):
        for k in range(13):
            t = k / 12
            pts.append((jitter(rnd, ax + (bx - ax) * t, 2.5), jitter(rnd, ay + (by - ay) * t, 2.5)))
    pts.append((x0 + 14, y0 + rnd.uniform(-4, 4)))  # pequeño solape, como hecho a mano
    return pts


def puntos_circulo(c, r, seed):
    rnd = random.Random(seed)
    pts = []
    a0 = rnd.uniform(0, math.pi)
    n = 90
    for k in range(n + 6):
        a = a0 - 2 * math.pi * k / n
        rr = r * (1 + 0.025 * math.sin(3 * a)) + rnd.uniform(-1.5, 1.5)
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    return pts


def puntos_flecha(a, b):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    l = 38
    p1 = (b[0] - l * math.cos(ang - 0.45), b[1] - l * math.sin(ang - 0.45))
    p2 = (b[0] - l * math.cos(ang + 0.45), b[1] - l * math.sin(ang + 0.45))
    return [[tuple(a), tuple(b)], [p1, tuple(b), p2]]


def longitud(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def trazar(d, pts, prog, color, grosor):
    """Dibuja la polilínea hasta la fracción prog de su longitud; devuelve la punta."""
    total = longitud(pts)
    if total == 0:
        return pts[0]
    falta = total * prog
    hechos = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        seg = math.dist(p, q)
        if falta >= seg:
            hechos.append(q)
            falta -= seg
        else:
            t = falta / seg if seg else 0
            hechos.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            break
    if len(hechos) > 1:
        d.line(hechos, fill=color, width=grosor, joint="curve")
    r = grosor / 2
    for p in (hechos[0], hechos[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)
    return hechos[-1]


class Texto:
    def __init__(self, e):
        self.e = e
        f = fuente(e.get("fuente", "mano"), e["size"])
        dm = ImageDraw.Draw(Image.new("L", (1, 1)))
        ancho = e.get("ancho", 900)
        lineas = []
        for parrafo in e["t"].split("\n"):
            linea = ""
            for p in parrafo.split():
                prueba = (linea + " " + p).strip()
                if dm.textlength(prueba, font=f) <= ancho or not linea:
                    linea = prueba
                else:
                    lineas.append(linea)
                    linea = p
            lineas.append(linea)
        alto_l = int(e["size"] * e.get("interlineado", 1.12))
        self.capa = Image.new("RGBA", (W, alto_l * len(lineas) + e["size"]), (0, 0, 0, 0))
        d = ImageDraw.Draw(self.capa)
        self.lineas = []
        for i, ln in enumerate(lineas):
            w = dm.textlength(ln, font=f)
            if e.get("align", "center") == "center":
                x = e.get("x", W / 2) - w / 2
            else:
                x = e.get("x", 90)
            y = i * alto_l
            d.text((x, y), ln, font=f, fill=col(e.get("color", "cafe")))
            self.lineas.append((x, y, w, alto_l))
        self.y = e["y"]
        self.total = sum(l[2] for l in self.lineas) or 1

    def dibujar(self, img, prog):
        if prog >= 1:
            img.paste(self.capa, (0, self.y), self.capa)
            return None
        mascara = Image.new("L", self.capa.size, 0)
        dm = ImageDraw.Draw(mascara)
        resto = self.total * prog
        punta = None
        for i, (x, y, w, h) in enumerate(self.lineas):
            if resto <= 0:
                break
            ver = min(w, resto)
            fin = y + h if i + 1 < len(self.lineas) else self.capa.height
            dm.rectangle([0, y, x + ver, fin], fill=255)
            punta = (x + ver, self.y + y + h * 0.72)
            resto -= ver
        capa = self.capa.copy()
        capa.putalpha(Image.composite(self.capa.getchannel("A"), Image.new("L", capa.size, 0), mascara))
        img.paste(capa, (0, self.y), capa)
        return punta


class Forma:
    def __init__(self, e, seed):
        self.e = e
        t = e["tipo"]
        if t == "trazo":
            self.trazos = [[tuple(p) for p in e["puntos"]]]
        elif t == "caja":
            self.trazos = [puntos_caja(e["caja"], seed)]
        elif t == "circulo":
            self.trazos = [puntos_circulo(e["centro"], e["r"], seed)]
        elif t == "flecha":
            self.trazos = puntos_flecha(e["de"], e["a"])
        self.largos = [longitud(p) for p in self.trazos]
        self.total = sum(self.largos) or 1

    def dibujar(self, img, prog):
        d = ImageDraw.Draw(img)
        resto = self.total * min(prog, 1)
        punta = None
        for pts, l in zip(self.trazos, self.largos):
            if resto <= 0:
                break
            p = min(1, resto / l) if l else 1
            punta = trazar(d, pts, p, col(self.e.get("color", "cafe")), self.e.get("grosor", 9))
            resto -= l
        return None if prog >= 1 else punta


class Logo:
    def __init__(self, e):
        self.e = e
        s = e.get("size", 240)
        self.im = Image.open(os.path.join(ICONOS, "icon_oscuro.png")).convert("RGBA").resize((s, s), Image.LANCZOS)

    def dibujar(self, img, prog):
        im = self.im.copy()
        a = im.getchannel("A").point(lambda v: int(v * min(1, prog)))
        im.putalpha(a)
        img.paste(im, (int(W / 2 - im.width / 2), self.e["y"]), im)
        return None


def crear(e, seed):
    if e["tipo"] == "texto":
        return Texto(e)
    if e["tipo"] == "logo":
        return Logo(e)
    return Forma(e, seed)


def facilitar(p):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, p)))


def desde_guion(spec):
    """Convierte el guion común (ver reel_comun.py) en escenas de pizarra con maquetación automática."""
    colores = ["azul", "morado", "caramelo"]
    escenas = []
    for i, b in enumerate(spec["guion"]):
        el, t, y = [], 0.0, 360
        c = colores[i % len(colores)]
        if b.get("grande"):
            el.append({"tipo": "texto", "t": b["grande"], "y": y, "size": 200, "color": c, "ini": 0, "dur": 0.7})
            t, y = 0.8, 640
        texto = b["texto"].replace("*", "")
        size = 104 if len(texto) < 60 else 88
        tx = Texto({"t": texto, "y": y, "size": size, "ancho": 920})
        dur_txt = round(min(2.6, 0.5 + len(texto) / 30), 2)
        el.append({"tipo": "texto", "t": texto, "y": y, "size": size, "ancho": 920,
                   "color": "cafe" if b.get("quien") != "tu" else "morado", "ini": t, "dur": dur_txt})
        t += dur_txt + 0.1
        yb = y + len(tx.lineas) * int(size * 1.12) + 30
        el.append({"tipo": "trazo", "puntos": [[220, yb], [540, yb + 10], [860, yb - 6]], "color": c, "grosor": 12,
                   "ini": t, "dur": 0.35})
        t += 0.35
        escenas.append({"dur": round(t + 1.3, 2), "elementos": el, "portada": i == 0})
    escenas.append({"dur": 3.6, "elementos": [
        {"tipo": "logo", "y": 480, "size": 260, "ini": 0.0, "dur": 0.5},
        {"tipo": "texto", "t": spec.get("cierre", "La historia completa está en"), "y": 830, "size": 84, "color": "cafe", "ini": 0.4, "dur": 0.8},
        {"tipo": "texto", "t": "cafedeia.com", "y": 940, "size": 120, "color": "azul", "ini": 1.2, "dur": 0.6},
        {"tipo": "texto", "t": "Guárdalo y compártelo", "y": 1160, "size": 90, "color": "morado", "ini": 1.9, "dur": 0.7}]})
    return escenas


def main():
    spec = json.load(open(sys.argv[1]))
    if "escenas" not in spec:
        spec["escenas"] = desde_guion(spec)
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    fondo = pizarra()
    pen, tip = marcador()
    mp4 = os.path.join(out, f"reel-{spec['slug']}.mp4")
    total = sum(s["dur"] for s in spec["escenas"])
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", mp4]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    portada = None
    pen_prev = None
    for si, esc in enumerate(spec["escenas"]):
        elems = [(e, crear(e, si * 100 + k)) for k, e in enumerate(esc["elementos"])]
        ultima = si == len(spec["escenas"]) - 1
        borrar = esc.get("borrar", not ultima)
        n = int(round(esc["dur"] * FPS))
        cache_key, cache_img = None, None
        for fi in range(n):
            t = fi / FPS
            hechos = tuple(k for k, (e, _) in enumerate(elems) if t >= e["ini"] + e["dur"])
            if hechos != cache_key:
                cache_img = fondo.copy()
                for k in hechos:
                    elems[k][1].dibujar(cache_img, 1)
                cache_key = hechos
            frame = cache_img.copy()
            punta = None
            for k, (e, obj) in enumerate(elems):
                if e["ini"] <= t < e["ini"] + e["dur"]:
                    pr = (t - e["ini"]) / e["dur"]
                    pt = obj.dibujar(frame, pr if e["tipo"] == "texto" else facilitar(pr))
                    if pt and e["tipo"] != "logo":
                        punta = pt
            # borrado al final de la escena: una banda limpia la pizarra de arriba abajo
            if borrar and t > esc["dur"] - BORRADO:
                p = facilitar((t - (esc["dur"] - BORRADO)) / BORRADO)
                y = int(p * H)
                limpio = fondo.crop((0, 0, W, y))
                frame.paste(limpio, (0, 0))
                ImageDraw.Draw(frame).rectangle([0, y - 40, W, y], fill=(238, 232, 222))
            if punta:
                # suaviza el salto del rotulador entre líneas
                if pen_prev and math.dist(pen_prev, punta) > 140:
                    punta = (pen_prev[0] * 0.4 + punta[0] * 0.6, pen_prev[1] * 0.4 + punta[1] * 0.6)
                pen_prev = punta
                frame.paste(pen, (int(punta[0] - tip[0]), int(punta[1] - tip[1])), pen)
            else:
                pen_prev = None
            if esc.get("portada") and fi == n - int(BORRADO * FPS) - 3:
                portada = frame.copy()
            ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg falló")
    if portada:
        portada.save(os.path.join(out, f"portada-{spec['slug']}.jpg"), "JPEG", quality=92)
    tr = spec["texto_redes"]
    base = "#CafeDeIA #InteligenciaArtificial #IAenEspañol"
    ig = f"{tr['hook']}\n\n{tr['body']}\n\n💾 Guárdalo y compártelo con alguien curioso.\n👉 La historia completa está en cafedeia.com (enlace en la bio) ☕\n\n{base} {tr['tags']}"
    fb = f"{tr['hook']}\n\n{tr['body']}\n\n👉 Léela en cafedeia.com: {spec['url']}\n\n{base} {tr['tags']}"
    open(os.path.join(out, "textos-reel.txt"), "w").write("\n".join([
        "TEXTOS DEL REEL — Café de IA (Historias de la IA, formato pizarra)",
        f"Artículo: {spec['url']}", f"Video: reel-{spec['slug']}.mp4 ({total:.0f} s, sin música: añade un audio desde Instagram)",
        f"Portada sugerida: portada-{spec['slug']}.jpg", "",
        "— INSTAGRAM (reel) —", ig, "", "— FACEBOOK / THREADS —", fb, ""]))
    print("listo:", mp4, f"{total:.1f} s")


if __name__ == "__main__":
    main()
