"""Esquemas de compartimentos de M1, M2 (HBV con nieve y Nash opcional) y M4 (§7.1, figuras mínimas).

Cajas = almacenamientos (estados), flechas = flujos, con los nombres de las variables del código.
Salida: figuras/esquemas/esquemas_modelos.png
Uso: python codigo/esquemas.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo_figuras import SERIE, TINTA, TINTA_2, aplicar_estilo  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
RELLENO = {"nieve": "#e3f4ef", "suelo": "#e8f0e3", "resp": "#e4edfb", "cauce": "#fdf0e0", "M1": "#e4edfb"}


def caja(ax, x, y, w, h, texto, tipo):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=RELLENO[tipo], ec=TINTA, lw=1.1))
    ax.text(x, y, texto, ha="center", va="center", fontsize=8.5, color=TINTA)


def flecha(ax, a, b, color=TINTA_2):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, lw=1.1, color=color, shrinkA=0, shrinkB=0))


def texto(ax, x, y, t, ha="left", tam=7.5):
    ax.text(x, y, t, fontsize=tam, color=TINTA, ha=ha, va="center")


def m1(ax):
    ax.set_title("M1 · reservorio con ET limitada\n(sin rutina de nieve)", fontsize=10)
    caja(ax, 0.30, 0.50, 0.42, 0.22, "S (mm)\nW = S + P", "M1")
    flecha(ax, (0.30, 0.95), (0.30, 0.61))
    texto(ax, 0.28, 0.85, "P", ha="right", tam=8.5)
    flecha(ax, (0.51, 0.56), (0.66, 0.76), color=SERIE[1])
    texto(ax, 0.40, 0.84, "E = min[W, ETp·min(1, W/Sc)]")
    flecha(ax, (0.30, 0.39), (0.30, 0.06), color=SERIE[0])
    texto(ax, 0.32, 0.22, "q = k(W − E)")


def m2(ax):
    ax.set_title("M2 · HBV con nieve por banda (y M2N con Nash)", fontsize=10)
    caja(ax, 0.30, 0.86, 0.40, 0.12, "SWE por banda (mm)\n5 bandas de elevación", "nieve")
    flecha(ax, (0.30, 1.00), (0.30, 0.92))
    texto(ax, 0.32, 0.975, "P, T por banda")
    texto(ax, 0.53, 0.86, "nevada si T < TT\nfusión = min[CFMAX·max(T − TT, 0), SWE*]", tam=7)
    caja(ax, 0.30, 0.60, 0.40, 0.12, "SM (mm), FC\nsuelo único de la cuenca", "suelo")
    flecha(ax, (0.30, 0.80), (0.30, 0.66))
    texto(ax, 0.32, 0.73, "entrada líquida Σ wᵢ(lluvia + fusión)ᵢ")
    flecha(ax, (0.50, 0.60), (0.66, 0.60), color=SERIE[1])
    texto(ax, 0.67, 0.60, "E = min[W, ETp·min(1, W/(LP·FC))]", tam=7)
    caja(ax, 0.30, 0.36, 0.40, 0.11, "U (mm) · superior", "resp")
    flecha(ax, (0.30, 0.54), (0.30, 0.415))
    texto(ax, 0.32, 0.48, "R = P(SM/FC)^β  y  X = max(0, W − FC)")
    caja(ax, 0.30, 0.13, 0.40, 0.11, "L (mm) · inferior", "resp")
    flecha(ax, (0.30, 0.305), (0.30, 0.185))
    texto(ax, 0.32, 0.245, "D = min(PERC, U*)")
    flecha(ax, (0.50, 0.36), (0.75, 0.36), color=SERIE[0])
    texto(ax, 0.625, 0.395, "q_r = k₁(U* − D)", ha="center")
    caja(ax, 0.87, 0.36, 0.22, 0.10, "Nash (M2N)\nn, k", "cauce")
    flecha(ax, (0.50, 0.13), (0.85, 0.13), color=SERIE[4])
    texto(ax, 0.66, 0.165, "q_b = k₂·L*", ha="center")
    flecha(ax, (0.87, 0.31), (0.87, 0.15), color=SERIE[0])
    flecha(ax, (0.87, 0.13), (0.87, 0.01), color=TINTA)
    texto(ax, 0.89, 0.06, "q = q_r (transitado) + q_b")


def m4(ax):
    ax.set_title("M4a / M4b · el mismo paso diario por unidad\nM4a: FCᵢ = FC común · M4b: FCᵢ = λ·AWCᵢ", fontsize=10)
    for i, x in enumerate([0.12, 0.31, 0.50, 0.69, 0.88]):
        caja(ax, x, 0.75, 0.16, 0.12, f"U{i + 1}\nSWE", "nieve")
        caja(ax, x, 0.52, 0.16, 0.12, "SM, FCᵢ", "suelo")
        caja(ax, x, 0.30, 0.16, 0.10, "U, L", "resp")
        flecha(ax, (x, 0.92), (x, 0.81))
        flecha(ax, (x, 0.69), (x, 0.58))
        flecha(ax, (x, 0.46), (x, 0.35))
        flecha(ax, (x, 0.25), (0.50, 0.08), color=SERIE[0])
    texto(ax, 0.50, 0.965, "P, T y ETp de cada unidad", ha="center")
    texto(ax, 0.50, 0.03, "q = Σ wᵢ·qᵢ   (wᵢ = Aᵢ/A)", ha="center", tam=8.5)


def main() -> int:
    aplicar_estilo()
    fig, ejes = plt.subplots(1, 3, figsize=(15, 5.6), gridspec_kw={"width_ratios": [0.8, 1.35, 1.1]})
    for ax, f in zip(ejes, (m1, m2, m4)):
        ax.set_xlim(0, 1.05)
        ax.set_ylim(0, 1.02)
        ax.set_axis_off()
        f(ax)
    fig.suptitle("Compartimentos (cajas, mm) y flujos (flechas, mm/d) de los modelos · Δt = 1 día",
                 fontsize=11, fontweight="bold", color=TINTA)
    fig.tight_layout()
    salida = RAIZ / "figuras" / "esquemas"
    salida.mkdir(parents=True, exist_ok=True)
    fig.savefig(salida / "esquemas_modelos.png")
    plt.close(fig)
    print(salida / "esquemas_modelos.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
