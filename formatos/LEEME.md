# Formatos semanales de Café de IA

Dos formatos nuevos para Instagram (también sirven para Facebook). Solo usan Pillow y ffmpeg, sin navegador.

## Carrusel "Habilidad del día"
- `herramientas/carrusel.py spec.json carpeta` crea portada + una tarjeta por paso + cierre que invita a guardar (1080x1350).
- Los pasos se copian de la sección "paso a paso" de la entrada de Habilidad del día (categoría 57). No se inventa nada.
- Salida: `NN-slug.jpg`, `textos-carrusel.txt`, `carrusel.zip`.

## Reel tipo pizarra (uno por semana)
- `herramientas/reel_pizarra.py spec.json carpeta` crea un video vertical 1080x1920 de 20 a 40 s, con texto escrito a mano y dibujos animados sobre una pizarra blanca.
- El guion sale de una historia de IA del sitio (categoría 56); cada dato del video tiene que estar en el artículo.
- Va sin música: se añade un audio desde Instagram al subirlo.
- Salida: `reel-slug.mp4`, `portada-slug.jpg`, `textos-reel.txt`.

## Carpetas
- `formatos/AAAA-MM-DD/carrusel-slug/` y `formatos/AAAA-MM-DD/reel-slug/`, cada una con su `spec.json`.
- `herramientas/fuentes/`: Poppins y Caveat (licencia OFL incluida).
- No toca `tarjetas/` ni `destacadas/`, que son de otras tareas.
