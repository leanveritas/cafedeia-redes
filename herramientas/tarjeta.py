"""Generador de tarjetas 1080x1350 de Café de IA.
Uso: python3 tarjeta.py spec.json carpeta_salida [primer_tema]
spec.json = lista de objetos: slug, cat (MAYÚSCULAS, ver CAT), title, sub, ill (HTML de la ilustración,
posicionado con absolute dentro de la zona top 170-700 px; usa las clases del CSS y chip()/timer()),
y para los textos: url, hook, body, tags. primer_tema = light|dark (alterna desde ahí).
Genera NN-slug.jpg, textos-redes.txt y tarjetas.zip en la carpeta de salida.
"""
import re, base64, asyncio, os, sys, json
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
F="/usr/share/fonts/truetype/google-fonts/Poppins-"
# Respaldo sin fuentes del sistema: Poppins de npm (@fontsource/poppins) si se indica FONTSOURCE_DIR
FS=os.environ.get("FONTSOURCE_DIR")
b64=lambda p: base64.b64encode(open(p,"rb").read()).decode()
ICON={"dark":b64(os.path.join(HERE,"icon_claro.png")),"light":b64(os.path.join(HERE,"icon_oscuro.png"))}
CAT={"HABILIDAD DEL DÍA":"#7eaa78","GUÍAS PRÁCTICAS":"#7eaa78","CURIOSIDAD":"#d2a05a","INVESTIGACIÓN":"#9a86e0",
     "SEGURIDAD Y PRIVACIDAD":"#d9708c","LANZAMIENTOS":"#dc6e5a","IA EN LATINOAMÉRICA":"#e3a857","EDUCACIÓN Y APRENDIZAJE":"#5fb0a8","CREADORES DE IA":"#7896c8","REGULACIÓN Y ÉTICA":"#c9a05a","EMPRESAS Y NEGOCIOS":"#6fa8d6"}

def chip(t,c="b",style=""):  # neon chip
    return f'<div class="chip {c}" style="{style}">{t}</div>'
def timer(t,style):
    return f'<div class="chip p" style="{style}"><svg width="40" height="40" viewBox="0 0 44 44"><circle cx="22" cy="24" r="17" fill="none" stroke="#b44cff" stroke-width="5"/><path d="M22 14v10l7 5" fill="none" stroke="#b44cff" stroke-width="5" stroke-linecap="round"/><path d="M16 3h12" stroke="#b44cff" stroke-width="5" stroke-linecap="round"/></svg>{t}</div>'

