"""Resumable batch runner: python batch.py <scenario folder name or path> --seeds 1-10 [--scale 1.1]. Raw runs in $MMST_RUNS (default <repo>/runs, not versioned); KPIs in simulation_analysis/results/runs.csv"""
import argparse, json, re, time
from concurrent.futures import ThreadPoolExecutor
from simlib import *
sys.path.insert(0, os.path.join(ROOT, "simulation_analysis"))
import metrics as M
RUNS = os.environ.get("MMST_RUNS", os.path.join(ROOT, "runs")); MODELS = os.path.join(ROOT, "simulation_models")
def seeds(s): return [i for p in s.split(",") for i in (range(int(p.split("-")[0]), int(p.split("-")[-1]) + 1))]
def one(job):
    name, scen, seed, scale = job; tag = f"{name}{'' if scale == 1 else f'_x{scale:.2f}'}"; o = os.path.join(RUNS, tag, f"seed{seed}"); f = o + "/kpi.json"
    if os.path.exists(f): return json.load(open(f))
    os.makedirs(o, exist_ok=True); t = time.time(); ctl = os.path.join(scen, "RunSimulation.py"); extra = ["--scale", str(scale)] if scale != 1 else []
    if os.path.exists(ctl):
        r = subprocess.run([sys.executable, ctl, "--seed", str(seed), "--out", o, "--libsumo", "--emissions", *(["--scale", str(scale)] if scale != 1 else [])], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(name + r.stderr[-2500:])
    else: run(scen, o, seed, extra, emissions=True)
    k = {a: (None if b != b else float(b)) for a, b in M.kpis(o).items()}; k.update(scenario=name, seed=seed, scale=scale, runtime=time.time()-t, **{"tt_"+a: (None if b != b else float(b)) for a, b in M.relations(M.trips(o)).items()})
    json.dump(k, open(f, "w")); print(tag, seed, {a: round(k[a], 1) for a in ("delay", "delay_peak", "dd_peak", "p95_peak", "teleports", "geh_mean", "runtime")}, flush=True); return k
def collect():
    """local runs replace the same (scenario, scale, seed) in runs.csv, all other rows stay"""
    import glob, pandas as pd
    c, key = os.path.join(ROOT, "simulation_analysis/results/runs.csv"), ["scenario", "scale", "seed"]; d = pd.DataFrame([json.load(open(f)) for f in glob.glob(RUNS + "/scenario_*/seed*/kpi.json")]).drop(columns=["runtime"])
    if os.path.exists(c): d = pd.concat([pd.read_csv(c), d], ignore_index=True)
    d = d.drop_duplicates(key, keep="last").sort_values(key); d.to_csv(c, index=False); return d
def batch(jobs, workers=int(os.environ.get("MMST_WORKERS", 2))):
    with ThreadPoolExecutor(workers) as ex: r = list(ex.map(one, jobs))
    collect(); return r
def path(n):
    """folder of a scenario: the three scenarios of the report lie in simulation_models/, all further variants in simulation_models/variants/"""
    if os.path.isdir(n): return n
    p = os.path.join(MODELS, n); return p if os.path.isdir(p) else os.path.join(MODELS, "variants", n)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("scenarios", nargs="+"); a.add_argument("--seeds", default="1-3"); a.add_argument("--scale", type=float, nargs="+", default=[1.0]); a = a.parse_args()
    batch([(os.path.basename(path(s).rstrip("/")).replace("_model", ""), path(s), i, x) for s in a.scenarios for x in a.scale for i in seeds(a.seeds)])
