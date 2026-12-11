"""Punto de entrada único para los reels de Café de IA.

Uso:
  python3 reel.py <estilo> spec.json carpeta_salida
  python3 reel.py auto spec.json carpeta_salida     # elige el estilo de la semana
  python3 reel.py cual [AAAA-MM-DD]                  # solo dice qué estilo toca esa semana (hoy por defecto)

Estilos: pizarra, dibujo, cinetico, chat. Todos leen el mismo guion (ver reel_comun.py);
pizarra también acepta "escenas" con dibujos a mano.
Rotación: cuenta semanas (de lunes a domingo) desde el lunes 2026-12-07 y toma ESTILOS[semanas % 4],
así cada viernes toca uno distinto, también al cambiar de año.
"""
import datetime, os, runpy, sys

ESTILOS = ["cinetico", "chat", "pizarra", "dibujo"]
INICIO = datetime.date(2026, 12, 7)  # lunes de la semana en que empieza la rotación
HERE = os.path.dirname(os.path.abspath(__file__))


def de_la_semana(fecha=None):
    fecha = fecha or datetime.date.today()
    return ESTILOS[((fecha - INICIO).days // 7) % len(ESTILOS)]


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "cual":
        f = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else None
        print(de_la_semana(f))
        return
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    estilo = sys.argv[1]
    if estilo == "auto":
        estilo = de_la_semana()
    if estilo not in ESTILOS:
        raise SystemExit(f"Estilo desconocido: {estilo}. Usa uno de {ESTILOS} o auto")
    print("estilo:", estilo)
    sys.path.insert(0, HERE)
    sys.argv = [f"reel_{estilo}.py", sys.argv[2], sys.argv[3]]
    runpy.run_path(os.path.join(HERE, f"reel_{estilo}.py"), run_name="__main__")


if __name__ == "__main__":
    main()