ILL={}
CSS='''
@font-face{font-family:PB;src:url(file://F%Bold.ttf)}@font-face{font-family:PM;src:url(file://F%Medium.ttf)}@font-face{font-family:PR;src:url(file://F%Regular.ttf)}
body{margin:0}
.c{width:1080px;height:1350px;background:var(--bg);position:relative;overflow:hidden}
.dark{--bg:#2b1b14;--fg:#f3e6d3;--mu:#bea891;--pan:#3d271c;--pan2:#1a100c;--ring:#462e21;--foot:#3d271c;--acc:#c8894b;--paper:#fffaf2;--ptx:#6e523e}
.light{--bg:#f3e6d3;--fg:#2b1b14;--mu:#6e523e;--pan:#2b1b14;--pan2:#fffaf2;--ring:#e2ccb0;--foot:#e4d0b6;--acc:#965c28;--paper:#fffaf2;--ptx:#6e523e}
.ring{position:absolute;left:640px;top:-220px;width:620px;height:620px;border:26px solid var(--ring);border-radius:50%;box-sizing:border-box}
.pill{position:absolute;left:90px;top:70px;color:#2b1b14;font:34px PM;padding:6px 28px;border-radius:33px}
.txt{position:absolute;left:90px;bottom:230px;width:900px}
h1{margin:0;font:72px/1.14 PB;color:var(--fg)}
.bar{width:120px;height:8px;margin:26px 0 22px}
.sub{font:40px PR;color:var(--mu)}
.foot{position:absolute;left:0;bottom:0;width:1080px;height:190px;background:var(--foot)}
.foot img{position:absolute;left:90px;top:43px;width:104px;height:104px}
.u{position:absolute;left:225px;top:42px;font:46px PB;color:var(--fg)}.h{position:absolute;left:225px;top:104px;font:32px PR;color:var(--mu)}
.m{position:absolute;right:90px;top:72px;font:32px PM;color:var(--acc)}
.chip{position:absolute;display:flex;align-items:center;gap:14px;background:#2b1b14;color:#f3e6d3;font:30px PB;padding:14px 26px;border-radius:20px;border:3px solid #2ee6ff;box-shadow:0 0 20px rgba(46,230,255,.5);white-space:nowrap}
.chip.p{border-color:#b44cff;box-shadow:0 0 20px rgba(180,76,255,.5)}
.win{position:absolute;background:var(--pan2);border-radius:20px;box-shadow:0 18px 40px rgba(0,0,0,.3);overflow:hidden;border:3px solid rgba(200,137,75,.5)}
.wbar{height:44px;background:#c8894b;display:flex;gap:10px;align-items:center;padding-left:18px}.wbar i{width:14px;height:14px;border-radius:50%;background:#fffaf2;opacity:.8}
.ln{height:14px;border-radius:7px;background:#bea891;opacity:.5}
.card{position:absolute;background:var(--pan2);border-radius:22px;border:4px solid #2ee6ff;box-shadow:0 0 24px rgba(46,230,255,.5);box-sizing:border-box}
.opt{font:22px PM;color:var(--mu);padding:9px 0;border-top:2px solid rgba(200,137,75,.35);display:flex;justify-content:space-between}.opt b{color:#2ee6ff}
.bub{position:absolute;background:#2b1b14;color:#f3e6d3;border-radius:26px 26px 26px 6px;padding:24px 28px;box-sizing:border-box;font:26px/1.38 PM;border:4px solid #2ee6ff;box-shadow:0 0 24px rgba(46,230,255,.5)}
.bub b{color:#2ee6ff;font-family:PB}
.bub.me{background:#c8894b;color:#fffaf2;border:none;box-shadow:0 12px 26px rgba(0,0,0,.2);border-radius:26px 26px 6px 26px}
.ttt{position:absolute;width:420px;height:420px;display:grid;grid-template-columns:repeat(3,1fr);gap:12px;background:#c8894b;border-radius:18px;padding:12px;box-sizing:border-box;transform:rotate(-4deg);box-shadow:0 18px 40px rgba(0,0,0,.3)}
.ttt div{background:var(--pan2);border-radius:10px;display:flex;align-items:center;justify-content:center;font:90px PB}
.ttt .x{color:#2ee6ff;text-shadow:0 0 14px rgba(46,230,255,.8)}.ttt .o{color:#b44cff;text-shadow:0 0 14px rgba(180,76,255,.8)}
.box{width:300px;height:62px;background:#d9b37a;border:4px solid #8a5a3c;border-radius:8px;margin-bottom:16px;display:flex;align-items:center;justify-content:center;gap:16px;box-shadow:0 8px 16px rgba(0,0,0,.2)}
.box span{width:22px;height:22px;border-radius:50%;background:#2ee6ff;box-shadow:0 0 8px #2ee6ff}.box span.v{background:#b44cff;box-shadow:0 0 8px #b44cff}.box span.b2{background:#c8894b;box-shadow:none}
pre.code{margin:0;padding:26px 30px;font:25px/1.6 PM;color:#f3e6d3;background:#1a100c;white-space:pre}
.code .k{color:#b44cff}.code .n{color:#2ee6ff}.code .s{color:#e3a857}
.big{position:absolute;color:var(--fg)}.big b{display:block;font:120px/1 PB;color:#2ee6ff;text-shadow:0 0 18px rgba(46,230,255,.55)}.big span{display:block;font:30px/1.35 PM;max-width:400px;margin-top:14px;color:var(--fg)}
.mtx{position:absolute;width:460px;height:420px;display:grid;grid-template-columns:1fr 1fr;gap:12px;transform:rotate(-3deg)}
.q{background:var(--pan2);border-radius:18px;padding:22px;box-sizing:border-box;box-shadow:0 10px 24px rgba(0,0,0,.2);display:flex;flex-direction:column;justify-content:space-between;border:3px solid rgba(200,137,75,.4)}
.q small{font:20px PM;color:var(--mu)}.q b{font:30px PB;color:var(--fg)}
.q.a{border:4px solid #b44cff;box-shadow:0 0 22px rgba(180,76,255,.5)}.q.a b{color:#b44cff}
.rack{position:absolute;width:260px;display:flex;flex-direction:column;gap:14px;top:300px !important}
.rack div{height:80px;background:#1a100c;border:4px solid #c8894b;border-radius:14px;position:relative}
.rack div:after{content:"";position:absolute;right:22px;top:30px;width:16px;height:16px;border-radius:50%;background:#2ee6ff;box-shadow:0 0 10px #2ee6ff}
.rack div:before{content:"";position:absolute;left:22px;top:34px;width:120px;height:10px;border-radius:5px;background:#6e523e}
.punch{position:absolute;width:520px;height:230px;background:#f3d9a8;border-radius:12px 12px 12px 12px;clip-path:polygon(36px 0,100% 0,100% 100%,0 100%,0 36px);box-shadow:0 18px 40px rgba(0,0,0,.3);padding:24px 30px;box-sizing:border-box}
.punch .ru{font:28px/1.3 sans-serif;font-weight:600;color:#2b1b14}.holes{position:relative;height:110px;margin-top:34px}.holes i{position:absolute;width:16px;height:30px;background:#2b1b14;border-radius:3px}
.term{position:absolute;background:#1a100c;color:#2ee6ff;font:26px/1.4 PM;padding:24px 28px;border-radius:18px;border:4px solid #2ee6ff;box-shadow:0 0 24px rgba(46,230,255,.5);box-sizing:border-box;text-shadow:0 0 8px rgba(46,230,255,.6)}
.sheet{position:absolute;background:#fffaf2;border-radius:16px;box-shadow:0 18px 40px rgba(0,0,0,.3);overflow:hidden}
.tr{display:flex;justify-content:space-between;padding:13px 24px;font:23px PR;color:#6e523e;border-bottom:2px solid #ead6bb}
.tr.th{background:#7eaa78;color:#2b1b14;font-family:PB}.tr.bad{background:rgba(217,112,140,.15);text-decoration:line-through}
.sheet.ok{border:4px solid #2ee6ff;box-shadow:0 0 24px rgba(46,230,255,.5)}.sheet.ok .tr{color:#2b1b14;font-family:PM}
.score{position:absolute;width:390px;background:#1a100c;border-radius:24px;border:4px solid #2ee6ff;box-shadow:0 0 24px rgba(46,230,255,.5);display:flex;flex-wrap:wrap;justify-content:space-around;align-items:center;padding:24px 18px;box-sizing:border-box;color:#f3e6d3}
.score div{text-align:center}.score small{display:block;font:20px PM;color:#bea891}.score b{font:64px PB;color:#2ee6ff}.score span{font:26px PB;color:#c8894b}
.score em{flex-basis:100%;text-align:center;font:24px PB;font-style:normal;letter-spacing:4px;color:#b44cff;margin-top:12px}
.cap{position:absolute;width:520px;background:#fffaf2;border-radius:20px;box-shadow:0 18px 40px rgba(0,0,0,.3);padding:28px;box-sizing:border-box}
.words{background:#ead6bb;border-radius:12px;height:120px;display:flex;align-items:center;justify-content:center;gap:30px}
.words span{display:inline-block;font:48px PB;color:#2b1b14;font-family:serif;font-weight:bold;filter:blur(.4px)}
.inp{margin-top:18px;border:3px solid #2ee6ff;border-radius:12px;padding:12px 18px;font:26px PM;color:#2b1b14;box-shadow:0 0 14px rgba(46,230,255,.5)}
.cap .row{margin-top:18px;display:flex;align-items:center;gap:14px;font:24px PM;color:#6e523e}.cap .row i{width:34px;height:34px;border:4px solid #7eaa78;border-radius:6px;display:inline-block}
.cmp{position:absolute;width:520px;background:#fffaf2;border-radius:20px;box-shadow:0 18px 40px rgba(0,0,0,.3);overflow:hidden;transform:rotate(-3deg)}
.cmp .r{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;padding:16px 22px;border-bottom:2px solid #ead6bb;font:25px PM;color:#6e523e;text-align:center}
.cmp .y{color:#5f9a58;font-size:30px}.cmp .n{color:#d9708c;font-size:30px}.cmp .r span:first-child{text-align:left;color:#2b1b14}
.cmp .hd{background:#7eaa78;color:#2b1b14;font-family:PB}.cmp .best{background:rgba(46,230,255,.18)}.cmp .best span:nth-child(2){color:#b44cff;font-size:34px;text-shadow:0 0 10px rgba(180,76,255,.7)}
'''.replace("F%",F)
if FS:
    CSS=CSS.replace("url(file://"+F+"Bold.ttf)","url(file://"+FS+"/poppins-latin-700-normal.woff2)").replace("url(file://"+F+"Medium.ttf)","url(file://"+FS+"/poppins-latin-500-normal.woff2)").replace("url(file://"+F+"Regular.ttf)","url(file://"+FS+"/poppins-latin-400-normal.woff2)")

