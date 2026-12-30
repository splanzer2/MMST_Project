"""Tuning of variant 14 (Gais as tenth max-pressure controller) at demand +10 % with seeds that are not used for the results: python tune_gais.py [seeds]. Writes results/tuning_gais.csv"""
from batch import *
import pandas as pd
SETS = {"gain 1": "flow=12", "gain 2": "flow=12, gain=2.0", "gain 0.5": "flow=12, gain=0.5", "short hold": "flow=12, hold=(6, 12)", "long flow": "flow=24", "reach 120": "flow=12, reach_ind=120", "no coordination": "flow=12, full=9.0", "long flow, reach 120": "flow=24, reach_ind=120", "longer flow": "flow=36"}
ROUND2 = ("gain 1", "long flow", "no coordination", "long flow, reach 120", "longer flow")
def folder(name, arg):
    d = os.path.join(RUNS, "tune", name.replace(",", "").replace(" ", "_")); os.makedirs(d, exist_ok=True); src = path("scenario_14_model")
    for f in ("Network.net.xml", "Demand.xml", "AdditionalFiles.xml", "Configuration.sumocfg"): open(os.path.join(d, f), "w").write(open(os.path.join(src, f)).read())
    s = open(os.path.join(src, "RunSimulation.py")).read(); a = "GaisPressure(S, net)"; assert a in s
    s = s.replace(a, f"GaisPressure(S, net{', ' + arg if arg else ''})").replace('os.path.join(SCEN_DIR, "..", "..", "common")', repr(os.path.join(MODELS, "common"))); open(os.path.join(d, "RunSimulation.py"), "w").write(s); return d
if __name__ == "__main__":
    sd = seeds(sys.argv[1] if len(sys.argv) > 1 else "21-32"); J = [("tune_" + n.replace(",", "").replace(" ", "_"), folder(n, a), s, 1.1) for n, a in SETS.items() for s in sd if s < 27 or n in ROUND2] + [(f"scenario_{k}", path(f"scenario_{k}_model"), s, 1.1) for k in (1, 2, 3, 15) for s in sd]
    with ThreadPoolExecutor(int(os.environ.get("MMST_WORKERS", 2))) as ex: d = pd.DataFrame(list(ex.map(one, J)))
    p = d.pivot_table(index="seed", columns="scenario", values="delay"); print(p.round(1).to_string()); print(p.mean().round(1).sort_values().to_string())
    d[["scenario", "seed", "scale", "delay", "p95_peak", "teleports"]].to_csv(os.path.join(ROOT, "simulation_analysis/results/tuning_gais.csv"), index=False)
