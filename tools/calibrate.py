"""Calibration of driving behaviour: Latin hypercube over 8 parameters, objective = mean relative travel time error on six relations
(TomTom typical Tuesday 07:30) + count fit + penalty for teleports. Validation: other seeds and the hour 08-09 (TomTom 08:30), which is not used in the search."""
import json
from concurrent.futures import ThreadPoolExecutor
from scipy.stats import qmc
from build_scenario import *
sys.path.insert(0, os.path.join(ROOT, "simulation_analysis"))
import metrics as M, pandas as pd, numpy as np
RES = os.path.join(ROOT, "simulation_analysis/results"); TMP = "/tmp/cal"
R = dict(tau=(.8, 1.5), sigma=(.2, .7), sf=(.90, 1.08), dev=(.05, .15), minGap=(1.5, 3.0), accel=(1.6, 2.8), imp=(.1, .5), tau_lw=(1.0, 1.8))
def params(x): return dict(imp=round(x["imp"], 2), pw=dict(tau=round(x["tau"], 2), sigma=round(x["sigma"], 2), sf=round(x["sf"], 3), dev=round(x["dev"], 3), minGap=round(x["minGap"], 2), accel=round(x["accel"], 2)),
                           lw=dict(tau=round(x["tau_lw"], 2), sigma=round(x["sigma"], 2), sf=round(x["sf"]-.02, 3), dev=round(x["dev"]*.6, 3), minGap=round(x["minGap"]+.3, 2), accel=round(x["accel"]*.5, 2)))
def evaluate(job):
    i, p, seed = job; o = f"{TMP}/o{i}_{seed}"; f = o + "/res.json"
    if os.path.exists(f): return json.load(open(f))
    s = f"{TMP}/s{i}"
    if not os.path.exists(s + "/Configuration.sumocfg"): scenario(s, MODEL, p)
    run(s, o, seed); d = M.trips(o); k = M.kpis(o); r = M.relations(d); r2 = M.relations(d, 28800, 32400)
    e = {a: (r[a]-M.TOMTOM[a][2])/M.TOMTOM[a][2] for a in r}; e2 = {a: (r2[a]-M.TOMTOM_0830[a])/M.TOMTOM_0830[a] for a in r2}
    out = dict(id=i, seed=seed, err=float(np.mean(np.abs(list(e.values())))), bias=float(np.mean(list(e.values()))), err_0830=float(np.mean(np.abs(list(e2.values())))), geh_mean=float(k["geh_mean"]), geh5=float(k["geh5"]), teleports=k["teleports"], collisions=k["collisions"], braking=k["emergency_braking"], delay=float(k["delay"]),
               **{"tt_"+a: float(v) for a, v in r.items()}, **{"tt0830_"+a: float(v) for a, v in r2.items()}, params=p)
    out["objective"] = out["err"] + .02*out["geh_mean"] + .1*min(out["teleports"], 5); json.dump(out, open(f, "w")); print(i, seed, {a: round(out[a], 3) for a in ("objective", "err", "bias", "err_0830", "geh_mean", "teleports", "braking", "delay")}, flush=True); return out
if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True); MODEL = E.Model(); MODEL.load(os.path.join(E.HERE, "od_final")); n = 24
    U = qmc.scale(qmc.LatinHypercube(len(R), seed=7).random(n), [v[0] for v in R.values()], [v[1] for v in R.values()])
    jobs = [("default", {**DEFAULT, "imp": .3}, 1)] + [(j, params(dict(zip(R, u))), 1) for j, u in enumerate(U)]
    for i, p, _ in jobs:
        if not os.path.exists(f"{TMP}/s{i}/Configuration.sumocfg"): scenario(f"{TMP}/s{i}", MODEL, p)
    with ThreadPoolExecutor(2) as ex: out = list(ex.map(evaluate, jobs))
    best = sorted(out, key=lambda x: x["objective"])[:3]
    with ThreadPoolExecutor(2) as ex: val = list(ex.map(evaluate, [(b["id"], b["params"], s) for b in best + [out[0]] for s in (2, 3, 4)]))
    pd.json_normalize(out + val).to_csv(f"{RES}/calibration.csv", index=False)
    g = pd.DataFrame(out + val); g = g[g.id.isin([b["id"] for b in best] + ["default"])].groupby(g.id.astype(str))[["objective", "err", "bias", "err_0830", "geh_mean", "teleports", "braking"]].mean(); print(g.sort_values("objective"))
    lim = g.loc[[str(b["id"]) for b in best], "objective"].min() + .002      # practical tie: take the set with the smallest bias in the calibration hour
    w = min([b for b in best if g.loc[str(b["id"]), "objective"] <= lim], key=lambda b: abs(g.loc[str(b["id"]), "bias"])); json.dump(w["params"], open(f"{RES}/calibrated_params.json", "w"), indent=1); print(w["id"], w["params"])
