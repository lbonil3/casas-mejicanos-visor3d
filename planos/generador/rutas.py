# -*- coding: utf-8 -*-
"""Rutas del generador: todo es relativo a esta carpeta, así el juego se regenera en cualquier máquina."""
import os, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))          # planos/generador
PLANOS = os.path.dirname(AQUI)                              # planos/ (aquí quedan los PDF y el Excel)
ESTR = os.path.join(AQUI, "estructura")                     # modelo estructural y sus resultados
TMP = tempfile.gettempdir()
for _p in (ESTR, AQUI):
    if _p not in sys.path: sys.path.insert(0, _p)
XLSX = os.path.join(PLANOS, "Presupuesto_Apartamentos_Mejicanos_RevL.xlsx")
PDF_TABLOIDE = os.path.join(PLANOS, "Planos_Edificio_5_Apartamentos_RevL_11x17.pdf")
PDF_OPAMSS = os.path.join(PLANOS, "Planos_Edificio_5_Apartamentos_RevL_OPAMSS_22x40.pdf")
def aqui(*a): return os.path.join(AQUI, *a)
def estr(*a): return os.path.join(ESTR, *a)
def tmp(*a): return os.path.join(TMP, *a)
