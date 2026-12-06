import rutas
import sys, importlib
import dr
from matplotlib.backends.backend_pdf import PdfPages
import sa, sb, sc, sd, se, sh, sel, sg, sv, sp, sq, shi, sx, sn, sk, sf, sz, sel9, sm, sm2, sel10, sh10, sa10, sf2, sf3, sf4, sf5, sf6, sf7
REG = [
 ("G-00", "Portada e índice", sg.G00), ("G-01", "Normativa, cumplimiento y áreas", sg.G01), ("G-02", "Simbología y abreviaturas", sg.G02),
 ("G-03", "Concepto y estrategia de diseño", sn.G03), ("G-04", "Análisis del sitio y parámetros urbanos", sn.G04),
 ("G-05", "Coordinación de instalaciones y estructura", sn.G05),
 ("P-01", "Perspectivas renderizadas", sp.P01), ("P-02", "Fachada sur a color", sp.P02), ("P-03", "Fachadas oriente y norte a color", sp.P03),
 ("P-04", "Planta de presentación PB", sp.P04), ("P-05", "Planta de presentación típica", sp.P05),
 ("T-01", "Topografía y terracería (preliminar)", sx.T01), ("T-02", "Trazo y nivelación", sa10.T02),
 ("A-00", "Portadilla de arquitectura", sz.A00),
 ("A-01", "Planta de conjunto y datos del terreno", sa.A01),
 ("A-02", "Planta arquitectónica PB", sa.A02), ("A-03", "Planta arquitectónica N1", sa.A03), ("A-04", "Planta arquitectónica N2", sa.A04),
 ("A-05", "Planta acotada PB", sa.A05), ("A-06", "Planta acotada típica", sa.A06), ("A-07", "Planta de azotea", sa.A07),
 ("A-08", "Cielos e iluminación PB", sa.A08), ("A-09", "Cielos e iluminación típica", sa.A09),
 ("A-10", "Fachada sur", sb.A10), ("A-11", "Fachadas oriente y poniente", sb.A11), ("A-12", "Fachada norte y patio", sb.A12),
 ("A-13", "Sección A-A", sb.sec_sheet_AA), ("A-14", "Secciones B-B y C-C", sb.A14), ("A-15", "Secciones D-D y E-E", sb.A15),
 ("A-16", "Escalera común", sc.A16), ("A-17", "Corte por fachada y detalles", sc.A17), ("A-18", "Baños apartamento A", sc.A18),
 ("A-19", "Baños apartamento B", sc.A19), ("A-20", "Cocinas", sc.A20),
 ("A-21", "Puertas", sd.A21), ("A-22", "Ventanas e iluminación", sd.A22), ("A-23", "Acabados", sd.A23),
 ("A-24", "Seguridad y evacuación", sd.A24), ("A-25", "Detalles exteriores", sd.A25),
 ("A-26", "Despiece de pisos cerámicos", sx.A26), ("A-27", "Herrería: barandales, rejas y pérgolas", sx.A27), ("A-28", "Jardinería y paisajismo", sx.A28),
 ("A-29", "Detalles de ventanas, puertas y herrajes", sk.A29), ("A-30", "Detalles de impermeabilización de azotea", sk.A30),
 ("A-31", "Carpintería: cocina, clósets y baño", sk.A31),
 ("A-32", "Apartamento C: planta, baño y cocina", sc.A32),
 ("A-33", "Despiece de pisos de planta baja", sa10.A33), ("A-34", "Isométrico explotado por nivel", sa10.A34), ("A-35", "Velas de sombra de azotea", sa10.A35),
 ("E-00", "Portadilla de estructura", sz.E00),
 ("E-01", "Notas estructurales", se.E01), ("E-02", "Fundaciones", se.E02), ("E-03", "Detalles de fundaciones", se.E03),
 ("E-04", "Entrepisos", se.E04), ("E-05", "Azotea", se.E05), ("E-06", "Columnas y vigas", se.E06), ("E-07", "Escalera y cisterna", se.E07), ("E-08", "Resumen del análisis sísmico", se.E08),
 ("E-09", "Despiece de vigas, ejes A y B", sv.E09), ("E-10", "Despiece de vigas, ejes 1 a 8 y C", sv.E10),
 ("E-11", "Columna típica, nudos y anclajes", sv.E11), ("E-12", "Losa, juntas de muros y pretil", sv.E12),
 ("E-13", "Isométrico estructural", sv.E13),
 ("E-14", "Planilla de acero: cimentación y columnas", sq.E14), ("E-15", "Planilla de acero: vigas, losas y resumen", sq.E15),
 ("E-16", "Memoria de cálculo: cargas y sismo", sm.E16), ("E-17", "Memoria de cálculo: columnas y nudos", sm.E17), ("E-18", "Memoria de cálculo: vigas y zapatas", sm.E18), ("E-19", "Modelo de análisis y diagramas, eje B", sm.E19), ("E-20", "Modelo de análisis en isométrico", sm.E20),
 ("E-21", "Modelo de análisis y diagramas, eje 3", sm.E21), ("E-22", "Memoria de cálculo: zapatas", sm2.E22), ("E-23", "Memoria de cálculo: losa", sm2.E23), ("E-24", "Memoria de cálculo: escalera y cisterna", sm2.E24),
 ("H-00", "Portadilla de instalaciones hidrosanitarias", sz.H00),
 ("H-01", "Notas y cálculos hidráulicos", sh.H01), ("H-02", "Agua potable PB", sh.H02), ("H-03", "Agua potable típica", sh.H03),
 ("H-04", "Diagramas verticales", sh.H04), ("H-05", "Aguas negras PB", sh.H05), ("H-06", "Aguas negras típica", sh.H06),
 ("H-07", "Aguas lluvias", sh.H07), ("H-08", "Detalles hidrosanitarios", sh.H08), ("H-09", "Isométricos de agua potable", shi.H09),
 ("H-10", "Isométrico de aguas negras y ventilación", sh10.H10), ("H-11", "Alturas de salidas por artefacto", sh10.H11), ("H-12", "Memoria de cálculo hidráulica", sh10.H12),
 ("EL-00", "Portadilla de instalaciones eléctricas", sz.EL00),
 ("EL-01", "Notas, simbología y unifilar", sel.EL01), ("EL-02", "Iluminación PB", sel.EL02), ("EL-03", "Iluminación típica", sel.EL03),
 ("EL-04", "Tomas y fuerza PB", sel.EL04), ("EL-05", "Tomas y fuerza típica", sel.EL05), ("EL-06", "Cuadros de carga", sel.EL06),
 ("EL-07", "Telecomunicaciones y tierra", sel.EL07), ("EL-08", "Luminarias y niveles de iluminación", sk.EL08), ("EL-09", "Detalles de tomas, interruptores y tablero", sel9.EL09),
 ("EL-10", "Elevaciones de pared con salidas: apto. A", sel10.EL10), ("EL-11", "Elevaciones de pared con salidas: apto. B", sel10.EL11), ("EL-12", "Elevaciones de pared con salidas: apto. C", sel10.EL12),
 ("EL-13", "Centro de medición, acometida y tierra", sel10.EL13), ("EL-14", "Alambrado de tableros de apartamento", sel10.EL14),
 ("F-00", "Portadilla de fases de construcción", sz.F00), ("F-01", "Logística de obra", sf.F01),
 ("F-02", "Secuencia constructiva: fases 1 a 4", sf2.F02), ("F-03", "Secuencia constructiva: fases 5 a 8", sf2.F03),
 ("F-04", "Cronograma, ruta crítica, hitos y personal", sf2.F04), ("F-05", "Flujo de caja y compras con anticipación", sf2.F05), ("F-06", "Plan de colados y apuntalamiento", sf2.F06),
 ("F-07", "Manual paso a paso (1 de 4)", sf3.F07), ("F-08", "Manual paso a paso (2 de 4)", sf3.F08), ("F-09", "Manual paso a paso (3 de 4)", sf3.F09), ("F-10", "Manual paso a paso (4 de 4)", sf3.F10),
 ("F-11", "Manual de detalle: columna", sf4.F11), ("F-12", "Manual de detalle: baño", sf4.F12), ("F-13", "Manual de detalle: electricidad", sf4.F13), ("F-14", "Manual de detalle: escalera y cocina", sf4.F14), ("F-15", "Manual de detalle: cisterna y bombeo", sf5.F15), ("F-16", "Manual de detalle: azotea", sf5.F16), ("F-17", "Manual de detalle: zapata y pared de bloque", sf6.F17), ("F-18", "Manual de detalle: losa y ventana", sf6.F18),
 ("F-19", "Manual de detalle: acero y concreto", sf7.F19), ("F-20", "Manual de detalle: uniones de tubería", sf7.F20), ("F-21", "Manual de detalle: acabados", sf7.F21), ("F-22", "Manual de detalle: puerta y cielo falso", sf7.F22),
]
def run(only=None, out=rutas.aqui("out.pdf")):
    dr.SHEETS[:] = [(c, t, "", f) for c, t, f in REG]
    with PdfPages(out) as pdf:
        for c, t, f in REG:
            if only and c not in only: continue
            f(pdf)
    if only is None:                         # Rev. J: renders y portadas recomprimidos en JPEG (el vector no cambia)
        import shrink, os
        tmp = out + ".tmp.pdf"; shrink.shrink(out, tmp); os.replace(tmp, out)
    return out
if __name__ == "__main__":
    args = sys.argv[1:]
    if "--opamss" in args: dr.OPAMSS["on"] = True; args.remove("--opamss")
    only = args or None
    print(run(only))
