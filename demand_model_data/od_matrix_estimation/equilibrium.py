"""Chosen approach: GLS estimate + stochastic user equilibrium by simulation (method of successive averages). Writes od_final.json."""
import os, sys, json
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", x) for x in ("tools", "simulation_analysis")]
from build_scenario import *; import metrics as M
from lxml import etree
def edge_times(out, a=25200, b=28800):
    w = {}
    for _, i in etree.iterparse(f"{out}/edgedata.xml", tag="interval"):
        if a <= float(i.get("begin")) < b:
            for e in i:
                n = float(e.get("left") or 0) + .01
                if e.get("traveltime"): x = w.setdefault(e.get("id"), [0, 0]); x[0] += n*float(e.get("traveltime")); x[1] += n
        i.clear()
    return {k: v[0]/v[1] for k, v in w.items()}
def main(n=5, tmp="/tmp/eq"):
    m = E.Model(); m.solve("gls"); log = []
    for it in range(n):
        scenario(f"{tmp}/s", m); run(f"{tmp}/s", f"{tmp}/o{it}", 1); t = edge_times(f"{tmp}/o{it}"); k = M.kpis(f"{tmp}/o{it}")
        old = {o: dict(zip(map(tuple, m.paths[o]), m.share[o])) for o in m.od}
        m.assign(t, weight=1/(it+2)); T0 = m.T; m.solve("gls")
        ch = sum(T*sum(abs(s - old[o].get(tuple(p), 0)) for p, s in zip(m.paths[o], m.share[o])) for T, o in zip(m.T["07"], m.od))/m.T["07"].sum()/2
        log.append(dict(iteration=it, route_change=round(float(ch), 4), delay=round(float(k["delay"]), 1), geh_mean=round(float(k["geh_mean"]), 2), teleports=k["teleports"])); print(log[-1], flush=True)
    m.dump(os.path.join(E.HERE, "od_final")); json.dump(log, open(os.path.join(E.HERE, "equilibrium_log.json"), "w"), indent=1)
if __name__ == "__main__": main()
