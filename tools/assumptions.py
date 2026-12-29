"""Sensitivity of the main result to model assumptions: the OD matrix is re-estimated with changed priors, then base and scenario 12 are compared at the demand of today and at +10 % (2 seeds)."""
import json
from batch import *
from build_scenario import *
import build_all as B, pandas as pd, numpy as np
V = {"zones_half": ("neighbourhood traffic prior x 0.5", dict(alpha_stub=.5)), "zones_plus50": ("neighbourhood traffic prior x 1.5", dict(alpha_stub=1.5)), "gates_low": ("uncounted gates: NPVM factor 1.0 instead of 1.25", dict(npvm=1.0)), "gates_high": ("uncounted gates: NPVM factor 1.5", dict(npvm=1.5)), "gates_count": ("uncounted gates: NPVM factor 1.64 (ratio of all counts to NPVM)", dict(npvm=1.64))}
S = os.path.join(ROOT, "simulation_models/sensitivity")
def main():
    p = json.load(open(os.path.join(ROOT, "simulation_analysis/results/calibrated_params.json"))); J = []; info = {}
    for n, (d, kw) in V.items():
        m = E.Model(**kw); ref = json.load(open(os.path.join(E.HERE, "od_final.json"))); m.paths = {tuple(o): q for o, q in zip(ref["od"], ref["paths"])}; m.share = {tuple(o): E.np.array(q) for o, q in zip(ref["od"], ref["share"])}; m.solve("gls"); g = max(E.geh(v, c) for *_, c, v in m.station_fit()); info[n] = (d, sum(m.T["07"]), g)
        for k in (1, 12):
            f = os.path.join(S, f"{n}_{k}_model"); src = os.path.join(ROOT, f"simulation_models/scenario_{k}_model"); os.makedirs(f, exist_ok=True)
            for x in ("Network.net.xml", "AdditionalFiles.xml", "Configuration.sumocfg"): shutil.copy(os.path.join(src, x), f)
            q = os.path.join(f, "Demand.xml"); m.write(q, vtypes(p), meta=d)
            if k == 12: t = open(q).read(); open(q, "w").write(t.replace(B.OLD, B.NEW)); r = open(os.path.join(src, "RunSimulation.py")).read(); open(os.path.join(f, "RunSimulation.py"), "w").write(r.replace('os.path.join(SCEN_DIR, "..", "common")', 'os.path.join(SCEN_DIR, "..", "..", "common")'))
            J += [(f"sens_{n}_{k}", f, s, x) for x in (1.0, 1.1) for s in (1, 2)]
    with ThreadPoolExecutor(2) as ex: R = pd.DataFrame(list(ex.map(one, J)))
    ref = pd.DataFrame([json.load(open(f"{RUNS}/scenario_{k}{t}/seed{s}/kpi.json")) for k in (1, 12) for t in ("", "_x1.10") for s in (1, 2)]); ref["scenario"] = "sens_reference_" + ref.scenario.str.split("_").str[1]; R = pd.concat([ref, R])
    m = E.Model(); m.load(os.path.join(E.HERE, "od_final")); info = {"reference": ("reference", sum(m.T["07"]), max(E.geh(v, c) for *_, c, v in m.station_fit())), **info}
    g = lambda n, k, x: R[(R.scenario == f"sens_{n}_{k}") & (R.scale == x)]
    L = ["## Model assumptions\n\nMean of two seeds. The OD matrix was re-estimated with the changed assumption, so all counts are still reproduced. Error = mean absolute travel time error of the base against TomTom 07:30 at the demand of today.\n", "| Assumption | Trips 07-08 | max. GEH of the estimate | TomTom error | Base today [s/veh] | Scenario 12 today | Change | Base +10 % | Scenario 12 +10 % | Change |", "|---|---|---|---|---|---|---|---|---|---|"]; out = []
    for n, (d, T, q) in info.items():
        a, b, c, e = (g(n, k, x).delay.mean() for x in (1.0, 1.1) for k in (1, 12)); t = np.mean([abs(g(n, 1, 1.0)["tt_"+o].mean()/v[2]-1) for o, v in M.TOMTOM.items()])
        L.append(f"| {d} | {T:.0f} | {q:.2f} | {100*t:.1f} % | {a:.1f} | {b:.1f} | {100*(b/a-1):+.0f} % | {c:.1f} | {e:.1f} | {100*(e/c-1):+.0f} % |"); out.append(dict(variant=n, description=d, trips_07=T, geh_max=q, tomtom_error=t, base_100=a, scenario_12_100=b, change_100=100*(b/a-1), base_110=c, scenario_12_110=e, change_110=100*(e/c-1), teleports=g(n, 1, 1.1).teleports.sum()))
    open(os.path.join(ROOT, "docs/_assumptions.md"), "w").write("\n".join(L) + "\n"); pd.DataFrame(out).to_csv(os.path.join(ROOT, "simulation_analysis/results/assumptions.csv"), index=False); print("\n".join(L))
if __name__ == "__main__": main()
