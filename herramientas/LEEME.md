# Tarjetas para redes de Café de IA

- `tarjeta.py`: genera tarjetas 1080x1350 (claro/oscuro alternado), `textos-redes.txt` y `tarjetas.zip`.
  Uso: `python3 tarjeta.py spec.json carpeta_salida [light|dark]`. Requiere Playwright + Chromium y Pillow.
  Sin Chromium ni Poppins en la máquina: `npm install @sparticuz/chromium @fontsource/poppins` en una carpeta aparte, extrae Chromium con `node -e "import('@sparticuz/chromium').then(async m=>console.log(await m.default.executablePath()))"` (queda en /tmp/chromium) y ejecuta con `CHROMIUM_PATH=/tmp/chromium FONTSOURCE_DIR=<carpeta>/node_modules/@fontsource/poppins/files`.
- `pagina.py`: crea `index.html` (imágenes + textos con botón Copiar) para entregar las tarjetas en una página: `python3 pagina.py carpeta [AAAA-MM-DD]`.
- `ejemplos.json`: 15 ilustraciones de referencia (HTML) para inspirar las nuevas.
- `registro.json`: qué entradas ya tienen tarjeta y con qué tema terminó la última.
- Cada día la tarea programada deja las tarjetas nuevas en `tarjetas/AAAA-MM-DD/`.
