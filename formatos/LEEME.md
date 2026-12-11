# Formatos semanales de Café de IA

Formatos nuevos para Instagram (también sirven para Facebook). Solo usan Pillow y ffmpeg, sin navegador.

## Carrusel "Habilidad del día"
- `herramientas/carrusel.py spec.json carpeta` crea portada + una tarjeta por paso + cierre que invita a guardar (1080x1350).
- Los pasos se copian de la sección "paso a paso" de la entrada de Habilidad del día (categoría 57). No se inventa nada.
- Salida: `NN-slug.jpg`, `textos-carrusel.txt`, `carrusel.zip`.

## Reel semanal (uno por viernes, cuatro estilos que rotan)
Todos hacen un video vertical 1080x1920 de 25 a 40 s, sin música (el audio se añade desde Instagram al subirlo), sin logos de otras marcas ni personas reales.

| Estilo | Cómo se ve |
|---|---|
| `pizarra` | Texto escrito a mano y dibujos que aparecen con un rotulador sobre una pizarra blanca; se borra entre escenas. |
| `dibujo` | Dibujo animado con dos mascotas propias: Taza (la taza de café que narra) y Robi (un robot que pregunta). Bocadillos que se escriben solos y una pegatina con la cifra clave. |
| `cinetico` | Fondo café oscuro, la cifra clave entra de golpe con brillo neón y las frases suben palabra a palabra; las palabras entre `*asteriscos*` salen en neón. |
| `chat` | Una conversación de mensajería con "Café de IA": burbujas que se escriben con los tres puntitos, la cifra clave en neón dentro de la burbuja. |

Comandos (desde la raíz del repositorio):
- `python3 formatos/herramientas/reel.py <pizarra|dibujo|cinetico|chat> spec.json carpeta` crea el reel en ese estilo.
- `python3 formatos/herramientas/reel.py auto spec.json carpeta` usa el estilo que toca esta semana.
- `python3 formatos/herramientas/reel.py cual [AAAA-MM-DD]` solo dice qué estilo toca esa semana.

Rotación: cuenta semanas desde el lunes 2026-12-07 y va en este orden: cinetico, chat, pizarra, dibujo, y vuelta a empezar. Viernes 11/12 cinetico, 18/12 chat, 25/12 pizarra, 1/1 dibujo, 8/1 cinetico. Sigue igual al cambiar de año.

El guion es el mismo para los cuatro estilos (detalle en `herramientas/reel_comun.py`):
```json
{"slug": "maquina-menace", "url": "https://cafedeia.com/...",
 "guion": [{"grande": "1961", "texto": "Un científico construyó una IA con *cajas de fósforos*", "quien": "narrador"},
           {"texto": "¿Y cómo aprendía?", "quien": "tu"}],
 "cierre": "La historia completa está en",
 "texto_redes": {"hook": "...", "body": "...", "tags": "#..."}}
```
- Sale de una historia de IA del sitio (categoría 56). Cada dato del video tiene que estar en el artículo; no se inventa nada.
- 5 a 8 frases cortas. `grande` es opcional: una cifra o palabra corta que se destaca. `quien` es `narrador`, `tu` o `robot`.
- `pizarra` también acepta `escenas` con dibujos colocados a mano (ver `reel_pizarra.py`).
- Salida: `reel-slug.mp4`, `portada-slug.jpg`, `textos-reel.txt` (texto para la publicación).

Muestras del 2026-12-11: `reel-test-de-turing` (pizarra), `reel-dibujo-maquina-menace`, `reel-cinetico-recaptcha`, `reel-chat-lamda`.

## Carpetas
- `formatos/AAAA-MM-DD/carrusel-slug/` y `formatos/AAAA-MM-DD/reel-<estilo>-slug/`, cada una con su `spec.json`.
- `herramientas/fuentes/`: Poppins y Caveat (licencia OFL incluida).
- No toca `tarjetas/` ni `destacadas/`, que son de otras tareas.
