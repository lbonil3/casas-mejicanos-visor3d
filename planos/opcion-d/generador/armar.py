# -*- coding: utf-8 -*-
"""Opción D — lista de hojas en orden y armado del PDF."""
import os, sys
import dd, dr, md
from matplotlib.backends.backend_pdf import PdfPages
import hojas_a, hojas_b, hojas_c, hojas_d

REG = [
    ("G-00", "Portada e índice de hojas", hojas_d.G00), ("G-01", "Datos del proyecto, cuadro de áreas y revisión normativa", hojas_d.G01),
    ("A-01", "Planta de conjunto, linderos y techos", hojas_d.A01),
    ("A-02", "Planta arquitectónica de planta baja", hojas_a.A02), ("A-03", "Planta arquitectónica tipo, niveles 2 y 3", hojas_a.A03),
    ("A-04", "Planta de azotea", hojas_a.A04), ("A-05", "Planta acotada de planta baja", hojas_a.A05), ("A-06", "Planta acotada tipo, niveles 2 y 3", hojas_a.A06),
    ("A-07", "Apartamento A: plantas amueblada y acotada", hojas_b.A07), ("A-08", "Apartamento B: plantas amueblada y acotada", hojas_b.A08),
    ("A-09", "Apartamento C: plantas amueblada y acotada", hojas_b.A09), ("A-10", "Local comercial y terraza cubierta", hojas_b.A10),
    ("A-11", "Estacionamiento, rampas de acera y niveles de planta baja", hojas_b.A11),
    ("A-12", "Fachada sur, sobre el Pasaje Quinta Amalia", hojas_c.A12), ("A-13", "Fachada de esquina y Av. Santiago · Elevación del patio", hojas_c.A13),
    ("A-14", "Cortes transversales A–A y B–B", hojas_c.A14), ("A-15", "Corte longitudinal C–C", hojas_c.A15), ("A-16", "Escalera abierta: plantas, corte y detalle", hojas_c.A16),
    ("A-17", "Baños tipo", hojas_b.A17), ("A-18", "Cocinas y lavado tipo", hojas_b.A18),
    ("A-19", "Cuadro de puertas y ventanas", hojas_d.A19), ("A-20", "Cuadro de acabados", hojas_d.A20), ("A-21", "Seguridad y evacuación", hojas_d.A21),
    ("E-01", "Estructura preliminar: ejes y columnas", hojas_d.E01), ("I-01", "Esquema de instalaciones y servicios", hojas_d.I01),
]
hojas_d.INDICE[:] = [(c, t) for c, t, f in REG]
dd.KEY.update({"A-02": ("lvl", "PLANTA BAJA"), "A-03": ("lvl", "NIVELES 2 Y 3"), "A-04": ("lvl", "AZOTEA"), "A-05": ("lvl", "PLANTA BAJA"), "A-06": ("lvl", "NIVELES 2 Y 3"),
                "A-12": ("fac", "S"), "A-13": ("fac", "O"), "A-14": ("cut", [("x", 5.6, "A"), ("x", 21.3, "B")]), "A-15": ("cut", [("ys", 9.0, "C")]), "A-16": ("cut", [("ys", 2.1, "D")])})

def run(only=None, out=None):
    out = out or os.path.join(dd.AQUI, "out.pdf")
    dr.SHEETS[:] = [(c, t, "", f) for c, t, f in REG]
    with PdfPages(out) as pdf:
        for c, t, f in REG:
            if only and c not in only: continue
            f(pdf)
    return out

if __name__ == "__main__":
    print(run(sys.argv[1:] or None))
