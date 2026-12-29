"""Sensitivity of the main result to model assumptions: the OD matrix is re-estimated with changed priors, then the three scenarios are compared at the demand of today and at +10 % (2 seeds)."""
import json
from batch import *
from build_scenario import *
import pandas as pd, numpy as np
V = {"zones_half": ("neighbourhood traffic prior x 0.5", dict(alpha_stub=.5)), "zones_plus50": ("neighbourhood traffic prior x 1.5", dict(alpha_stub=1.5)), "gates_low": ("uncounted gates: NPVM factor 1.0 instead of 1.25", dict(npvm=1.0)), "gates_high": ("uncounted gates: NPVM factor 1.5", dict(npvm=1.5)), "gates_count": ("uncounted gates: NPVM factor 1.64 (ratio of all counts to NPVM)", dict(npvm=1.64))}
S = os.path.join(ROOT, "simulation_models/sensitivity")
def main():
    p = json.load(open(os.path.join(ROOT, "simulation_analysis/results/calibrated_params.json"))); J = []; info = {}
    for n, (d, kw) in V.items():
        m = E.Model(**kw); ref = json.load(open(os.path.join(E.HERE, "od_final.json"))); m.paths = {tuple(o): q for o, q in zip(ref["od"], ref["paths"])}; m.share = {tuple(o): E.np.array(q) for o, q in zip(ref["od"], ref["share"])}; m.solve("gls"); g = max(E.geh(v, c) for *_, c, v in m.station_fit()); info[n] = (d, sum(m.T["07"]), g)
        for k in (1, 2, 3):
            f = os.path.join(S, f"{n}_{k}_model"); src = os.path.join(ROOT, f"simulation_models/scenario_{k}_model"); os.makedirs(f, exist_ok=True)
            for x in ("Network.net.xml", "AdditionalFiles.xml", "Configuration.sumocfg"): shutil.copy(os.path.join(src, x), f)
            q = os.path.join(f, "Demand.xml"); m.write(q, vtypes(p), meta=d)
            if k != 1: r = open(os.path.join(src, "RunSimulation.py")).read(); open(os.path.join(f, "RunSimulation.py"), "w").write(r.replace('os.path.join(SCEN_DIR, "..", "common")', 'os.path.join(SCEN_DIR, "..", "..", "common")'))
            J += [(f"sens_{n}_{k}", f, s, x) for x in (1.0, 1.1) for s in (1, 2)]
    with ThreadPoolExecutor(int(os.environ.get("MMST_WORKERS", 2))) as ex: R = pd.DataFrame(list(ex.map(one, J)))
    ref = pd.DataFrame([json.load(open(f"{RUNS}/scenario_{k}{t}/seed{s}/kpi.json")) for k in (1, 2, 3) for t in ("", "_x1.10") for s in (1, 2)]); ref["scenario"] = "sens_reference_" + ref.scenario.str.split("_").str[1]; R = pd.concat([ref, R])
    m = E.Model(); m.load(os.path.join(E.HERE, "od_final")); info = {"reference": ("reference", sum(m.T["07"]), max(E.geh(v, c) for *_, c, v in m.station_fit())), **info}
    g = lambda n, k, x: R[(R.scenario == f"sens_{n}_{k}") & (R.scale == x)]
    L = ["## Model assumptions\n\nMean of two seeds. The OD matrix was re-estimated with the changed assumption, so all counts are still reproduced. Error = mean absolute travel time error of the base against TomTom 07:30 at the demand of today. S1 to S3 = mean delay of the scenarios [s/veh], in brackets the change against S1.\n", "| Assumption | Trips 07-08 | max. GEH of the estimate | TomTom error | S1 today | S2 today | S3 today | S1 +10 % | S2 +10 % | S3 +10 % |", "|---|---|---|---|---|---|---|---|---|---|"]; out = []
    for n, (d, T, q) in info.items():
        v = {(k, x): g(n, k, x).delay.mean() for x in (1.0, 1.1) for k in (1, 2, 3)}; t = np.mean([abs(g(n, 1, 1.0)["tt_"+o].mean()/w[2]-1) for o, w in M.TOMTOM.items()])
        L.append(f"| {d} | {T:.0f} | {q:.2f} | {100*t:.1f} % | " + " | ".join(f"{v[k, x]:.1f}" + (f" ({100*(v[k, x]/v[1, x]-1):+.0f} %)" if k > 1 else "") for x in (1.0, 1.1) for k in (1, 2, 3)) + " |")
        out.append(dict(variant=n, description=d, trips_07=T, geh_max=q, tomtom_error=t, **{f"s{k}_{100*x:.0f}": v[k, x] for x in (1.0, 1.1) for k in (1, 2, 3)}, **{f"change_s{k}_{100*x:.0f}": 100*(v[k, x]/v[1, x]-1) for x in (1.0, 1.1) for k in (2, 3)}))
    open(os.path.join(ROOT, "docs/_assumptions.md"), "w").write("\n".join(L) + "\n"); pd.DataFrame(out).to_csv(os.path.join(ROOT, "simulation_analysis/results/assumptions.csv"), index=False); print("\n".join(L))
if __name__ == "__main__": main()
