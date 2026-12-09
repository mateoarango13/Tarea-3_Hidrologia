"""Estilo común de las figuras de la Tarea 3 (colores, tintas y ejes), para que todas se vean igual.

Paleta categórica validada para daltonismo (orden fijo, no se cicla) y par divergente
azul ↔ rojo con gris neutro para clases ordenadas (seco · medio · húmedo).
Uso: from estilo_figuras import aplicar_estilo, SERIE, SECO, MEDIO, HUMEDO
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TINTA = "#191919"          # texto principal
TINTA_2 = "#666666"        # ejes, leyendas, subtítulos
REJILLA = "#e7e7e7"
EJE = "#c2c2c2"
SUPERFICIE = "#ffffff"

# Categórica, en este orden: azul, naranja, aguamarina, amarillo, magenta, verde, violeta, rojo
SERIE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

# Divergente para clases de año: húmedo (azul) · medio (gris neutro) · seco (rojo)
HUMEDO, MEDIO, SECO = "#257de0", "#b4b4b4", "#ec4647"


def aplicar_estilo() -> None:
    plt.rcParams.update({
        "figure.facecolor": SUPERFICIE,
        "axes.facecolor": SUPERFICIE,
        "axes.edgecolor": EJE,
        "axes.labelcolor": TINTA_2,
        "axes.titlecolor": TINTA,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": REJILLA,
        "grid.linewidth": 0.6,
        "xtick.color": TINTA_2,
        "ytick.color": TINTA_2,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "legend.frameon": False,
        "lines.linewidth": 1.6,
        "font.family": "sans-serif",
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    })
