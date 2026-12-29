"""Detailed comparison of the three report scenarios (base, max-pressure, metering at the roundabout Gais) from the raw runs in $MMST_RUNS (ten seeds, demand 100 % and 110 %).
Writes results/comparison_profile.csv (delay per 15 min of planned departure), comparison_origin.csv (delay per entry), comparison_queue.csv (standing vehicles per 15 min) and comparison_trips.csv (delay percentiles)."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from lxml import etree
import metrics as M
RUNS = os.environ.get("MMST_RUNS", os.path.join(M.ROOT, "runs")); RES = os.path.join(M.ROOT, "simulation_analysis/results")
QUEUE = {"gais": ("1288179076", "377115015", "342552525"),      # Industriestrasse and Nordring before the roundabout Gais
         "metered": ("-294875374", "-329745833", "-784031103", "-1167955369#0", "-1167955369#1", "-1167955369#2", "-1383642520", "-1383642521", "-1383642522")}      # Hintere Bahnhofstrasse and Buchserstrasse before the metering signals
def kreuzplatz():
    import sumolib; sys.path.insert(0, os.path.join(M.ROOT, "simulation_models/network_source")); import signals
    n = sumolib.net.readNet(os.path.join(M.ROOT, "simulation_models/scenario_1_model/Network.net.xml"), withPrograms=True); return tuple(sorted({a.getEdge().getID() for a, _, _ in n.getTLS(signals.TLSID.get("KP", "KP")).getConnections()}))
def one(job):
    k, x, s, Q = job; o = f"{RUNS}/scenario_{k}{'' if x == 1 else f'_x{x:.2f}'}/seed{s}"; d = M.trips(o); d = d[(d.planned >= M.EVAL0) & (d.planned < M.EVAL1)]; i = dict(k=k, scale=x, seed=s)
    p = d.groupby((d.planned//900*900).astype(int)).delay.agg(["mean", "size"]).reset_index(names="t").assign(**i)
    pk = d[(d.planned >= 25200) & (d.planned < 28800)]; g = pk.assign(group=np.where(pk.origin.str.match(r"^S\d+$"), "Neighbourhoods", pk.origin)).groupby("group").delay.agg(["mean", "size", lambda v: v.quantile(.95)]); g.columns = ["mean", "size", "p95"]; g = g.reset_index().assign(**i)
    t = pd.DataFrame([dict(i, n=len(d), hours=d.delay.sum()/3600, median=d.delay.median(), mean=d.delay.mean(), over120=(d.delay > 120).mean(), over300=(d.delay > 300).mean(), **{f"p{q}": pk.delay.quantile(q/100) for q in (50, 75, 90, 95, 99)})])
    w = {}
    for _, v in etree.iterparse(f"{o}/edgedata.xml", tag="interval"):
        b = int(float(v.get("begin")))
        for e in v:
            for n, E in Q.items():
                if e.get("id") in E: w[b, n] = w.get((b, n), 0) + float(e.get("waitingTime") or 0)/900
        v.clear()
    return p, g, pd.DataFrame([dict(i, t=b, place=n, standing=v) for (b, n), v in w.items()]), t
def main():
    Q = dict(QUEUE, kreuzplatz=kreuzplatz()); J = [(k, x, s, Q) for x in (1.0, 1.1) for k in (1, 2, 3) for s in range(1, 11)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, J))
    for n, d in zip(("profile", "origin", "queue", "trips"), zip(*R)): pd.concat(d).round(4).to_csv(f"{RES}/comparison_{n}.csv", index=False)
if __name__ == "__main__": main()
