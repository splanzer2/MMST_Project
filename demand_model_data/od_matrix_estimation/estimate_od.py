"""OD estimation and demand generation.

method "furness"  : Furness balancing of entry/exit totals, shortest path only (reference, approach of the interim model)
method "riehl"    : entropy maximisation class of the course toolbox (Riehl) on the same marginals, shortest path only
method "gls"      : generalised least squares: OD flows reproduce all 13 directional counts, stay close to the seed matrix and to the
                    soft priors of the uncounted gates (NPVM) and neighbourhoods (population, jobs); routes from a stochastic user equilibrium
"""
import json, sys
from scipy.optimize import lsq_linear
from common import *
NPVM_FACTOR = 1.25     # counted / modelled volume 07-08 over all stations (NPVM is a model for an average weekday, 2017 base)
INBOUND = 0.55         # entry share at uncounted gates in the morning peak (assumption)
SIG = dict(count=.02, gate=.30, stub=.50, link=.25); MU = 0.02
# soft two-way link targets from the national model NPVM (07-08) for corridors without a count station: (edge, reverse edge, NPVM volume)
NPVM_LINKS = {"Rohrerstrasse": ("326801298", "-326801298", 1800), "Aaretalstrasse": ("326801297", "83105501", 1848), "Industriestrasse": ("1288179076", "-1288179076", 404), "Neubuchsstrasse": ("1058516778", "-1058516778", 717),
    "Tellistrasse east": ("53790182", "-53790182", 668), "Feerstrasse": ("1144902757", None, 694), "Bahnhofstrasse east": ("30240192", None, 541), "Buchserstrasse KP": ("1383642509", "-1383642509", 871)}
# directional target: the canton (VM Region Aarau, 2019, p. 72) meters the Rohrerstrasse inflow at the Kreuzplatz down to 860 veh/h in the morning peak, so the unmetered inflow is higher
CANTON_LINK = ("41529240", 900.0, .10)
THETA = 0.06           # logit scale [1/s]
QUARTER = 900; T0 = 6*3600; WARM = 900

