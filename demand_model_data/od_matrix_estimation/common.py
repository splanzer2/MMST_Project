"""Shared definitions: zones (gates and neighbourhood stubs), counts, routing graph."""
import csv, heapq, math, os
import numpy as np, sumolib
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); D = os.path.join(HERE, "..")
NETFILE = os.path.join(ROOT, "simulation_models", "network_source", "Network.net.xml")
HOURS = ["06", "07", "08"]
# gate: (in edge, out edge, name, prior two-way volume 07-08 from the national model NPVM [veh/h] or None if counted at the gate)
GATES = {
 "A1R": ("186152553", "27527860", "Aaretalstrasse A1R (motorway link)", None),
 "MUE": ("-337468647", "337468647", "Muehlemattstrasse", None),
 "HBS": ("-784031102", "784031102", "Hintere Bahnhofstrasse", None),
 "BUC": ("-326162532#1", "326162532#1", "Buchserstrasse", None),
 "BAH": ("4708379", "-212736814", "Bahnhofstrasse west", 1056),
 "LAU": ("910000002", "910000020", "Laurenzenvorstadt west", 326),
 "TEN": ("168564492", "-29357718", "Tellistrasse north (K24 Rombach)", 900),
 "ROH": ("277038176", "-277038178#0", "Hauptstrasse Rohr", 385),
 "NEU": ("-24787911", "24787911", "Neubuchsstrasse south", 251),
 "IND": ("910000013", "-910000013", "Industriestrasse south", 353)}
COUNT_EDGE = {("1392","R1"):"186152553",("1392","R2"):"27527860",("3050","R1"):"37721792",("3011","R1"):"342552525",("3011","R2"):"-342552525",
 ("1624","R1"):"-1167955365",("1624","R2"):"1167955365",("1047","R1"):"337468647",("1047","R2"):"-337468647",("1004","R1"):"4725807#1",("1004","R2"):"-4725807#1",
 ("1389","R1"):"784031102",("1389","R2"):"-784031102"}
# neighbouring gates whose traffic would normally use a shorter way outside the perimeter (weight in the seed matrix)
WEAK = {frozenset(p): .1 for p in [("BAH","HBS"),("BAH","LAU"),("MUE","LAU"),("IND","BUC"),("NEU","IND"),("LAU","HBS")]}
CAR_PER_RESIDENT = 0.08      # car trips starting per resident, 07-08 (assumption, soft prior)
CAR_PER_JOB = 0.12           # car trips ending per job (FTE), 07-08 (assumption, soft prior)
BACK = 0.25                  # reverse direction share (arrivals at homes, departures from jobs)
CATCHMENT = 300.0            # m

def counts():
    out = {}
    for r in csv.DictReader(open(os.path.join(D, "researched_data/demand_data/counts_2025_dwv.csv"))):
        out[(r["station"], r["direction"])] = dict(edge=COUNT_EDGE[(r["station"], r["direction"])], h={h: float(r["h"+h]) for h in HOURS}, hgv=float(r["hgv_share"]), name=f'{r["street"]} > {r["towards"]}')
    return out

def zones(net):
    """returns ordered dict zone -> dict(in, out, name, kind, prod, attr) with 07-08 priors"""
    Z = {k: dict(inn=v[0], out=v[1], name=v[2], kind="gate", prior=v[3], prod=0, attr=0, pop=0, jobs=0) for k, v in GATES.items()}
    gate_edges = {e for v in GATES.values() for e in v[:2]}
    T = Transformer.from_crs(4326, 2056, always_xy=True); pts = {}
    for s in csv.DictReader(open(os.path.join(ROOT, "simulation_models/network_source/stubs.csv"))):
        a, b = s["way"], "-" + s["way"]
        E = {e.getID().split("#")[0]: e for e in net.getEdges() if e.getID().split("#")[0] in (a, b)}
        if not E or any(e in gate_edges for e in E): continue
        inn = out = None
        for e in E.values():
            ends = [n for n in (e.getFromNode(), e.getToNode()) if len({x.getToNode().getID() for x in n.getOutgoing()} | {x.getFromNode().getID() for x in n.getIncoming()}) == 1]
            if not ends: continue
            if ends[0] == e.getFromNode(): inn = e.getID()
            else: out = e.getID()
        k = "S%02d" % (int(a) - 910000000)
        Z[k] = dict(inn=inn, out=out, name=s["name"] or "Pulverhausweg yard", kind="stub", prior=None, prod=0, attr=0, pop=0, jobs=0); pts[k] = T.transform(float(s["lon"]), float(s["lat"]))
    for r in csv.DictReader(open(os.path.join(D, "researched_data/structure_data/population_jobs_hectare.csv"))):
        p = (float(r["lv95_e"]), float(r["lv95_n"])); near = sorted((math.dist(p, q), k) for k, q in pts.items())
        near = [(d, k) for d, k in near if d < CATCHMENT][:2]
        if not near: continue
        w = [1/(50+d) for d, _ in near]
        for (d, k), x in zip(near, w): Z[k]["pop"] += float(r["population_2025"])*x/sum(w); Z[k]["jobs"] += float(r["jobs_fte_2023"])*x/sum(w)
    for z in Z.values():
        if z["kind"] == "stub":
            z["prod"] = CAR_PER_RESIDENT*z["pop"] + BACK*CAR_PER_JOB*z["jobs"]; z["attr"] = CAR_PER_JOB*z["jobs"] + BACK*CAR_PER_RESIDENT*z["pop"]
            if not z["inn"]: z["prod"] = 0
            if not z["out"]: z["attr"] = 0
    return Z

class Graph:
    """edge based graph with turn penalties"""
    def __init__(self, net):
        self.net = net; self.succ = {}; self.t = {}
        for e in net.getEdges():
            if not e.allows("passenger"): continue
            tls = e.getToNode().getType() == "traffic_light"
            self.t[e.getID()] = e.getLength()/e.getSpeed() + (12 if tls else 0)
            self.succ[e.getID()] = [(f.getID(), 3 if any(c.getDirection() in "lLt" for c in cs) and not tls else 1) for f, cs in e.getOutgoing().items() if f.allows("passenger") and not all(c.getDirection() == "t" for c in cs)]
    def sp(self, a, b, mult=None, t=None):
        t = t or self.t; mult = mult or {}; Q = [(t[a], a, None)]; prev = {}
        while Q:
            d, e, p = heapq.heappop(Q)
            if e in prev: continue
            prev[e] = p
            if e == b:
                r = [e]
                while prev[r[-1]] is not None: r.append(prev[r[-1]])
                return r[::-1]
            for f, c in self.succ[e]:
                if f not in prev: heapq.heappush(Q, (d + t[f]*mult.get(f, 1) + c, f, e))
        return None
    def cost(self, r, t=None): t = t or self.t; return sum(t[e] for e in r) + sum(dict(self.succ[a]).get(b, 0) for a, b in zip(r, r[1:]))
    def paths(self, a, b, k=3, t=None, slack=1.35):
        res = []; m = {}
        for _ in range(k*3):
            r = self.sp(a, b, m, t)
            if r is None: break
            if r not in res and (not res or (self.cost(r, t) <= slack*self.cost(res[0], t) and len(set(r)) == len(r))): res.append(r)
            for e in r: m[e] = m.get(e, 1)*1.3
            if len(res) >= k: break
        return res
