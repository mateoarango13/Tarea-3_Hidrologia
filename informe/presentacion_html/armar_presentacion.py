"""Arma la exposición interactiva autocontenida informe/T3_202602_G01_presentacion.html.

Toma plantilla.html, incrusta cada figura {{IMG:ruta}} de figuras/ como PNG en base64 (reducida a 1600 px de
ancho para que el archivo no pese de más) y pega datos.json (de preparar_datos.py) en {{DATOS}}.
Uso: python informe/presentacion_html/armar_presentacion.py [--datos] [--compacta]
  --datos regenera datos.json antes; --compacta arma la versión de 10 pantallas (plantilla_compacta.html)
  en informe/T3_202602_G01_presentacion_compacta.html.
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
SALIDA = RAIZ / "informe" / "T3_202602_G01_presentacion.html"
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
    plantilla, salida = "plantilla.html", SALIDA
    if "--compacta" in sys.argv:
        plantilla, salida = "plantilla_compacta.html", RAIZ / "informe" / "T3_202602_G01_presentacion_compacta.html"
    html = (AQUI / plantilla).read_text(encoding="utf-8")
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", lambda m: imagen(m.group(1)), html)
    datos = (AQUI / "datos.json").read_text(encoding="utf-8").replace("</", "<\\/")
    html = html.replace("{{DATOS}}", datos)
    assert "{{" not in html, "quedó un marcador sin reemplazar"
    with open(salida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{salida.relative_to(RAIZ)}: {salida.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
