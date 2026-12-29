"""Vergleicht feste und verkehrsabhaengige Steuerung (Szenario 2) ueber gleiche Seeds.

Aufruf: python compare_scenario_2.py    (nach RunSimulation.py mit --control fixed und adaptive)
Gridlock = mindestens ein Teleport. Mittelwerte werden getrennt fuer Seeds ausgewiesen, in denen beide Varianten stabil sind.
"""
import re

import pandas as pd

import sumo_utils as su

BASE = su.ROOT / "simulation_output" / "scenario_2_draft_adaptive"
PEAK = (3600, 7200)
T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}   # t-Quantil nach Anzahl Paare


def row(folder):
    s, _ = su.parse_log(folder)
    q = pd.read_csv(folder / "queues.csv").query("@PEAK[0] <= time < @PEAK[1]").drop(columns="time")
    t = su.read_tripinfo(folder)
    pk = t[t["finished"] & t["depart"].between(*PEAK, inclusive="left")]
    return {"eingefuegt": s["inserted"], "nicht_eingefuegt": s["waiting_to_enter"], "teleports": s["teleports"],
            "zeitverlust_s": s["mean_timeloss_s"], "zeitverlust_07_08_s": pk["timeLoss"].mean(),
            "schlange_07_08_fz": q.sum(axis=1).mean(), **{f"schlange_{g}": q[g].mean() for g in q}}


rows = {}
for f in sorted(BASE.glob("*_seed*")):
    control, seed = re.fullmatch(r"(\w+)_seed(\d+)", f.name).groups()
    rows[int(seed), control] = row(f)
df = pd.DataFrame(rows).T.rename_axis(["seed", "steuerung"]).sort_index()
df.to_csv(su.ROOT / "simulation_analysis" / "scenario_2_draft_results.csv", float_format="%.2f")
main = ["eingefuegt", "nicht_eingefuegt", "teleports", "zeitverlust_s", "zeitverlust_07_08_s", "schlange_07_08_fz"]
pd.set_option("display.width", 160)
print(df[main].round(1).to_string())

w = df.unstack("steuerung").dropna()
grid = w["teleports"] > 0
print("\nLaeufe mit Gridlock von", len(w), ":", grid.sum().to_dict())
both = w[~grid.any(axis=1)]
print(f"\nSeeds, in denen beide stabil sind: {list(both.index)}")
for m in main[3:] + [c for c in df if re.fullmatch("schlange_[A-G]", c)]:
    d = both[m]["adaptive"] - both[m]["fixed"]
    half = T95.get(len(d), 2.0) * d.std() / len(d) ** .5 if len(d) > 1 else float("nan")
    print(f"  {m:22s} fest {both[m]['fixed'].mean():6.1f}  adaptiv {both[m]['adaptive'].mean():6.1f}  Differenz {d.mean():+5.1f} (95 %: +/- {half:.1f})")
