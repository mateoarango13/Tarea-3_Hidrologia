"""
fao56.py — Ecuaciones de FAO-56 (Allen et al., 1998) usadas en el punto 1.

Cada función cita el número de ecuación de FAO-56. Funcionan con escalares, arreglos de numpy
o series de pandas. Unidades: T en °C, presiones en kPa, radiación en MJ m-2 d-1, viento en
m s-1, z en m, latitud en grados (negativa en el hemisferio sur).

verificar_ejemplo18() reproduce el Ejemplo 18 de FAO-56 (Bruselas, 6 de julio). Lo llama
15_eto_fao56.py y se detiene si la implementación no lo reproduce.

Referencia: Allen, R. G., Pereira, L. S., Raes, D. y Smith, M. (1998). Crop evapotranspiration:
Guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56. Roma: FAO.
https://www.fao.org/4/x0490e/x0490e00.htm
"""
from __future__ import annotations

import numpy as np

SIGMA = 4.903e-9      # constante de Stefan-Boltzmann [MJ K-4 m-2 d-1]
LAMBDA = 2.45         # calor latente de vaporización [MJ kg-1]; 1/LAMBDA = 0.408
GSC = 0.0820          # constante solar [MJ m-2 min-1]
ALBEDO_PASTO = 0.23   # albedo del pasto de referencia


def presion_altitud(z):
    """Presión atmosférica [kPa] a la elevación z [m] (ec. 7)."""
    return 101.3 * ((293.0 - 0.0065 * np.asarray(z, dtype=float)) / 293.0) ** 5.26


def gamma_psicrometrica(p):
    """Constante psicrométrica [kPa °C-1] (ec. 8)."""
    return 0.665e-3 * p


def e_sat(t):
    """Presión de vapor de saturación e°(T) [kPa] (ec. 11)."""
    return 0.6108 * np.exp(17.27 * t / (t + 237.3))


def es_diaria(tmax, tmin):
    """Presión de vapor de saturación media diaria [kPa] (ec. 12): promedio de e°(Tmáx) y e°(Tmín)."""
    return 0.5 * (e_sat(tmax) + e_sat(tmin))


def pendiente_delta(t):
    """Pendiente de la curva de saturación Δ [kPa °C-1] (ec. 13)."""
    return 4098.0 * e_sat(t) / (t + 237.3) ** 2


def ra_extraterrestre(dia_juliano, lat_grados):
    """Radiación extraterrestre Ra [MJ m-2 d-1] (ec. 21, 23, 24 y 25)."""
    j = np.asarray(dia_juliano, dtype=float)
    phi = np.radians(lat_grados)
    dr = 1 + 0.033 * np.cos(2 * np.pi * j / 365)              # ec. 23
    delta = 0.409 * np.sin(2 * np.pi * j / 365 - 1.39)          # ec. 24
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(delta), -1, 1))  # ec. 25
    return 24 * 60 / np.pi * GSC * dr * (ws * np.sin(phi) * np.sin(delta)
                                         + np.cos(phi) * np.cos(delta) * np.sin(ws))


def horas_luz(dia_juliano, lat_grados):
    """Duración astronómica del día N [h] (ec. 34)."""
    j = np.asarray(dia_juliano, dtype=float)
    phi = np.radians(lat_grados)
    delta = 0.409 * np.sin(2 * np.pi * j / 365 - 1.39)
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(delta), -1, 1))
    return 24 / np.pi * ws


def rso_cielo_despejado(ra, z):
    """Radiación solar de cielo despejado Rso [MJ m-2 d-1] (ec. 37)."""
    return (0.75 + 2e-5 * z) * ra


def rns_pasto(rs):
    """Radiación neta de onda corta del pasto de referencia Rns [MJ m-2 d-1] (ec. 38)."""
    return (1 - ALBEDO_PASTO) * rs


def rnl_fao(tmax, tmin, ea, rs, rso):
    """Radiación neta de onda larga saliente Rnl [MJ m-2 d-1] (ec. 39). Positiva = pérdida.

    Rs/Rso se limita a 1.0, como indica FAO-56."""
    cociente = np.minimum(np.asarray(rs, dtype=float) / np.asarray(rso, dtype=float), 1.0)
    t4 = 0.5 * ((tmax + 273.16) ** 4 + (tmin + 273.16) ** 4)
    return SIGMA * t4 * (0.34 - 0.14 * np.sqrt(ea)) * (1.35 * cociente - 0.35)


