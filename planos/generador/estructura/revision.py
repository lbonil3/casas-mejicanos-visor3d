"""Revisión preliminar: derivas, torsión, columnas, vigas, nudos y zapatas (ACI 318-99 con combinaciones usadas en El Salvador)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import rutas
import sys, math, pickle, json, itertools
import numpy as np
import modelo as MD
import m

FC, FY = 210.0, 4200.0          # kg/cm²
BETA1 = 0.85
QA = 15.0                       # t/m² (supuesto E-01)
CD = 8.0
DRIFT_LIM = 0.015

def load(v): return pickle.load(open(rutas.estr(f"res_{v}.pkl"), "rb"))

# ------------------------------------------------------------------ combinaciones
def combos():
    E = []
    for p, o in (("X", "Y"), ("Y", "X")):
        for t in ("+", "-"):
            for s1 in (1, -1):
                for s2 in (1, -1):
                    E.append({f"E{p}{t}": s1, f"E{o}{t}": 0.3 * s2})
    C = [("1.4D+1.7L", {"D": 1.4, "L": 1.7})]
    for i, e in enumerate(E):
        C.append((f"1.05D+1.275L+1.40E[{i}]", {"D": 1.05, "L": 1.275, **{k: 1.4025 * v for k, v in e.items()}}))
        C.append((f"0.9D+1.43E[{i}]", {"D": 0.9, **{k: 1.43 * v for k, v in e.items()}}))
    return C

def comb_vec(r, coefs, getter):
    tot = None
    for k, c in coefs.items():
        v = np.array(getter(r["cases"][k])) * c
        tot = v if tot is None else tot + v
    return tot

# ------------------------------------------------------------------ columnas: diagrama de interacción (Whitney, compatibilidad)
def col_interaction(b, h, nbar_side=3, db=1.905, cover=4.0, dstir=0.95, fy=FY, fc=FC, nbars=8, fy_mult=1.0, phi_on=True):
    """Puntos (φPn, φMn) para flexión uniaxial; t, kg, cm → t, t·m."""
    Ab = math.pi * db ** 2 / 4
    dp = cover + dstir + db / 2
    # 8 barras: 3 por cara (esquinas + centro)
    ns = nbars // 4 + 1                                # barras por cara (distribución perimetral uniforme)
    pos = np.linspace(dp, h - dp, ns)
    rows = [(d_, ns if k in (0, ns - 1) else 2) for k, d_ in enumerate(pos)]
    As_tot = Ab * nbars
    Ag = b * h; fyy = fy * fy_mult
    Po = 0.85 * fc * (Ag - As_tot) + fyy * As_tot
    pts = []
    for c in np.concatenate([np.linspace(0.5, h, 120), np.linspace(h, 4 * h, 40)]):
        a = min(BETA1 * c, h)
        Cc = 0.85 * fc * a * b
        P = Cc; Mm = Cc * (h / 2 - a / 2)
        et_max = 0.0
        for d, n in rows:
            es = 0.003 * (c - d) / c
            fs = max(-fyy, min(fyy, es * 2.0e6))
            if d < a: fs -= 0.85 * fc if es > 0 else 0.0
            F = fs * n * Ab
            P += F; Mm += F * (h / 2 - d)
            et_max = max(et_max, -es)
        Pn, Mn = P / 1000.0, Mm / 1e5            # t, t·m
        phi = 0.70
        if phi_on:
            # ACI 318-99 9.3.2.2: φ crece de 0.70 a 0.90 cuando φPn baja de 0.10 f'c Ag a 0
            lim = 0.10 * fc * Ag / 1000.0
            if 0.70 * Pn < lim: phi = 0.90 - 0.20 * max(0.0, 0.70 * Pn) / lim
        else: phi = 1.0
        pts.append((phi * Pn, phi * Mn))
    Pmax = (0.80 * 0.70 * Po / 1000.0) if phi_on else Po / 1000.0
    # tracción pura
    pts.append((-(0.9 if phi_on else 1.0) * fyy * As_tot / 1000.0, 0.0))
    pts.sort()
    return pts, Pmax, As_tot

def Mcap(pts, Pmax, P):
    """φMn para un φPn dado (interpolación sobre la rama)."""
    if P > Pmax: return 0.0
    best = 0.0
    for (p1, m1), (p2, m2) in zip(pts[:-1], pts[1:]):
        if min(p1, p2) <= P <= max(p1, p2) and p2 != p1:
            mm = m1 + (m2 - m1) * (P - p1) / (p2 - p1); best = max(best, mm)
    return best

# ------------------------------------------------------------------ vigas
def As_req(Mu, b, h, fy=FY, fc=FC):
    """Mu en t·m; b, h en m → As cm²."""
    d = (h - 0.06) * 100; bb = b * 100; Mu_kgcm = abs(Mu) * 1e5
    phi = 0.9
    Rn = Mu_kgcm / (phi * bb * d * d)
    disc = 1 - 2 * Rn / (0.85 * fc)
    if disc <= 0: return float("inf")
    rho = 0.85 * fc / fy * (1 - math.sqrt(disc))
    return rho * bb * d

BAR = {"#5": 1.99, "#6": 2.85, "#7": 3.87}
def _opts():
    o = []
    for n in range(2, 7):
        for k, a in BAR.items(): o.append((n * a, f"{n}{k}"))
    for n1 in range(2, 4):
        for n2 in range(1, 3): o.append((n1 * BAR["#6"] + n2 * BAR["#5"], f"{n1}#6+{n2}#5"))
    return sorted(o)
OPTS = _opts()
def provide(As): return next(a for a, t in OPTS if a >= As - 1e-6)
def bars_txt(As): return next(t for a, t in OPTS if abs(a - As) < 1e-6)

def Mn_from_As(As, b, h, fy=FY, fc=FC):
    d = (h - 0.06) * 100; a = As * fy / (0.85 * fc * b * 100)
    return As * fy * (d - a / 2) / 1e5      # t·m

def main(v="base"):
    r = load(v); P = r["P"]
    C = combos()
    out = dict(variant=v)
    # ---------------- derivas
    N = r["N"]; cols = r["cols"]
    levels = [MD.Z_VA] + MD.LEVELS
    hts = {3.0: 3.2, 6.0: 3.0, 9.0: 3.0}
    drift = {}
    for case in ("EX+", "EX-", "EY+", "EY-"):
        k = 0 if case[1] == "X" else 1
        D_ = r["cases"][case]["disp"]
        for z, zb in zip(MD.LEVELS, levels[:-1]):
            dr = [abs(D_[N[(c["id"], z)]][k] - D_[N[(c["id"], zb)]][k]) for c in cols]
            mx, mn = max(dr), min(dr)
            cur = drift.setdefault((case[1], z), dict(max=0, avg=0, ratio=0))
            if mx > cur["max"]: cur.update(max=mx, avg=(mx + mn) / 2, ratio=mx / ((mx + mn) / 2))
    out["drift"] = [dict(dir=d, z=z, de=v_["max"], dinel=CD * v_["max"], h=hts[z], ratio_lim=CD * v_["max"] / hts[z] / DRIFT_LIM,
                         pct=CD * v_["max"] / hts[z] * 100, tors=v_["ratio"]) for (d, z), v_ in sorted(drift.items())]
    # ---------------- columnas
    b, h = P["col"]
    nb, dbb = P.get("bars", (8, 1.905))
    # X: flexión con peralte b (dim. en X); Y: peralte h (dim. en Y)
    pts, Pmax, As_c = col_interaction(h * 100, b * 100, nbars=nb, db=dbb)          # dirección X
    ptsY, PmaxY, _ = col_interaction(b * 100, h * 100, nbars=nb, db=dbb)           # dirección Y
    ptsN, PmaxN, _ = col_interaction(h * 100, b * 100, phi_on=False, nbars=nb, db=dbb)
    ptsNY, PmaxNY, _ = col_interaction(b * 100, h * 100, phi_on=False, nbars=nb, db=dbb)
    ptsPr, _, _ = col_interaction(b * 100, max(b, h) * 100, phi_on=False, fy_mult=1.25, nbars=nb, db=dbb)
    colres = []
    for e in r["ELE"]["col"]:
        if e["z0"] < 0: continue      # tramo bajo VA (pedestal) se revisa con la zapata
        worst = None; pumin = 1e9
        for name, co in C:
            f = comb_vec(r, co, lambda cs, t=e["tag"]: cs["ele"][t])
            Pu = f[0]
            My = max(abs(f[4]), abs(f[10])); Mz = max(abs(f[5]), abs(f[11]))
            mcap = Mcap(pts, Pmax, Pu); mcapY = Mcap(ptsY, PmaxY, Pu)
            dcr = 9.9 if min(mcap, mcapY) <= 0 else (My / mcap + Mz / mcapY)      # contorno de carga lineal (α = 1, conservador)
            V = max(abs(f[1]), abs(f[2])); pumin = min(pumin, Pu)
            if worst is None or dcr > worst["dcr"]: worst = dict(combo=name, Pu=Pu, My=My, Mz=Mz, mcap=mcap, dcr=dcr, V=V)
        Pg = comb_vec(r, {"D": 1.4, "L": 1.7}, lambda cs, t=e["tag"]: cs["ele"][t])[0]
        colres.append(dict(col=e["col"], z0=e["z0"], z1=e["z1"], **worst, Pg=Pg, Pu_min=max(pumin, 0.0), axial_ratio=Pg * 1000 / (FC * b * h * 1e4)))
    out["columns"] = colres
    out["col_As"] = As_c; out["col_rho"] = As_c / (b * h * 1e4)
    # cortante por capacidad en columnas: Ve = 2 Mpr / lu (Mpr máximo del diagrama con 1.25 fy)
    Mpr = max(mm for p, mm in ptsPr)
    lu = {3.0: 3.2 - 0.45, 6.0: 3.0 - 0.45, 9.0: 3.0 - 0.45}
    Ve = max(2 * Mpr / lu[z] for z in lu)
    d_c = (h - 0.06) * 100
    out["col_shear"] = dict(Mpr=Mpr, Ve=Ve, Vs_req=Ve / 0.85, s_3legs_no3=3 * 0.71 * FY * d_c / (Ve / 0.85 * 1000),
                            Ash_req_s10=max(0.09 * 10 * (h * 100 - 8) * FC / FY, 0.3 * 10 * (h * 100 - 8) * ((b * h * 1e4) / ((b * 100 - 8) * (h * 100 - 8)) - 1) * FC / FY))
    # ---------------- vigas (envolvente por línea de viga y nivel)
    beams = []
    sign = None
    for bm in r["ELE"]["beam"]:
        if bm["z"] < 0: continue
        bw, hb = bm["sec"]
        # momento en nodos a lo largo de la viga (convención: positivo = tracción abajo)
        def moments(cs):
            Ms = []
            for k, t in enumerate(bm["eles"]):
                f = cs["ele"][t]
                if k == 0: Ms.append(-f[4])
                Ms.append(f[10])
            return np.array(Ms)
        env_neg_end = 0.0; env_pos = 0.0; env_neg_mid = 0.0; Vu = 0.0
        Mg = None
        for name, co in C:
            Mv = None
            for kk, c in co.items():
                mv = moments(r["cases"][kk]) * c
                Mv = mv if Mv is None else Mv + mv
            if name.startswith("1.4D"): Mg = Mv
            # convención verificada con 1.4D+1.7L: momento positivo = negativo de diseño (tracción arriba, en apoyos)
            env_neg_end = max(env_neg_end, Mv.max())          # acero superior
            env_pos = max(env_pos, -Mv.min())                  # acero inferior (centro del claro o inversión sísmica en apoyos)
        beams.append(dict(a=bm["a"], b=bm["b"], z=bm["z"], L=bm["L"], sec=bm["sec"], kind=bm["kind"], Mneg=env_neg_end, Mpos=env_pos))
    # signo: si la mayoría de los positivos son ~0 se invierte la convención
    if np.mean([x["Mpos"] for x in beams]) < np.mean([x["Mneg"] for x in beams]) * 0.15:
        pass
    for x in beams:
        bw, hb = x["sec"]; d = (hb - 0.06) * 100
        x["As_neg"] = As_req(x["Mneg"], bw, hb); x["As_pos"] = max(As_req(x["Mpos"], bw, hb), 0.5 * x["As_neg"])
        asmin = 14 / FY * bw * 100 * d
        x["As_min"] = asmin
        x["rho_neg"] = max(x["As_neg"], asmin) / (bw * 100 * d)
        rho_b = 0.85 * BETA1 * FC / FY * 6120 / (6120 + FY)
        x["rho_max"] = min(0.025, 0.75 * rho_b)
        # cortante por capacidad: Ve = (Mpr- + Mpr+)/ln + wu ln/2 (wu aprox. de 1.2D+L de la línea)
        Asn = provide(max(x["As_neg"], asmin)); Asp = provide(max(x["As_pos"], asmin))
        x["As_neg_prov"], x["As_pos_prov"] = Asn, Asp; x["bars_neg"], x["bars_pos"] = bars_txt(Asn), bars_txt(Asp)
        Mpr_n = Mn_from_As(Asn, bw, hb, fy=1.25 * FY); Mpr_p = Mn_from_As(Asp, bw, hb, fy=1.25 * FY)
        ln = max(x["L"] - 0.40, 0.5)
        x["Ve"] = (Mpr_n + Mpr_p) / ln + 1.2 * 2.0 * ln / 2     # wu ≈ 2 t/m (orden de magnitud de las líneas cargadas)
        x["s_no3_2legs"] = 2 * 0.71 * FY * d / (x["Ve"] / 0.85 * 1000)
        x["s_max_hinge"] = min(d / 4, 8 * 1.59, 24 * 0.95, 30)
        x["Mn_neg"] = Mn_from_As(Asn, bw, hb); x["Mn_pos"] = Mn_from_As(Asp, bw, hb)
    out["beams"] = beams
    # ---------------- columna fuerte – viga débil (por columna y nivel, dirección X e Y)
    Mnc_by = {}
    for c in colres:
        Mnc_by.setdefault(c["col"], {})[c["z1"]] = (Mcap(ptsN, PmaxN, c["Pu_min"]), Mcap(ptsNY, PmaxNY, c["Pu_min"]))   # Mn nominal (X, Y) con la menor carga axial
    scwb = []
    for cid in {c["id"] for c in cols}:
        for z in MD.LEVELS[:-1]:
            bms = [x for x in beams if x["z"] == z and cid in (x["a"], x["b"])]
            if not bms: continue
            # vigas en cada dirección: agrupar por orientación
            colxy = next((c["x"], c["y"]) for c in cols if c["id"] == cid)
            for dname, test in (("X", lambda dx, dy: abs(dx) >= abs(dy)), ("Y", lambda dx, dy: abs(dy) > abs(dx))):
                sel = []
                for x in bms:
                    other = x["b"] if x["a"] == cid else x["a"]
                    oc = next((c["x"], c["y"]) for c in cols if c["id"] == other)
                    if test(oc[0] - colxy[0], oc[1] - colxy[1]): sel.append(x)
                if not sel: continue
                Mnb = sum(sorted([x["Mn_neg"] for x in sel])[-1:]) + (sum(sorted([x["Mn_pos"] for x in sel])[-1:]) if len(sel) > 1 else 0)
                k_ = 0 if dname == "X" else 1
                Mnc = Mnc_by[cid].get(z, (0, 0))[k_] + Mnc_by[cid].get(z + 3.0, (0, 0))[k_]
                scwb.append(dict(col=cid, z=z, dir=dname, Mnc=Mnc, Mnb=Mnb, ratio=Mnc / Mnb if Mnb else 99))
    out["scwb"] = scwb
    # ---------------- nudos interiores (cortante)
    joints = []
    gam = 3.2 if min(bb[0] for bb in [P["v1"], P["v2"]]) < 0.75 * max(b, h) - 1e-9 else 4.0
    for s in scwb:
        sel = [x for x in beams if x["z"] == s["z"] and s["col"] in (x["a"], x["b"])]
        if len(sel) < 2: continue
        Ast = max(x["As_neg_prov"] for x in sel); Asb = max(x["As_pos_prov"] for x in sel)
        Vj = 1.25 * FY * (Ast + Asb) / 1000
        cap = 0.85 * gam * math.sqrt(FC) * b * h * 1e4 / 1000
        joints.append(dict(col=s["col"], z=s["z"], Vj=Vj, cap=cap, ratio=Vj / cap))
    out["joints"] = joints; out["joint_gamma"] = gam
    # ---------------- zapatas (servicio; E del NTDS es de nivel de servicio)
    F = m.footings()
    foot = []
    for fz in F:
        ids = [c["id"] for c in fz["cols"]]
        A = fz["poly"].area; Bq = math.sqrt(A)
        def R(cs):
            Pz = sum(cs["reac"][N[(i, MD.Z_BASE)]][2] for i in ids if (i, MD.Z_BASE) in N)
            Mx = sum(cs["reac"][N[(i, MD.Z_BASE)]][3] for i in ids if (i, MD.Z_BASE) in N)
            My = sum(cs["reac"][N[(i, MD.Z_BASE)]][4] for i in ids if (i, MD.Z_BASE) in N)
            return np.array([Pz, Mx, My])
        if not all((i, MD.Z_BASE) in N for i in ids): continue
        RD, RL = R(r["cases"]["D"]), R(r["cases"]["L"])
        Wf = A * (fz["h"] * 2.4 + (1.10) * 1.8)          # zapata + relleno sobre ella
        q1 = (RD[0] + RL[0] + Wf) / A
        qE = 0.0
        for e in ("EX+", "EX-", "EY+", "EY-"):
            RE = R(r["cases"][e])
            for s in (1, -1):
                Pt = RD[0] + RL[0] + s * RE[0] + Wf
                Mt = abs(RD[1] + RL[1] + s * RE[1]) + abs(RD[2] + RL[2] + s * RE[2])
                qE = max(qE, Pt / A + 6 * Mt / Bq ** 3)
        # tamaño requerido (cuadrado equivalente)
        Breq = None
        for B in np.arange(1.0, 4.01, 0.05):
            Aq = B * B * (A / (Bq * Bq)) if len(ids) > 1 else B * B
            Wq = Aq * (fz["h"] * 2.4 + 1.10 * 1.8)
            okd = (RD[0] + RL[0] + Wq) / Aq <= QA
            oke = True
            for e in ("EX+", "EX-", "EY+", "EY-"):
                RE = R(r["cases"][e])
                for s in (1, -1):
                    Pt = RD[0] + RL[0] + s * RE[0] + Wq
                    Mt = abs(RD[1] + RL[1] + s * RE[1]) + abs(RD[2] + RL[2] + s * RE[2])
                    if Pt / Aq + 6 * Mt / (math.sqrt(Aq) ** 3) > 1.33 * QA: oke = False
            if okd and oke: Breq = B; break
        foot.append(dict(name=fz["name"], cols=ids, A=A, B=Bq, P_DL=RD[0] + RL[0], q_DL=q1, q_E=qE, ok1=q1 <= QA, ok2=qE <= 1.33 * QA, ecc=fz["ecc"], Breq=Breq,
                         Mmax=max(abs(R(r["cases"][e])[1]) + abs(R(r["cases"][e])[2]) for e in ("EX+", "EX-", "EY+", "EY-"))))
    out["footings"] = foot
    # ---------------- muros (sistema dual)
    walls = []
    for w in r.get("WALLS", []):
        tw, Lw = w["t"], w["L"]; Acv = tw * Lw * 1e4
        e = w["eles"][1]                      # tramo de VA (−0.20) a N +3.00: sección crítica sobre el nivel de piso
        best = dict(Vu=0, Mu=0, Pmin=1e9, Pmax=0)
        for name, co in C:
            f = comb_vec(r, co, lambda cs, t=e: cs["ele"][t])
            Pu = f[0]; Vu = abs(f[1]); Mu = max(abs(f[5]), abs(f[11]))
            best["Vu"] = max(best["Vu"], Vu); best["Mu"] = max(best["Mu"], Mu); best["Pmin"] = min(best["Pmin"], Pu); best["Pmax"] = max(best["Pmax"], Pu)
        Vc = 0.53 * math.sqrt(FC) * Acv / 1000; Vs = 0.0025 * FY * Acv / 1000
        phiVn = 0.60 * (Vc + Vs)
        # acero de borde: T = Mu / (0.8 lw) − 0.5 Pu,min
        T = best["Mu"] / (0.8 * Lw) - 0.5 * max(best["Pmin"], 0)
        As_b = max(T, 0) * 1000 / (0.9 * FY)
        Ig = tw * Lw ** 3 / 12
        sig = (best["Pmax"] / (tw * Lw) + best["Mu"] * (Lw / 2) / Ig) / 10      # kg/cm²
        # reacción en la base (servicio) para la zapata del muro
        nb = w["nodes"][0]
        RD = r["cases"]["D"]["reac"][nb]; RL = r["cases"]["L"]["reac"][nb]
        ME = max(abs(r["cases"][c]["reac"][nb][3]) for c in ("EX+", "EX-", "EY+", "EY-")); PE = max(abs(r["cases"][c]["reac"][nb][2]) for c in ("EX+", "EX-", "EY+", "EY-"))
        fz = None
        for Lf in np.arange(Lw + 0.5, Lw + 4.01, 0.25):
            for Bf in np.arange(1.0, 3.01, 0.10):
                A = Lf * Bf; Wf = A * (0.50 * 2.4 + 1.0 * 1.8)
                P1 = RD[2] + RL[2] + Wf; q1 = P1 / A
                P2 = RD[2] + RL[2] + Wf - PE; e_ = ME / P2 if P2 > 0 else 99
                q2 = P2 / A * (1 + 6 * e_ / Lf) if e_ <= Lf / 6 else 2 * P2 / (3 * Bf * (Lf / 2 - e_)) if e_ < Lf / 2 else 999
                P3 = 0.9 * RD[2] + 0.9 * Wf - PE; e3 = ME / P3 if P3 > 0 else 99
                if q1 <= QA and q2 <= 1.33 * QA and e3 < Lf / 3:
                    if fz is None or A < fz["A"]: fz = dict(L=Lf, B=Bf, A=A, q1=q1, q2=q2, e=e3)
        walls.append(dict(name=w["name"], x=w["x"], L=Lw, t=tw, **best, phiVn=phiVn, use_V=best["Vu"] / phiVn, As_borde=As_b, sigma=sig,
                          boundary=sig > 0.2 * FC, P_DL=RD[2] + RL[2], M_E=ME, footing=fz))
    out["walls"] = walls
    # fracción de cortante que toman los muros (E en Y)
    if walls:
        cs = r["cases"]["EY+"]
        Vw = sum(abs(cs["reac"][w["nodes"][0]][1]) for w in r["WALLS"]); Vt = abs(sum(v[1] for v in cs["reac"].values()))
        out["wall_share_Y"] = Vw / Vt
    return out

if __name__ == "__main__":
    v = sys.argv[1] if len(sys.argv) > 1 else "base"
    o = main(v)
    pickle.dump(o, open(rutas.estr(f"rev_{v}.pkl"), "wb"))
    print("== DERIVAS (Cd = 8, límite 0.015 h)")
    for d in o["drift"]: print(f"  {d['dir']} nivel {d['z']}: Δe={d['de']*1000:.1f} mm  Δinel={d['dinel']*1000:.0f} mm  {d['pct']:.2f}%  uso={d['ratio_lim']:.2f}  torsión máx/prom={d['tors']:.2f}")
    cs_ = sorted(o["columns"], key=lambda c: -c["dcr"])
    print("== COLUMNAS (peores 6)  ρ =", round(o["col_rho"] * 100, 2), "%")
    for c in cs_[:6]: print(f"  {c['col']} {c['z0']}→{c['z1']}: Pu={c['Pu']:.1f} t  Mux={c['My']:.2f} Muy={c['Mz']:.2f} φMn={c['mcap']:.2f}  DCR={c['dcr']:.2f}  ({c['combo']})  Pg/Agf'c={c['axial_ratio']:.2f}")
    print("  cortante columnas:", {k: round(v, 2) for k, v in o["col_shear"].items()})
    bs = sorted(o["beams"], key=lambda b: -b["rho_neg"])
    print("== VIGAS (peores 8 por cuantía negativa)")
    for b in bs[:8]: print(f"  {b['kind']} {b['a']}-{b['b']} z={b['z']} L={b['L']:.2f}: M-={b['Mneg']:.2f} M+={b['Mpos']:.2f} t·m  As-={b['As_neg']:.1f} As+={b['As_pos']:.1f} cm²  ρ-={b['rho_neg']*100:.2f}% (máx {b['rho_max']*100:.2f}%)  Ve={b['Ve']:.1f} t  s#3={b['s_no3_2legs']:.1f} cm (máx {b['s_max_hinge']:.1f})")
    sc = sorted(o["scwb"], key=lambda s: s["ratio"])
    print("== COLUMNA FUERTE–VIGA DÉBIL (peores 6; requiere ≥ 1.2)")
    for s in sc[:6]: print(f"  {s['col']} z={s['z']} {s['dir']}: ΣMnc={s['Mnc']:.1f}  ΣMnb={s['Mnb']:.1f}  razón={s['ratio']:.2f}")
    js = sorted(o["joints"], key=lambda j: -j["ratio"])
    print("== NUDOS (peores 4), γ =", o["joint_gamma"])
    for j in js[:4]: print(f"  {j['col']} z={j['z']}: Vj={j['Vj']:.1f} t  φVn={j['cap']:.1f} t  uso={j['ratio']:.2f}")
    for w in o.get("walls", []):
        print(f"== MURO {w['name']} x={w['x']} L={w['L']:.2f} t={w['t']:.2f}: Vu={w['Vu']:.1f} t φVn={w['phiVn']:.1f} (uso {w['use_V']:.2f})  Mu={w['Mu']:.1f} t·m  Pu {w['Pmin']:.1f}–{w['Pmax']:.1f} t  As borde={w['As_borde']:.1f} cm²  σ={w['sigma']:.1f} kg/cm² {'(requiere elemento de borde)' if w['boundary'] else ''}  P(D+L)={w['P_DL']:.1f} t  ME={w['M_E']:.1f} t·m  zapata={w['footing']}")
    if "wall_share_Y" in o: print("   cortante Y tomado por muros:", round(o["wall_share_Y"] * 100), "%")
    print("== ZAPATAS (qa = 15 t/m²; con sismo 1.33 qa)")
    for f in sorted(o["footings"], key=lambda f: -f["q_E"]): print(f"  {f['name']} {f['cols']}: B≈{f['B']:.2f} A={f['A']:.2f} m²  P(D+L)={f['P_DL']:.1f} t  ME={f['Mmax']:.1f} t·m  q={f['q_DL']:.1f}  q+E={f['q_E']:.1f}  {'OK' if f['ok1'] and f['ok2'] else 'NO'}  B req={f['Breq']}")
