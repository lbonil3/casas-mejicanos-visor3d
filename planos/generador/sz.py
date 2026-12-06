"""Rev. J: portadillas por disciplina (A-00, E-00, H-00, EL-00, F-00)."""
import rutas
import os
import matplotlib.image as mpimg
import m
from dr import *

SEP = {
    "A": ("ARQUITECTURA", "Plantas, fachadas, secciones, detalles y acabados",
          "Diseño del edificio: distribución de los cinco apartamentos (cuatro en los niveles 1 y 2 y uno en planta baja), estacionamiento y servicios, escalera abierta, "
          "azotea transitable, cuadros de puertas, ventanas y acabados, y detalles constructivos.", "img", rutas.aqui("sep_A.jpg")),
    "E": ("ESTRUCTURA", "Predimensionamiento sismorresistente — revisión y firma del ingeniero",
          "Marcos de concreto reforzado con columnas de 0.40 × 0.55 y losas de vigueta y bovedilla; fundaciones, despieces, "
          "nudos, planillas de acero y resumen del análisis sísmico (derivas de 1.03 % y 1.24 %, límite 1.5 %).", "iso", None),
    "H": ("INSTALACIONES HIDROSANITARIAS", "Agua potable, aguas negras y aguas lluvias",
          "Cisterna de 6.5 m³ con equipo hidroneumático, distribución por apartamento con submedidores, bajantes y drenajes "
          "por sistemas separados, pruebas y coordinación con la estructura (G-05).", "img", rutas.aqui("sep_H.jpg")),
    "EL": ("INSTALACIONES ELÉCTRICAS", "Iluminación, fuerza, tableros y puesta a tierra",
           "Centro de medición con cinco medidores, tableros de 100 A por apartamento, iluminación LED con niveles verificados "
           "(EL-08), telecomunicaciones y sistema de tierra.", "img", rutas.aqui("sep_EL.jpg")),
    "F": ("FASES DE CONSTRUCCIÓN", "Logística, secuencia, cronograma y control de obra",
          "Organización del sitio por fase, secuencia constructiva en ocho fases, cronograma de 40 semanas, flujo de caja "
          "y los ocho puntos de espera que el propietario-supervisor libera con el ingeniero.", "phase", None),
}

def separator(code, key):
    def fn(pdf):
        title, sub, desc, kind, img = SEP[key]
        fig, fr = page(code, f"Portadilla — {title.capitalize()}", "Sin escala")
        x0, y0, W, H = 0.55, 1.45, 10.45, 9.2
        if kind == "img" and img and os.path.exists(img):
            ax = fig.add_axes([x0 / PW, y0 / PH, W / PW, H / PH]); ax.axis("off")
            im = mpimg.imread(img); h_, w_ = im.shape[:2]; r = W / H
            if w_ / h_ > r: c = int((w_ - h_ * r) / 2); im = im[:, c:w_ - c]
            else: c = int((h_ - w_ / r) / 2); im = im[c:h_ - c]
            ax.imshow(im, interpolation="lanczos")
        elif kind == "iso":
            import sv
            ax = fig.add_axes([(x0 + 0.3) / PW, (y0 + 0.4) / PH, (W - 0.6) / PW, (H - 0.8) / PH]); ax.axis("off"); ax.set_aspect("equal")
            (a, b, c_, d), _ = sv.iso_draw(ax, az=-38, el=30)
            ax.set_xlim(a - 0.5, b + 0.5); ax.set_ylim(c_ - 0.5, d + 0.5)
        else:
            import sf
            ax = fig.add_axes([(x0 + 0.3) / PW, (y0 + 0.4) / PH, (W - 0.6) / PW, (H - 0.8) / PH]); ax.axis("off"); ax.set_aspect("equal")
            proj, _ = sf.view(); sf.draw_lot(ax, proj)
            (a, b, c_, d), _ = sf.render(ax, sf.phase_items(4))
            ax.set_xlim(a - 1.0, b + 1.0); ax.set_ylim(c_ - 1.0, d + 1.0)
        # banda de texto
        xr = 11.35
        fr.add_patch(Rectangle((11.15, 1.45), 5.35, 9.2, fc="#1c1c1c", ec="none"))
        brand_mark(fr, xr, 9.45, 0.85, inverse=True)
        fr.text(xr, 9.05, key, fontsize=58, fontweight="bold", color="#3a3a3a", va="top")
        fr.text(xr, 7.55, title, fontsize=17 if len(title) < 22 else 13.5, fontweight="bold", color="white", va="top", wrap=True)
        fr.text(xr, 7.05 if len(title) < 22 else 7.10, sub, fontsize=7.2, color="#cfcfcf", va="top")
        notes_y = 6.65
        import textwrap
        for ln in textwrap.wrap(desc, 62):
            fr.text(xr, notes_y, ln, fontsize=6.4, color="#e6e6e6", va="top"); notes_y -= 0.15
        notes_y -= 0.25
        fr.text(xr, notes_y, "HOJAS DE ESTA SECCIÓN", fontsize=6.6, fontweight="bold", color="white", va="top"); notes_y -= 0.25
        items = [(c, t) for (c, t, s, f) in SHEETS if c.split("-")[0] == key and c != code]
        fs = 5.6 if len(items) <= 22 else 5.0
        dy = min(0.17, (notes_y - 1.75) / max(1, len(items)))
        for c, t in items:
            fr.text(xr, notes_y, c, fontsize=fs, fontweight="bold", color="#f47230", va="top")
            fr.text(xr + 0.55, notes_y, t, fontsize=fs, color="white", va="top"); notes_y -= dy
        save(pdf, fig)
    return fn

A00 = separator("A-00", "A"); E00 = separator("E-00", "E"); H00 = separator("H-00", "H"); EL00 = separator("EL-00", "EL"); F00 = separator("F-00", "F")
