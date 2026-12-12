"""Arma el ZIP de entrega (§7.1) desde el último commit y comprueba que corre desde cero.

  T3_202602_G02_Arango_Gomez_Salazar.zip
    └── T3_202602_G02_Arango_Gomez_Salazar/   archivos del commit actual (git archive HEAD)
          .git/                                historial completo (§3B.4)
          informe/T3_202602_G02_informe.pdf    (y la presentación) deben estar en el commit

Pasos: (1) exige el árbol de trabajo limpio, para que el ZIP sea exactamente un commit; (2) revisa
que estén los entregables obligatorios; (3) arma el ZIP fuera del repositorio; (4) lo descomprime en
otra carpeta y corre las pruebas allí, con el mismo intérprete de Python.

Uso: python codigo/armar_zip.py [--salida CARPETA] [--sin-probar]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOMBRE = "T3_202602_G02_Arango_Gomez_Salazar"
OBLIGATORIOS = ["README.md", "requirements.txt", "codigo", "datos", "parametros", "hipotesis", "auditoria", "ia",
                "resultados", "figuras", "informe/T3_202602_G02_informe.pdf", "informe/T3_202602_G02_presentacion.pdf"]


def git(*args: str, cwd: Path = RAIZ) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--salida", type=Path, default=RAIZ.parent, help="dónde dejar el ZIP (fuera del repositorio)")
    ap.add_argument("--sin-probar", action="store_true", help="no descomprimir ni correr las pruebas")
    args = ap.parse_args(argv)

    sucio = git("status", "--porcelain")
    if sucio.strip():
        print("El árbol de trabajo tiene cambios sin commit; el ZIP debe ser exactamente un commit:")
        print(sucio)
        return 2
    archivos = set(git("ls-files").splitlines())
    faltan = [o for o in OBLIGATORIOS if o not in archivos and not any(a.startswith(o + "/") for a in archivos)]
    for o in faltan:
        print(f"Falta en el commit: {o}")
    if any(o.endswith(".pdf") for o in faltan):
        print("Sin informe ni presentación no hay entrega completa; se arma igual para probar.")
    remoto = git("remote", "-v")
    if "@" in remoto.split("github.com")[0] if "github.com" in remoto else False:
        print("Atención: la URL del remoto parece tener credenciales; revise .git/config antes de entregar.")

    commit = git("rev-parse", "--short", "HEAD").strip()
    args.salida.mkdir(parents=True, exist_ok=True)
    destino = args.salida / f"{NOMBRE}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        tar = Path(tmp) / "arbol.tar"
        subprocess.run(["git", "archive", "--format=tar", "-o", str(tar), "HEAD"], cwd=RAIZ, check=True)
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            import tarfile
            with tarfile.open(tar) as t:
                for m in t.getmembers():
                    if m.isfile():
                        z.writestr(zipfile.ZipInfo(f"{NOMBRE}/{m.name}", date_time=(2026, 12, 13, 0, 0, 0)),
                                   t.extractfile(m).read(), compress_type=zipfile.ZIP_DEFLATED)
            for base, _, nombres in os.walk(RAIZ / ".git"):
                for n in nombres:
                    p = Path(base) / n
                    z.write(p, f"{NOMBRE}/{p.relative_to(RAIZ).as_posix()}")
    print(f"ZIP: {destino} ({destino.stat().st_size / 1e6:.1f} MB), commit {commit}")

    if args.sin_probar:
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(destino) as z:
            z.extractall(tmp)
        copia = Path(tmp) / NOMBRE
        estado = git("status", "--porcelain", cwd=copia)
        n_commits = git("rev-list", "--count", "HEAD", cwd=copia).strip()
        print(f"Copia descomprimida: git status {'limpio' if not estado.strip() else 'CON DIFERENCIAS'}; "
              f"{n_commits} commits en el historial")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "codigo/pruebas"], cwd=copia)
        print("Pruebas desde cero:", "OK" if r.returncode == 0 else f"FALLARON (código {r.returncode})")
        return r.returncode or (1 if estado.strip() else 0)


if __name__ == "__main__":
    sys.exit(main())
