"""Parsers and performance indicators for one run folder."""
import os, re, sys
import numpy as np, pandas as pd
from lxml import etree
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(ROOT, "demand_model_data/od_matrix_estimation")]
from common import counts, HOURS
EVAL0, EVAL1 = 21600, 32400
geh = lambda m, c: np.sqrt(2*(m-c)**2/np.maximum(m+c, 1e-9))

def trips(out, emissions=False):
    rows = []
    for _, t in etree.iterparse(f"{out}/tripinfo.xml", tag="tripinfo"):
        g = t.get; r = [g("id"), g("id").split("_")[0], float(g("depart")), float(g("departDelay")), float(g("arrival")), float(g("duration")), float(g("timeLoss")), int(g("waitingCount")), float(g("waitingTime")), float(g("routeLength")), g("vType"), (g("arrivalLane") or "").rsplit("_", 1)[0], (g("departLane") or "").rsplit("_", 1)[0]]
        e = t.find("emissions"); r += [float(e.get("CO2_abs"))/1e6 if e is not None else np.nan, float(e.get("NOx_abs"))/1e3 if e is not None else np.nan]
        rows.append(r); t.clear()
    d = pd.DataFrame(rows, columns="id origin depart departDelay arrival duration timeLoss stops waiting length vtype arrEdge depEdge co2_kg nox_g".split())
    d["planned"] = np.where(d.depart >= 0, d.depart - d.departDelay, d.id.str.extract(r"_(\d+)\.")[0].astype(float)); d["delay"] = d.timeLoss + d.departDelay
    return d

def detector_counts(out):
    v = {}
    for _, i in etree.iterparse(f"{out}/detectors.xml", tag="interval"):
        if not i.get("id").startswith("st_"): continue      # control loops of scenario 3
        _, s, r, _ = i.get("id").split("_"); k = ((s, r), "%02d" % int(float(i.get("begin"))//3600)); v[k] = v.get(k, 0) + float(i.get("nVehContrib")); i.clear()
    C = counts(); return pd.DataFrame([dict(station=s, direction=r, hour=h, counted=c["h"][h], simulated=v.get(((s, r), h), 0)) for (s, r), c in C.items() for h in HOURS]).assign(geh=lambda d: geh(d.simulated, d.counted))

def safety(out):
    s = etree.parse(f"{out}/stats.xml").getroot(); t = s.find("teleports"); f = s.find("safety"); v = s.find("vehicles")
    return dict(teleports=int(t.get("total")), collisions=int(f.get("collisions")), emergency_stops=int(f.get("emergencyStops")), emergency_braking=int(f.get("emergencyBraking", 0)), waiting_end=int(v.get("waiting")), running_end=int(v.get("running")), loaded=int(v.get("loaded")))

def kpis(out):
    d = trips(out); e = d[(d.planned >= EVAL0) & (d.planned < EVAL1)]; p = e[(e.planned >= 25200) & (e.planned < 28800)]; c = detector_counts(out); k = safety(out)
    k.update(n=len(e), delay=e.delay.mean(), delay_peak=p.delay.mean(), tl=e.timeLoss.mean(), dd=e.departDelay.mean(), dd_peak=p.departDelay.mean(), total_delay_h=e.delay.sum()/3600, tt=(e.duration+e.departDelay).mean(), tt_peak=(p.duration+p.departDelay).mean(), p95_peak=p.delay.quantile(.95), stops=e.stops.mean(),
        speed=e.length.sum()/e.duration.sum()*3.6, speed_peak=p.length.sum()/p.duration.sum()*3.6, geh5=(c.geh < 5).mean(), geh_mean=c.geh.mean(), co2=e.co2_kg.sum() if e.co2_kg.notna().any() else np.nan, nox=e.nox_g.sum() if e.nox_g.notna().any() else np.nan)
    return k
# reference relations for the comparison with TomTom, Tue 07:30 typical traffic (see docs/calibration.md)
TOMTOM = {"MUE>A1R": ("-337468647","27527860",271,225), "A1R>MUE": ("186152553","337468647",229,173), "BUC>MUE": ("-326162532#1","337468647",208,127), "HBS>A1R": ("-784031102","27527860",254,205), "BAH>A1R": ("4708379","27527860",241,203), "A1R>BAH": ("186152553","-212736814",318,243)}
TOMTOM_0830 = {"MUE>A1R": 282, "A1R>MUE": 246, "BUC>MUE": 203, "HBS>A1R": 262, "BAH>A1R": 252, "A1R>BAH": 345}      # hold-out hour, not used for calibration
def relations(d, t0=25200, t1=28800):
    q = d[(d.planned >= t0) & (d.planned < t1) & (d.arrival > 0)]
    return {k: q[(q.depEdge == a) & (q.arrEdge == b)].assign(tt=lambda x: x.duration + x.departDelay).tt.median() for k, (a, b, *_ ) in TOMTOM.items()}
