"""Crea index.html para entregar las tarjetas en una página.
Uso: python3 pagina.py carpeta_con_tarjetas [fecha]
Lee los .jpg y textos-redes.txt de la carpeta y escribe carpeta/index.html."""
import sys, os, re, html, glob, datetime
out=sys.argv[1]; fecha=sys.argv[2] if len(sys.argv)>2 else datetime.date.today().isoformat()
txt=open(os.path.join(out,"textos-redes.txt"),encoding="utf-8").read()
bloques=[b for b in txt.split("="*60)[1:] if b.strip()]
items=[]
for b in bloques:
    tit=re.search(r"^\s*\d+\s·\s(.+)$",b,re.M).group(1).strip()
    img=re.search(r"Tarjeta:\s*(\S+)",b).group(1)
    ig=b.split("— INSTAGRAM —")[1].split("— FACEBOOK / THREADS —")[0].strip()
    fb=b.split("— FACEBOOK / THREADS —")[1].strip()
    items.append((tit,img,ig,fb))
E=html.escape
cards="".join(f'''<section><h2>{E(t)}</h2><img src="{E(i)}" alt="{E(t)}" width="1080" height="1350">
<p class="tip">Para guardar la imagen: mantenla pulsada (celular) o clic derecho, Guardar imagen.</p>
<h3>Instagram</h3><pre id="ig{n}">{E(ig)}</pre><button data-t="ig{n}">Copiar texto de Instagram</button>
<h3>Facebook / Threads</h3><pre id="fb{n}">{E(fb)}</pre><button data-t="fb{n}">Copiar texto de Facebook</button></section>'''
 for n,(t,i,ig,fb) in enumerate(items))
page=f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tarjetas Café de IA</title>
<meta name="claude:search" content="Página con las tarjetas del día para redes de Café de IA: cada imagen vertical y debajo su texto para Instagram y para Facebook o Threads, con botones para copiar. Fondo café y crema.">
<style>:root{{color-scheme:light dark;--bg:light-dark(#f3e6d3,#2b1b14);--ink:light-dark(#2b1b14,#f3e6d3);--acc:#c8894b}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Poppins,system-ui,sans-serif}}
header{{background:var(--acc);color:#2b1b14;padding:20px 16px}}h1{{margin:0;font-size:34px;line-height:1.05}}
main{{max-width:720px;margin:auto;padding:16px}}section{{margin:0 0 40px}}h2{{font-size:22px;line-height:1.2}}
img{{width:100%;height:auto;border-radius:12px;display:block}}pre{{white-space:pre-wrap;background:light-dark(#fff8ee,#3a271e);padding:12px;border-radius:8px;font:15px/1.5 inherit}}
button{{min-height:44px;padding:8px 16px;border:0;border-radius:8px;background:#2b1b14;color:#f3e6d3;font:inherit;cursor:pointer}}
:root[data-theme=dark] button{{background:#c8894b;color:#2b1b14}}.tip{{font-size:14px;opacity:.8}}</style></head>
<body><header><h1>Tarjetas Café de IA</h1><p>{E(fecha)} · {len(items)} tarjeta(s)</p></header><main>{cards}</main>
<script>{{for(const b of document.querySelectorAll('button[data-t]'))b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.t).textContent);b.textContent='Copiado'}}catch(e){{b.textContent='No se pudo copiar'}}}})}}</script></body></html>'''
open(os.path.join(out,"index.html"),"w",encoding="utf-8").write(page)
print("index.html con",len(items),"tarjetas")