class Model:
    def __init__(self, alpha_stub=1.0, npvm=NPVM_FACTOR, theta=THETA):
        self.net = sumolib.net.readNet(NETFILE); self.Z = zones(self.net); self.G = Graph(self.net); self.C = counts(); self.theta = theta; self.npvm = npvm
        tot = {h: sum(c["h"][h] for c in self.C.values()) for h in HOURS}; self.prof = {h: tot[h]/tot["07"] for h in HOURS}
        gate_in = {"A1R": ("1392","R1"), "MUE": ("1047","R2"), "HBS": ("1389","R2")}; gate_out = {"A1R": ("1392","R2"), "MUE": ("1047","R1"), "HBS": ("1389","R1")}
        self.P, self.Q = {}, {}                      # priors per hour: departures, arrivals; (value, relative sigma)
        for z, d in self.Z.items():
            for h in HOURS:
                if d["kind"] == "stub": p, q, s = alpha_stub*d["prod"]*self.prof[h], alpha_stub*d["attr"]*self.prof[h], SIG["stub"]
                elif z in gate_in: p, q, s = self.C[gate_in[z]]["h"][h], self.C[gate_out[z]]["h"][h], SIG["count"]
                elif z == "BUC": p, q, s = self.C[("1624","R1")]["h"][h], self.C[("1624","R2")]["h"][h], .15    # counted 200 m further in, stubs in between
                else: p, q, s = d["prior"]*npvm*INBOUND*self.prof[h], d["prior"]*npvm*(1-INBOUND)*self.prof[h], SIG["gate"]
                self.P[z, h] = (p, s); self.Q[z, h] = (q, s)
        self.od = [(a, b) for a in self.Z for b in self.Z if a != b and self.Z[a]["inn"] and self.Z[b]["out"]]
        self.paths = {}; self.share = {}; self.assign(None, first=True)

    def seedw(self, a, b):
        w = WEAK.get(frozenset((a, b)), 1.0)
        if self.Z[a]["kind"] == self.Z[b]["kind"] == "stub": w = 0.3          # short trips inside the centre are mostly made on foot, by bike or bus
        return w

    def furness(self, h, it=200):
        A = list(self.Z); I = np.array([self.P[z, h][0] if self.Z[z]["inn"] else 0 for z in A]); O = np.array([self.Q[z, h][0] if self.Z[z]["out"] else 0 for z in A]); O = O*I.sum()/O.sum()
        M = np.array([[self.seedw(a, b) if a != b else 0 for b in A] for a in A])
        for _ in range(it):
            M *= np.divide(I, M.sum(1), out=np.zeros(len(A)), where=M.sum(1) > 0)[:, None]; M *= np.divide(O, M.sum(0), out=np.zeros(len(A)), where=M.sum(0) > 0)
        ix = {z: i for i, z in enumerate(A)}; return np.array([M[ix[a], ix[b]] for a, b in self.od]), I, O, A

    def assign(self, times, first=False, weight=1.0, aon=False):
        """logit split over up to 3 routes, averaged with the previous split (method of successive averages)"""
        t = dict(self.G.t); t.update(times or {})
        for od in self.od:
            a, b = od; P = self.paths.setdefault(od, [])
            for r in self.G.paths(self.Z[a]["inn"], self.Z[b]["out"], 1 if aon else 3, t):
                if r not in P: P.append(r)
            c = np.array([self.G.cost(r, t) for r in P]); w = np.exp(-self.theta*(c - c.min())); w /= w.sum()
            old = np.zeros(len(P)); s = self.share.get(od, []); old[:len(s)] = s
            self.share[od] = w if first or not len(s) else (1-weight)*old + weight*w

    def gls(self, h):
        T, *_ = self.furness(h); T = np.maximum(T, .02); n = len(T); rows, rhs = [], []
        for c in self.C.values():
            r = np.array([sum(s for p, s in zip(self.paths[od], self.share[od]) if c["edge"] in p) for od in self.od]); k = max(c["h"][h], 50)*SIG["count"]; rows.append(r/k); rhs.append(c["h"][h]/k)
        for e1, e2, v in NPVM_LINKS.values():
            ids = [e for e in self.G.t if e.split("#")[0] in (e1, e2)]; first = {x: [e for e in ids if e.split("#")[0] == x][:1] for x in (e1, e2) if x}
            use = {e for l in first.values() for e in l}; v = v*self.npvm*self.prof[h]; k = v*SIG["link"]
            rows.append(np.array([sum(s for p, s in zip(self.paths[od], self.share[od]) if use & set(p)) for od in self.od])/k); rhs.append(v/k)
        e, v, s = CANTON_LINK; v = v*self.prof[h]; rows.append(np.array([sum(x for p, x in zip(self.paths[od], self.share[od]) if e in p) for od in self.od])/(v*s)); rhs.append(1/s)
        for z in self.Z:
            for D_, pos in ((self.P, 0), (self.Q, 1)):
                v, s = D_[z, h]
                if v <= 0 or s == SIG["count"]: continue
                k = max(v*s, 5); rows.append(np.array([1.0 if od[pos] == z else 0 for od in self.od])/k); rhs.append(v/k)
        A = np.vstack([np.array(rows), np.diag(np.sqrt(MU/T))]); b = np.concatenate([rhs, np.sqrt(MU/T)*T])
        # variable scaling T = sqrt(T0)*x improves conditioning
        S = np.sqrt(T); return lsq_linear(A*S, b, bounds=(0, np.inf), max_iter=200).x*S

    def solve(self, method="gls"):
        self.T = {}
        for h in HOURS:
            if method == "gls": self.T[h] = self.gls(h)
            else:
                f, I, O, A = self.furness(h)
                if method == "riehl":
                    c = os.environ.get("MMST_COURSE", os.path.join(HERE, "../../../eth_microsimulation_traffic"))
                    if not os.path.isdir(c): raise SystemExit("method riehl needs the course tools: git clone https://github.com/DerKevinRiehl/eth_microsimulation_traffic next to this repository, or set MMST_COURSE to the clone")
                    sys.path.insert(0, os.path.join(c, "sumo_analysis_tools_riehl")); from sumotool_riehl_OD_Matrix_Estimation_tools import OD_MatrixEstimator
                    np.random.seed(1); mask = np.array([[float((a, b) in set(self.od)) for b in A] for a in A]); keep_i, keep_o = I > 0, O > 0
                    e = OD_MatrixEstimator(I[keep_i], O[keep_o], mask[np.ix_(keep_i, keep_o)], algorithm="Entropy-Maximization"); M = np.zeros(mask.shape); M[np.ix_(keep_i, keep_o)] = e.run_estimation()
                    ix = {z: i for i, z in enumerate(A)}; f = np.array([M[ix[a], ix[b]] for a, b in self.od])
                self.T[h] = f
        return self.T

    def station_fit(self):
        out = []
        for k, c in self.C.items():
            for h in HOURS: out.append((k, h, c["h"][h], sum(T*sum(s for p, s in zip(self.paths[od], self.share[od]) if c["edge"] in p) for T, od in zip(self.T[h], self.od))))
        return out

    # ---------------------------------------------------------------- demand file
    def quarters(self):
        """demand level per 15 min: linear interpolation between hourly means, rescaled so that every hourly total is kept"""
        mid = np.array([5.5, 6.5, 7.5, 8.5, 9.5]); tot = np.array([sum(float(r["h"+h]) for r in csv.DictReader(open(os.path.join(D, "researched_data/demand_data/counts_2025_dwv.csv")))) for h in ("05", "06", "07", "08", "09")])
        out = {}
        for i, h in enumerate(HOURS):
            q = np.interp([6+i+.125, 6+i+.375, 6+i+.625, 6+i+.875], mid, tot); out[h] = q/q.mean()
        return out

    def write(self, path, vtypes, scale=1.0, minflow=0.3, meta=""):
        Qf = self.quarters(); L = ['<?xml version="1.0" encoding="UTF-8"?>', f"<!-- generated by estimate_od.py {meta}. Time = seconds after midnight. -->", "<routes>", vtypes]
        hg = {"A1R": .042, "MUE": .051, "HBS": .036, "BUC": .043}
        for z in self.Z: L.append(f'    <vTypeDistribution id="mix_{z}" vTypes="pw lw" probabilities="{1-hg.get(z, .04 if self.Z[z]["kind"] == "gate" else .02):.3f} {hg.get(z, .04 if self.Z[z]["kind"] == "gate" else .02):.3f}"/>')
        rid, routes = {}, []; dist, flows = [], []
        for h in HOURS:
            for z in self.Z:
                items = []
                for T, od in zip(self.T[h], self.od):
                    if od[0] != z or T < minflow: continue
                    for p, s in zip(self.paths[od], self.share[od]):
                        if s < .03: continue
                        k = " ".join(p)
                        if k not in rid: rid[k] = f"{od[0]}_{od[1]}_{len(rid)}"; routes.append(f'    <route id="{rid[k]}" edges="{k}"/>')
                        items.append((rid[k], T*s))
                orig = sum(T for T, od in zip(self.T[h], self.od) if od[0] == z)
                if not items or orig <= 0: continue
                dist.append(f'    <routeDistribution id="d_{z}_{h}" routes="{" ".join(i for i, _ in items)}" probabilities="{" ".join(f"{v:.2f}" for _, v in items)}"/>')
                H = int(h)*3600; iv = [(H + q*QUARTER, H + (q+1)*QUARTER, orig*Qf[h][q]) for q in range(4)]
                if h == "06": iv.insert(0, (H - WARM, H, orig*Qf[h][0]*.8))
                for b, e, v in iv: flows.append((b, f'    <flow id="{z}_{b}" begin="{b}" end="{e}" period="exp({v*scale/3600:.6f})" type="mix_{z}" route="d_{z}_{h}" departLane="best" departSpeed="desired"/>'))
        L += routes + dist + [f for _, f in sorted(flows, key=lambda x: x[0])] + ["</routes>"]
        open(path, "w").write("\n".join(L) + "\n")

    def dump(self, stem):
        json.dump(dict(od=self.od, T={h: list(map(float, v)) for h, v in self.T.items()}, paths=[self.paths[o] for o in self.od], share=[list(map(float, self.share[o])) for o in self.od]), open(stem + ".json", "w"))
    def load(self, stem):
        d = json.load(open(stem + ".json")); self.od = [tuple(x) for x in d["od"]]; self.T = {h: np.array(v) for h, v in d["T"].items()}
        self.paths = {o: p for o, p in zip(self.od, d["paths"])}; self.share = {o: np.array(s) for o, s in zip(self.od, d["share"])}
geh = lambda m, c: (2*(m-c)**2/(m+c))**.5 if m+c else 0
