"""Análisis: gravedad, modal y sísmico estático equivalente (NTDS El Salvador) — PRELIMINAR."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import rutas
import sys, math, json, pickle
import numpy as np
import openseespy.opensees as ops
import modelo as MD
import m

# Parámetros sísmicos (NTDS; ver memoria): zona I, ocupación normal, suelo S2 supuesto, marcos de concreto con detallado especial
import os
A_Z, I_F, CO, TO, R_F, CD, CT = 0.40, 1.0, 2.75, 0.5, 12.0, 8.0, 0.073
AX = float(os.environ.get("AX", "1.0"))       # amplificación de torsión accidental (irregularidad torsional)
H_N = 9.0
def cs(T): return min(A_Z * I_F * CO / R_F, A_Z * I_F * CO / R_F * (TO / T) ** (2 / 3))

def run(variant="base", soil=None):
    global CO, TO
    if soil: CO, TO = soil
    M = MD.build(variant)
    D = MD.gravity_nodal(M, "D"); L = MD.gravity_nodal(M, "L")
    lv = MD.masses(M, D, L)
    master = MD.add_diaphragms(M, lv)
    W = sum(lv[z]["W"] for z in MD.LEVELS)
    # ---------------- modal
    # modal por condensación estática a los 9 GDL de diafragma (masas solo en maestros)
    dofs = [(master[z], k) for z in MD.LEVELS for k in (0, 1, 5)]
    Fm = np.zeros((9, 9))
    for j, (nd, k) in enumerate(dofs):
        ld = [0.0, 0.0, 0.0]; ld[{0: 0, 1: 1, 5: 2}[k]] = 1.0
        r_ = None
        ops.timeSeries("Linear", 1); ops.pattern("Plain", 1, 1); ops.load(nd, ld[0], ld[1], 0, 0, 0, ld[2])
        ops.constraints("Transformation"); ops.numberer("RCM"); ops.system("UmfPack"); ops.algorithm("Linear"); ops.integrator("LoadControl", 1.0); ops.analysis("Static")
        ops.analyze(1)
        for i, (nd2, k2) in enumerate(dofs): Fm[i, j] = ops.nodeDisp(nd2)[k2]
        ops.wipeAnalysis(); ops.remove("loadPattern", 1); ops.remove("timeSeries", 1); ops.reset()
    Kc = np.linalg.inv(0.5 * (Fm + Fm.T))
    Mm = np.diag([v for z in MD.LEVELS for v in (lv[z]["W"] / MD.G, lv[z]["W"] / MD.G, lv[z]["Jm"])])
    import scipy.linalg as sl
    lam, PH = sl.eigh(Kc, Mm)
    Mx = sum(lv[z]["W"] / MD.G for z in MD.LEVELS); Jr = sum(lv[z]["Jm"] for z in MD.LEVELS)
    rx = np.array([1, 0, 0] * 3, float); ry = np.array([0, 1, 0] * 3, float); rr = np.array([0, 0, 1] * 3, float)
    part = []
    for k in range(9):
        ph = PH[:, k]; mm = ph @ Mm @ ph
        part.append(dict(T=2 * math.pi / math.sqrt(lam[k]), mx=(ph @ Mm @ rx) ** 2 / mm / Mx, my=(ph @ Mm @ ry) ** 2 / mm / Mx, mr=(ph @ Mm @ rr) ** 2 / mm / Jr))
    # ---------------- cortante basal
    T_A = CT * H_N ** 0.75
    Cs = cs(T_A); V = Cs * W
    sw = sum(lv[z]["W"] * z for z in MD.LEVELS)
    Fz = {z: V * lv[z]["W"] * z / sw for z in MD.LEVELS}
    x0, y0, x1, y1 = m.FLOOR.bounds; Lx, Ly = x1 - x0, y1 - y0
    cases = {}
    def solve(nodal=None, master_loads=None):
        ops.timeSeries("Linear", 1); ops.pattern("Plain", 1, 1)
        for nd, f in (nodal or {}).items(): ops.load(nd, 0, 0, f, 0, 0, 0)
        for nd, (fx, fy, mz) in (master_loads or {}).items(): ops.load(nd, fx, fy, 0, 0, 0, mz)
        ops.constraints("Transformation"); ops.numberer("RCM"); ops.system("UmfPack")
        ops.test("NormDispIncr", 1e-8, 10); ops.algorithm("Linear"); ops.integrator("LoadControl", 1.0); ops.analysis("Static")
        assert ops.analyze(1) == 0
        res = dict(disp={nd: ops.nodeDisp(nd) for nd in ops.getNodeTags()},
                   ele={e: ops.eleResponse(e, "localForce") for e in ops.getEleTags()},
                   reac=None)
        ops.reactions()
        res["reac"] = {M["N"][(c, MD.Z_BASE)]: ops.nodeReaction(M["N"][(c, MD.Z_BASE)]) for c in M["C"]}
        for w in M.get("WALLS", []): res["reac"][w["nodes"][0]] = ops.nodeReaction(w["nodes"][0])
        ops.wipeAnalysis(); ops.remove("loadPattern", 1); ops.remove("timeSeries", 1); ops.reset()
        return res
    cases["D"] = solve(D); cases["L"] = solve(L)
    for dirn in ("X", "Y"):
        for sgn in (+1, -1):
            ml = {}
            for z in MD.LEVELS:
                F = Fz[z]
                if dirn == "X": ml[master[z]] = (F, 0.0, sgn * F * 0.05 * AX * Ly)
                else: ml[master[z]] = (0.0, F, sgn * F * 0.05 * AX * Lx)
            cases[f"E{dirn}{'+' if sgn > 0 else '-'}"] = solve(None, ml)
    out = dict(variant=variant, W=W, lv={z: dict(W=lv[z]["W"], cx=lv[z]["cx"], cy=lv[z]["cy"]) for z in MD.LEVELS},
               modal=part, T_A=T_A, Cs=Cs, V=V, Fz=Fz, Lx=Lx, Ly=Ly, cases=cases,
               N=M["N"], cols=[dict(id=c["id"], x=c["x"], y=c["y"]) for c in m.COLUMNS],
               ELE=M["ELE"], P={k: (list(v) if isinstance(v, set) else v) for k, v in M["P"].items()},
               master=master, soil=(CO, TO), AX=AX, WALLS=M.get("WALLS", []))
    return out

if __name__ == "__main__":
    v = sys.argv[1] if len(sys.argv) > 1 else "base"
    r = run(v)
    pickle.dump(r, open(rutas.estr(f"res_{v}.pkl"), "wb"))
    print("W", round(r["W"], 1), "T_A", round(r["T_A"], 3), "Cs", round(r["Cs"], 4), "V", round(r["V"], 1))
    for z, d in r["lv"].items(): print(" nivel", z, "W", round(d["W"], 1), "CM", round(d["cx"], 2), round(d["cy"], 2))
    for k, p in enumerate(r["modal"][:6]): print(f" modo {k+1}: T={p['T']:.3f} s  Mx={p['mx']:.2f} My={p['my']:.2f} Rz={p['mr']:.2f}")
    # reacción vertical total D y L
    for c in ("D", "L"): print(c, "reacción total", round(sum(v[2] for v in r["cases"][c]["reac"].values()), 1))
