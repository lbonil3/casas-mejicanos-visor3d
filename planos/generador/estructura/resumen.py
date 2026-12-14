"""Resume los resultados del análisis y la revisión en sismo_resumen.json (lo leen E-13 y la memoria de cálculo).

    AX=1.27 python3 estructura/analisis.py rect40x55_b7 && AX=1.27 python3 estructura/revision.py rect40x55_b7 && python3 estructura/resumen.py
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import json, pickle
import rutas
V_ = "rect40x55_b7"
r = pickle.load(open(rutas.estr(f"res_{V_}.pkl"), "rb")); o = pickle.load(open(rutas.estr(f"rev_{V_}.pkl"), "rb"))
S = dict(W=float(r["W"]), V=float(r["V"]), Cs=float(r["Cs"]), T_A=float(r["T_A"]), AX=float(r["AX"]),
         levels=[dict(z=z, W=float(r["lv"][z]["W"]), F=float(r["Fz"][z])) for z in sorted(r["lv"])],
         modal=[dict(T=float(p["T"]), mx=float(p["mx"]), my=float(p["my"]), mr=float(p["mr"])) for p in r["modal"][:6]],
         drift=[dict(dir=d["dir"], z=d["z"], h=d["h"], de=float(d["de"]), pct=float(d["pct"]), tors=float(d["tors"])) for d in o["drift"]],
         col_dcr=float(max(c["dcr"] for c in o["columns"])), axial=float(max(c["axial_ratio"] for c in o["columns"])),
         scwb_min=float(min(s["ratio"] for s in o["scwb"])), joint_max=float(max(j["ratio"] for j in o["joints"])),
         col_Ve=float(o["col_shear"]["Ve"]), Ash_req=float(o["col_shear"]["Ash_req_s10"]),
         beam_rho_max=float(max(b["rho_neg"] for b in o["beams"])), beam_Ve_max=float(max(b["Ve"] for b in o["beams"])),
         foot_q_max=float(max(f["q_DL"] for f in o["footings"])), foot_qE_max=float(max(f["q_E"] for f in o["footings"])))
json.dump(S, open(rutas.aqui("sismo_resumen.json"), "w"), indent=1)
print("sismo_resumen.json:", {k: round(v, 3) for k, v in S.items() if isinstance(v, float)})
