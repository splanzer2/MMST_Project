"""Compares five ways to build demand and routes on the same network (chosen approach with 3 seeds, the others with one seed because they gridlock). Output: comparison.csv"""
import os, sys, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", x) for x in ("tools", "simulation_analysis")]
from build_scenario import *; import metrics as M, pandas as pd, numpy as np
TMP = "/tmp/cmp"; TOOLS = os.path.join(sumo.SUMO_HOME, "tools"); SEEDS = [1, 2, 3]
def aon(method):
    m = E.Model(); m.paths, m.share = {}, {}; m.assign(None, first=True, aon=True); m.solve(method); return m
def routesampler(m):
    d = f"{TMP}/B_routeSampler"; os.makedirs(d, exist_ok=True)
    with open(f"{d}/cand.rou.xml", "w") as f:      # candidate routes: up to 3 per OD pair
        f.write("<routes>\n" + "\n".join(f'<route id="r{i}" edges="{" ".join(p)}"/>' for i, p in enumerate(p for o in m.od for p in m.paths[o])) + "\n</routes>\n")
    with open(f"{d}/counts.xml", "w") as f:
        f.write("<data>\n")
        for h in HOURS:
            f.write(f'<interval id="c" begin="{int(h)*3600}" end="{int(h)*3600+3600}">' + "".join(f'<edge id="{c["edge"]}" entered="{c["h"][h]:.0f}"/>' for c in m.C.values()) + "</interval>\n")
        f.write("</data>\n")
    subprocess.run([sys.executable, f"{TOOLS}/routeSampler.py", "-r", f"{d}/cand.rou.xml", "--edgedata-files", f"{d}/counts.xml", "-o", f"{d}/s.rou.xml", "--optimize", "full", "--seed", "1", "--attributes", 'type="mix" departLane="best" departSpeed="desired"'], check=True, capture_output=True)
    s = open(f"{d}/s.rou.xml").read(); i = s.index(">", s.index("<routes")) + 1
    open(f"{d}/Demand.xml", "w").write(s[:i] + "\n" + vtypes() + '\n<vTypeDistribution id="mix" vTypes="pw lw" probabilities="0.957 0.043"/>\n' + s[i:]); return f"{d}/Demand.xml"
HOURS = E.HOURS
def duaiterate(m):
    """OD of approach A as single trips, 12 iterations of the Gawron method"""
    d = f"{TMP}/dua"; os.makedirs(d, exist_ok=True); rng = np.random.default_rng(1); L = []
    for h in HOURS:
        for T, (a, b) in zip(m.T[h], m.od): L += [(int(h)*3600 + 3600*u, m.Z[a]["inn"], m.Z[b]["out"]) for u in rng.random(rng.poisson(T))]
    open(f"{d}/t.xml", "w").write("<routes>\n" + "\n".join(f'<trip id="{i}" depart="{t:.1f}" from="{a}" to="{b}" departLane="best" departSpeed="desired"/>' for i, (t, a, b) in enumerate(sorted(L))) + "\n</routes>\n")
    f0 = [x for x in glob.glob(f"{d}/*/t_*.rou.xml*") if "alt" not in x]
    if len(f0) < 12:      # mesoscopic loading: the micro model gridlocks with this OD matrix and would take hours
        r = subprocess.run([sys.executable, f"{TOOLS}/assign/duaIterate.py", "-n", E.NETFILE, "-t", "t.xml", "-l", "12", "-b", "21600", "-e", "34200", "--mesosim"], cwd=d, capture_output=True, text=True)
    f = sorted(glob.glob(f"{d}/*/t_*.rou.xml*"))
    f = [x for x in f if "alt" not in x]
    if not f: raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
    import gzip; s = (gzip.open if f[-1].endswith("gz") else open)(f[-1], "rt").read(); i = s.index(">", s.index("<routes")) + 1; s = s.replace("<vehicle ", '<vehicle type="mix" ')
    open(f"{d}/Demand.xml", "w").write(s[:i] + "\n" + vtypes() + '\n<vTypeDistribution id="mix" vTypes="pw lw" probabilities="0.957 0.043"/>\n' + s[i:]); return f"{d}/Demand.xml"
def main():
    A = aon("furness"); full = E.Model(); full.solve("gls"); final = E.Model(); final.load(os.path.join(E.HERE, "od_final")); jobs = {}
    scenario(f"{TMP}/A_furness_shortest", A); scenario(f"{TMP}/C_riehl_entropy", aon("riehl")); scenario(f"{TMP}/E_gls_equilibrium", final)
    b = routesampler(full); open("/tmp/b.xml", "w").write(open(b).read()); scenario(f"{TMP}/B_routeSampler", None, demand="/tmp/b.xml")
    dd = duaiterate(A); scenario(f"{TMP}/D_furness_duaIterate", None, demand=dd)
    names = ["A_furness_shortest", "B_routeSampler", "C_riehl_entropy", "D_furness_duaIterate", "E_gls_equilibrium"]
    def one(j):
        n, s = j; o = f"{TMP}/o_{n}_{s}"
        if not os.path.exists(o + "/done"): run(f"{TMP}/{n}", o, s); open(o + "/done", "w").close()
        k = M.kpis(o); d = M.trips(o); r = M.relations(d); k["tt_dev"] = np.nanmean([abs(r[x] - M.TOMTOM[x][2])/M.TOMTOM[x][2] for x in r]) if any(v == v for v in r.values()) else np.nan
        return dict(approach=n, seed=s, **k)
    with ThreadPoolExecutor(2) as ex: R = pd.DataFrame(ex.map(one, [(n, s) for n in names for s in (SEEDS if n[0] == "E" else SEEDS[:1])]))
    R.to_csv(os.path.join(E.HERE, "comparison.csv"), index=False); print(R.groupby("approach")[["n", "teleports", "waiting_end", "geh5", "geh_mean", "delay", "tt_dev"]].mean().round(3).to_string())
if __name__ == "__main__": main()