def page(c,theme):
    pc=CAT[c["cat"]]
    barc="#2ee6ff" if theme=="dark" else "#b44cff"
    return f'''<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="c {theme}"><div class="ring"></div><div class="pill" style="background:{pc}">{c["cat"]}</div>
{c["ill"]}
<div class="txt"><h1 id="t">{re.sub(r"(\d+) (minutos|veces)",r"\1&nbsp;\2",c["title"])}</h1><div class="bar" style="background:{barc};box-shadow:0 0 12px {barc}"></div><div class="sub">{c["sub"]}</div></div>
<div class="foot"><img src="data:image/png;base64,{ICON[theme]}"><div class="u">cafedeia.com</div><div class="h">@cafedeia_oficial</div><div class="m">Lee más en el sitio</div></div>
</div><script>
const t=document.getElementById('t');let s=72;
function fit(){{while(t.offsetHeight>s*1.14*3+4&&s>52){{s-=2;t.style.fontSize=s+'px'}}}}
</script></body></html>'''


BASE="#CafeDeIA #InteligenciaArtificial #IAenEspañol"
def textos(spec,out):
    o=["TEXTOS PARA REDES — Café de IA","Instagram (enlace en la bio) y Facebook/Threads (enlace directo). El número coincide con la tarjeta.",""]
    for i,c in enumerate(spec,1):
        ig=f"{c['hook']}\n\n{c['body']}\n\n👉 Lee el artículo completo en cafedeia.com (enlace en la bio) ☕\n\n{BASE} {c['tags']}"
        fb=f"{c['hook']}\n\n{c['body']}\n\n👉 Léelo en cafedeia.com: {c['url']}\n\n{BASE} {c['tags']}"
        if len(fb)>500: raise SystemExit(f"Texto FB/Threads de {c['slug']} tiene {len(fb)} caracteres (máx. 500)")
        o+=["="*60,f"{i:02d} · {c['title']}",f"Tarjeta: {i:02d}-{c['slug']}.jpg",f"Artículo: {c['url']}","","— INSTAGRAM —",ig,"","— FACEBOOK / THREADS —",fb,""]
    open(os.path.join(out,"textos-redes.txt"),"w").write("\n".join(o))
