"""Robustness tests of the controls: python robustness.py [incident] [detectors]
incident   a broken-down car blocks one of the two lanes of Rohrerstrasse before the Kreuzplatz from 07:15 to 07:30 (demand of today, ten seeds).
           The extra delay is the difference to the run with the same seed without the incident.
detectors  scenario 2 with faulty detection (demand of today, five seeds): every zone misses a share of the vehicles, or a share of the zones fails for the whole morning.
           A failed zone reports either no vehicle (failure not noticed) or a constant call (usual fail-safe setting of a controller).
           Two safeguards: the maximum red of 90 s also holds for stages without any detected vehicle, or the controller notices the failure and changes to fixed times.
Writes results/robustness_{incident,incident_profile,detectors}.csv"""
from batch import *
import pandas as pd
RES = os.path.join(ROOT, "simulation_analysis/results"); LANE, EDGES, T0, T1 = "41529240_0", "1383558447 41529240 30240290 1383642501", 26100, 27000
KS = (1, 2, 3, 14); FAULTS = {"no fault": "", "10 % of vehicles missed": "miss=.1", "30 % of vehicles missed": "miss=.3", "10 % of zones silent": "dead=.1", "25 % of zones silent": "dead=.25", "10 % silent, forced maximum red": "dead=.1), safe=True", "25 % silent, forced maximum red": "dead=.25), safe=True", "10 % silent, fixed-time fallback": "dead=.1), fallback=True", "25 % silent, fixed-time fallback": "dead=.25), fallback=True", "10 % of zones, constant call": "dead=.1, recall=True", "25 % of zones, constant call": "dead=.25, recall=True"}
def copy(k, d, demand=lambda s: s, script=lambda s: s):
    os.makedirs(d, exist_ok=True); src = path(f"scenario_{k}_model")
    for f in ("Network.net.xml", "Demand.xml", "AdditionalFiles.xml", "Configuration.sumocfg"): s = open(os.path.join(src, f)).read(); open(os.path.join(d, f), "w").write(demand(s) if f == "Demand.xml" else s)
    r = os.path.join(src, "RunSimulation.py")
    if os.path.exists(r): s = re.sub(r'os\.path\.join\(SCEN_DIR, (?:"\.\.", )+"common"\)', lambda _: repr(os.path.join(MODELS, "common")), open(r).read()); open(os.path.join(d, "RunSimulation.py"), "w").write(script(s))
    return d
def block(s):
    """insert the stopped car in time order between the flows"""
    v = f'    <vehicle id="INCIDENT" type="pw" depart="{T0}" departLane="0" departPos="0" departSpeed="5"><route edges="{EDGES}"/><stop lane="{LANE}" endPos="45" duration="{T1-T0}"/></vehicle>\n'
    for m in re.finditer(r'    <flow [^>]*begin="([\d.]+)"', s):
        if float(m[1]) > T0: return s[:m.start()] + v + s[m.start():]
def runall(J):
    with ThreadPoolExecutor(int(os.environ.get("MMST_WORKERS", 2))) as ex: return pd.DataFrame(list(ex.map(one, J)))
def folder(tag, s, x=1.0): return os.path.join(RUNS, f"{tag}{'' if x == 1 else f'_x{x:.2f}'}", f"seed{s}")
def incident(sd=range(1, 11)):
    J = [(f"incident_{k}", copy(k, os.path.join(RUNS, "models", f"incident_{k}"), demand=block), s, 1.0) for k in KS for s in sd] + [(f"scenario_{k}", path(f"scenario_{k}_model"), s, 1.0) for k in KS for s in sd]; runall(J); R, P = [], []
    for k in KS:
        for s in sd:
            a, b = (M.trips(folder(t, s)) for t in (f"scenario_{k}", f"incident_{k}")); b = b[b.origin != "INCIDENT"]; a, b = (d[(d.planned >= M.EVAL0) & (d.planned < M.EVAL1)] for d in (a, b)); g = lambda d: d.groupby((d.planned//300*300).astype(int)).delay.mean()
            e = g(b) - g(a); P += [dict(k=k, seed=s, t=t, normal=g(a)[t], incident=g(b)[t]) for t in e.index]; R.append(dict(k=k, seed=s, extra_hours=(b.delay.sum() - a.delay.sum())/3600, extra_per_trip=b.delay.mean() - a.delay.mean(), worst_5min=e.max(), **{x: M.safety(folder(f"incident_{k}", s))[x] for x in ("teleports", "collisions", "waiting_end")}))
    R = pd.DataFrame(R); R.round(3).to_csv(f"{RES}/robustness_incident.csv", index=False); pd.DataFrame(P).round(2).to_csv(f"{RES}/robustness_incident_profile.csv", index=False); print(R.groupby("k").mean().round(2).to_string())
def detectors(sd=range(1, 6)):
    J = []; names = {}
    for n, a in FAULTS.items():
        t = "faults_" + (re.sub(r"\W+", "_", a).strip("_") or "none"); names[t] = n
        J += [(t, copy(2, os.path.join(RUNS, "models", t), script=lambda s: s.replace("MaxPressure(S, net, k)", f"MaxPressure(S, net, k, faults=Faults({a}{'' if ')' in a else ')'})")), s, 1.0) for s in sd]
    d = runall(J + [("scenario_1", path("scenario_1_model"), s, 1.0) for s in sd]); d["case"] = d.scenario.map({**names, "scenario_1": "base, actuated signals"}); d = d[["case", "seed", "delay", "p95_peak", "stops", "teleports", "waiting_end"]]; d.round(3).to_csv(f"{RES}/robustness_detectors.csv", index=False); print(d.groupby("case").mean().round(1).sort_values("delay").to_string())
if __name__ == "__main__":
    a = sys.argv[1:] or ["incident", "detectors"]
    if "incident" in a: incident()
    if "detectors" in a: detectors()
