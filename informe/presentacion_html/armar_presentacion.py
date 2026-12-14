"""Arma la exposición interactiva autocontenida informe/T3_202602_G02_presentacion.html.

Toma plantilla.html, incrusta cada figura {{IMG:ruta}} de figuras/ como PNG en base64 (reducida a 1600 px de
ancho para que el archivo no pese de más) y pega datos.json (de preparar_datos.py) en {{DATOS}}.
Uso: python informe/presentacion_html/armar_presentacion.py [--datos]   (--datos regenera datos.json antes)
"""
from __future__ import annotations

import base64
import io
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
SALIDA = RAIZ / "informe" / "T3_202602_G02_presentacion.html"
ANCHO_MAX = 1600


def imagen(ruta: str) -> str:
    f = RAIZ / "figuras" / ruta
    im = Image.open(f)
    if im.width > ANCHO_MAX:
        im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.convert("RGB").save(b, "PNG", optimize=True) if im.mode not in ("RGB", "RGBA") else im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode("ascii")


def main() -> int:
    if "--datos" in sys.argv:
        subprocess.run([sys.executable, str(AQUI / "preparar_datos.py")], check=True)
    html = (AQUI / "plantilla.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", lambda m: imagen(m.group(1)), html)
    datos = (AQUI / "datos.json").read_text(encoding="utf-8").replace("</", "<\\/")
    html = html.replace("{{DATOS}}", datos)
    assert "{{" not in html, "quedó un marcador sin reemplazar"
    SALIDA.write_text(html, encoding="utf-8", newline="\n")
    print(f"{SALIDA.relative_to(RAIZ)}: {SALIDA.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
