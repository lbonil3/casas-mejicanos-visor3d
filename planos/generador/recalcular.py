# -*- coding: utf-8 -*-
"""Recalcula las fórmulas del Excel de costos con LibreOffice y guarda los resultados dentro del archivo.

presu2.py escribe el Excel con fórmulas pero sin valores calculados; los planos (hojas F-02 a F-06) leen esos
valores, así que este paso va siempre después de presu2.py y antes de hacer_planos.py.
Abrir el archivo en Excel o LibreOffice y guardarlo hace lo mismo.
"""
import os, sys, shutil, subprocess, tempfile
import rutas

def recalcular(xlsx=rutas.XLSX):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe: sys.exit("No encontré LibreOffice (soffice). Instalalo, o abrí el Excel y guardalo a mano.")
    with tempfile.TemporaryDirectory() as d:
        perfil = "file://" + os.path.join(d, "perfil")
        subprocess.run([exe, f"-env:UserInstallation={perfil}", "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", d, xlsx], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        shutil.copyfile(os.path.join(d, os.path.basename(xlsx)), xlsx)
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, data_only=True); vacias = errores = 0
    wf = openpyxl.load_workbook(xlsx)
    for ws in wf:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    v = wb[ws.title][c.coordinate].value
                    if v is None: vacias += 1
                    elif isinstance(v, str) and v.startswith("#"): errores += 1
    print(f"recalculado: {os.path.relpath(xlsx)} (fórmulas sin valor: {vacias}, con error: {errores})")
    if errores: sys.exit(1)

if __name__ == "__main__": recalcular()
