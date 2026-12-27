# -*- coding: utf-8 -*-
"""Opción D — genera el juego de planos.

    python3 hacer_planos.py                 # los dos PDF: tabloide 11x17 y formato OPAMSS 22x40
    python3 hacer_planos.py tabloide        # solo el tabloide
    python3 hacer_planos.py opamss          # solo el de OPAMSS (mismo dibujo, hoja 22x40 con cuadro de profesionales)
    python3 hacer_planos.py revisar         # revisión automática de textos (encimados o fuera de la hoja), en los dos formatos
    python3 hacer_planos.py hoja A-07 A-12  # solo esas hojas, a out.pdf
    python3 md.py                           # revisión geométrica del modelo
"""
import os, sys
from collections import Counter
import dd, dr, md, armar

PDF_TABLOIDE = os.path.normpath(os.path.join(dd.AQUI, "..", "Planos_Opcion_D_Edificio_Mixto_11x17.pdf"))

PDF_OPAMSS = os.path.normpath(os.path.join(dd.AQUI, "..", "Planos_Opcion_D_Edificio_Mixto_OPAMSS_22x40.pdf"))

def main(args):
    modo = args[0] if args else "todo"
    obs = md.checks()
    print("modelo:", "sin observaciones" if not obs else obs)
    if modo in ("todo", "tabloide"): print(armar.run(out=PDF_TABLOIDE))
    if modo in ("todo", "opamss"):
        dr.OPAMSS["on"] = True; print(armar.run(out=PDF_OPAMSS)); dr.OPAMSS["on"] = False
    if modo == "revisar":
        for op in (False, True):
            dr.ISSUES.clear(); dr.CHECK["on"] = True; dr.OPAMSS["on"] = op
            armar.run(out=os.path.join(dd.AQUI, "out.pdf")); dr.CHECK["on"] = False; dr.OPAMSS["on"] = False
            print("opamss" if op else "tabloide", "- hojas con observaciones:", dict(Counter(i[0] for i in dr.ISSUES)))
            for i in dr.ISSUES[:300]: print(" ", i)
    if modo == "hoja": print(armar.run(only=args[1:]))

if __name__ == "__main__":
    main(sys.argv[1:])