async def main():
    spec=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    first=sys.argv[3] if len(sys.argv)>3 else "light"
    other={"light":"dark","dark":"light"}
    textos(spec,out)
    from PIL import Image
    async with async_playwright() as p:
        exe=os.environ.get("CHROMIUM_PATH")
        b=await (p.chromium.launch(executable_path=exe,args=["--no-sandbox","--disable-gpu","--single-process","--no-zygote"]) if exe else p.chromium.launch()); pg=await b.new_page(viewport={"width":1080,"height":1350})
        for i,c in enumerate(spec):
            theme=c.get("theme") or (first if i%2==0 else other[first])
            fn=os.path.join(out,f'{i+1:02d}-{c["slug"]}.html'); open(fn,"w").write(page(c,theme))
            await pg.goto("file://"+os.path.abspath(fn)); await pg.evaluate("document.fonts.ready")
            await pg.evaluate("fit()"); await pg.wait_for_timeout(150)
            png=fn[:-5]+".png"; await pg.screenshot(path=png)
            Image.open(png).convert("RGB").save(fn[:-5]+".jpg","JPEG",quality=90,optimize=True); os.remove(png); os.remove(fn)
        await b.close()
    import zipfile
    with zipfile.ZipFile(os.path.join(out,"tarjetas.zip"),"w") as z:
        for f in sorted(os.listdir(out)):
            if f.endswith(".jpg") or f=="textos-redes.txt": z.write(os.path.join(out,f),f)
    print("listo:",out)
if __name__=="__main__": asyncio.run(main())
