# Tarjetas para redes de Café de IA

- `tarjeta.py`: genera tarjetas 1080x1350 (claro/oscuro alternado), `textos-redes.txt` y `tarjetas.zip`.
  Uso: `python3 tarjeta.py spec.json carpeta_salida [light|dark]`. Requiere Playwright + Chromium y Pillow.
- `ejemplos.json`: 15 ilustraciones de referencia (HTML) para inspirar las nuevas.
- `registro.json`: qué entradas ya tienen tarjeta y con qué tema terminó la última.
- Cada día la tarea programada deja las tarjetas nuevas en `tarjetas/AAAA-MM-DD/`.
