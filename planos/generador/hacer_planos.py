# -*- coding: utf-8 -*-
"""Regenera el juego de planos Rev. L.

    python3 hacer_planos.py                 # los dos PDF (tabloide 11x17 y OPAMSS 22x40)
    python3 hacer_planos.py tabloide        # solo el tabloide
    python3 hacer_planos.py opamss          # solo el de OPAMSS
    python3 hacer_planos.py revisar         # revisión automática de textos (no escribe los PDF finales)
    python3 hacer_planos.py hoja A-17 F-12  # solo esas hojas, a generador/out.pdf (para probar un cambio)

Cada formato se genera en un proceso aparte, porque el formato se fija al importar los módulos de dibujo.
"""
import sys, os, time, subprocess
import rutas

def _uno(modo, hojas=()):
    import dr, build
    t = time.time()
    if modo == "opamss": dr.OPAMSS["on"] = True
    if modo in ("tabloide", "opamss"):
        out = rutas.PDF_TABLOIDE if modo == "tabloide" else rutas.PDF_OPAMSS
        build.run(None, out=out); print(f"{modo}: {os.path.relpath(out)} ({round(time.time() - t)} s)")
    elif modo in ("revisar", "revisar-opamss"):
        from collections import Counter
        dr.CHECK["on"] = True
        if modo.endswith("opamss"): dr.OPAMSS["on"] = True
        build.run(None, out=rutas.tmp("revision_planos.pdf"))
        print(modo, "- hojas con observaciones:", dict(Counter(i[0] for i in dr.ISSUES)))
        for i in dr.ISSUES[:200]: print(" ", i)
    elif modo == "hoja":
        print(build.run(list(hojas)))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "_uno": _uno(a[1], a[2:]); sys.exit(0)
    modos = {(): ["tabloide", "opamss"], ("tabloide",): ["tabloide"], ("opamss",): ["opamss"], ("revisar",): ["revisar", "revisar-opamss"]}
    if a and a[0] == "hoja": sys.exit(subprocess.call([sys.executable, __file__, "_uno", "hoja"] + a[1:]))
    if tuple(a) not in modos: print(__doc__); sys.exit(1)
    for m_ in modos[tuple(a)]:
        r = subprocess.call([sys.executable, os.path.abspath(__file__), "_uno", m_])
        if r: sys.exit(r)