def u2_desde_uz(uz, z):
    """Viento a 2 m desde el viento a z m sobre pasto (ec. 47, perfil logarítmico)."""
    return uz * 4.87 / np.log(67.8 * z - 5.42)


def g_mensual(t_mes_anterior, t_mes_siguiente):
    """Flujo de calor del suelo mensual G [MJ m-2 d-1] (ec. 43)."""
    return 0.07 * (t_mes_siguiente - t_mes_anterior)


def eto_terminos(tmax, tmin, ea, rs, u2, dia_juliano, lat_grados, z, g=0.0, p=None):
    """ETo FAO-56 (ec. 6) y todos sus términos intermedios.

    Devuelve un diccionario con: tmed, delta, gamma, es, ea, vpd, ra, rso, rns, rnl, rn,
    termino_radiativo, termino_aerodinamico, eto [mm d-1] y eeq (evaporación de equilibrio,
    Δ/(Δ+γ)·(Rn−G)/λ [mm d-1]).
    Tmed = (Tmáx + Tmín)/2 (ec. 9); p por defecto según la elevación z (ec. 7)."""
    tmed = 0.5 * (tmax + tmin)
    if p is None:
        p = presion_altitud(z)
    gam = gamma_psicrometrica(p)
    dlt = pendiente_delta(tmed)
    es = es_diaria(tmax, tmin)
    vpd = es - ea
    ra = ra_extraterrestre(dia_juliano, lat_grados)
    rso = rso_cielo_despejado(ra, z)
    rns = rns_pasto(rs)
    rnl = rnl_fao(tmax, tmin, ea, rs, rso)
    rn = rns - rnl
    den = dlt + gam * (1 + 0.34 * u2)
    rad = 0.408 * dlt * (rn - g) / den
    aero = gam * (900.0 / (tmed + 273.0)) * u2 * vpd / den
    eeq = dlt / (dlt + gam) * (rn - g) / LAMBDA
    return {"tmed": tmed, "delta": dlt, "gamma": gam, "es": es, "ea": ea, "vpd": vpd,
            "ra": ra, "rso": rso, "rns": rns, "rnl": rnl, "rn": rn,
            "termino_radiativo": rad, "termino_aerodinamico": aero, "eto": rad + aero, "eeq": eeq}


def verificar_ejemplo18() -> list[str]:
    """Reproduce el Ejemplo 18 de FAO-56 (Bruselas, 50°48'N, 100 m, 6 de julio, J = 187).

    Datos del ejemplo: Tmáx 21.5 °C, Tmín 12.3 °C, ea = 1.409 kPa (de HRmáx 84 % y HRmín 63 %),
    u2 = 2.078 m/s (10 km/h a 10 m), Rs = 22.07 MJ m-2 d-1 (de n = 9.25 h).
    Valores publicados: Δ 0.122, γ 0.0666, es 1.997, Ra 41.09, Rso 30.90, Rns 17.00,
    Rnl 3.71, Rn 13.28, ETo 3.9 mm/d. Lanza AssertionError si alguno no se reproduce."""
    r = eto_terminos(21.5, 12.3, 1.409, 22.07, 2.078, 187, 50 + 48 / 60, 100)
    publicados = {"delta": 0.122, "gamma": 0.0666, "es": 1.997, "ra": 41.09, "rso": 30.90,
                  "rns": 17.00, "rnl": 3.71, "rn": 13.28, "eto": 3.9}
    tolerancia = {"delta": 0.001, "gamma": 0.0002, "es": 0.002, "ra": 0.05, "rso": 0.05,
                  "rns": 0.02, "rnl": 0.02, "rn": 0.03, "eto": 0.05}
    lineas = []
    for k, v in publicados.items():
        ok = abs(float(r[k]) - v) <= tolerancia[k]
        lineas.append(f"{'OK   ' if ok else 'FALLA'} {k:5s} calculado {float(r[k]):8.4f}  publicado {v}")
        assert ok, f"FAO-56 ejemplo 18: {k} = {float(r[k]):.4f}, publicado {v}"
    return lineas


if __name__ == "__main__":
    print("\n".join(verificar_ejemplo18()))
