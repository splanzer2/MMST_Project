"""Vergleicht Basis, Szenario 2 und Szenario 3 ueber gleiche Seeds: Tabelle und Figures (figures_scenario_3/).
Vorher RunSimulation.py von Szenario 2 und 3 rechnen (je --control fixed und adaptive)."""
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import sumo_utils as su

O = su.ROOT / "simulation_output"
OUT = su.ROOT / "simulation_analysis" / "figures_scenario_3"
OUT.mkdir(exist_ok=True)
PEAK = (3600, 7200)
T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}
VAR = {"Base": ("scenario_2_draft_adaptive", "fixed"), "Scenario 2": ("scenario_2_draft_adaptive", "adaptive"),
       "Gais only": ("scenario_3_draft_gais", "fixed"), "Scenario 3": ("scenario_3_draft_gais", "adaptive")}
MAIN = ["Base", "Scenario 2", "Scenario 3"]
COL = dict(zip(MAIN, ["#257de0", "#f47230", "#00b894"]))
DESC = {"Base": "Base (fixed-time)", "Scenario 2": "Scenario 2 (adaptive Kreuzplatz)", "Gais only": "Gais metering only (fixed-time Kreuzplatz)",
        "Scenario 3": "Scenario 3 (adaptive + Gais metering)"}

rows, queue = {}, {}
for v, (d, c) in VAR.items():
    for f in sorted((O / d).glob(f"{c}_seed*")):
        s = int(re.search(r"\d+$", f.name)[0])
        g, _ = su.parse_log(f)
        t = su.read_tripinfo(f)
        q = pd.read_csv(f / "queues.csv").set_index("time").sum(axis=1)
        queue[v, s] = q
        qp = q[(q.index >= PEAK[0]) & (q.index < PEAK[1])]
        pk = t[t["finished"] & t["depart"].between(*PEAK, inclusive="left")]
        herz = pk[pk["id"].str.startswith("HintBahnhofstr__")]
        rows[s, v] = {"inserted": g["inserted"], "waiting": g["waiting_to_enter"], "teleports": g["teleports"], "timeloss": g["mean_timeloss_s"],
                      "timeloss_peak": pk["timeLoss"].mean(), "queue_peak": qp.mean(), "timeloss_eastbound_peak": herz["timeLoss"].mean()}
df = pd.DataFrame(rows).T.rename_axis(["seed", "variant"])
w = df.unstack("variant").dropna()
w.stack("variant", future_stack=True).to_csv(su.ROOT / "simulation_analysis" / "scenario_3_draft_results.csv", float_format="%.2f")
bad = w["teleports"] > 0
pd.set_option("display.width", 200)
print(w[["teleports", "timeloss", "waiting"]].round(1).to_string())
print("\nGridlock von", len(w), ":", bad.sum().to_dict())


def pair(a, b):
    ok = w.index[~bad[a] & ~bad[b]]
    for m in ("timeloss", "timeloss_peak", "queue_peak", "timeloss_eastbound_peak"):
        x, y = w[m][a].loc[ok], w[m][b].loc[ok]; d = y - x
        print(f"  {a} -> {b} (n={len(ok)}) {m:24s} {x.mean():6.1f} -> {y.mean():6.1f}  {d.mean():+5.1f} +/- {T95.get(len(d), 2) * d.std() / len(d) ** .5:.1f}")


for p in (("Base", "Scenario 3"), ("Scenario 2", "Scenario 3"), ("Base", "Gais only"), ("Gais only", "Scenario 3")):
    pair(*p)

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.titlesize": 11, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.axisbelow": True})
seeds = list(w.index)
fig, ax = plt.subplots(figsize=(7.5, 4.6))
for y, v in enumerate(VAR):
    for x, s in enumerate(seeds):
        b = bad.loc[s, v]
        ax.scatter(x, -y, s=180, marker="X" if b else "o", color="#c62f2f" if b else "#c9ced6", lw=0)
    ax.text(-.4, -y + .32, f"{DESC[v]}: gridlock in {bad[v].sum()} of {len(seeds)} runs")
ax.set(xticks=range(len(seeds)), xticklabels=seeds, xlabel="Random seed", yticks=[], ylim=(-3.4, .7), title="Stability of all runs")
ax.spines["left"].set_visible(False); ax.tick_params(length=0)
ax.scatter([], [], s=70, color="#c9ced6", label="stable"); ax.scatter([], [], s=70, marker="X", color="#c62f2f", label="gridlock (teleports)")
ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, -.13))
fig.savefig(OUT / "1_stability.png", dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)

ok = list(w.index[~bad[MAIN].any(axis=1)])
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.3], "wspace": .22})
for k, v in enumerate(MAIN):
    m = [w[c][v].loc[ok].mean() for c in ("timeloss", "timeloss_peak")]
    x = np.arange(2) + (k - 1) * .27
    a.bar(x, m, width=.25, color=COL[v], label=DESC[v])
    for i, (xx, yy) in enumerate(zip(x, m)):
        a.text(xx, yy + .8, f"{yy:.0f}", ha="center", fontsize=9)
    q = pd.DataFrame({s: queue[v, s] for s in ok}); q = q.groupby((q.index - 1) // 300).mean().mean(axis=1)
    b.plot(6 + (q.index + .5) / 12, q, color=COL[v], lw=2)
a.set(xticks=[0, 1], xticklabels=["06:00–09:00", "07:00–08:00"], ylabel="Mean time loss per trip [s]", title="Time loss"); a.grid(axis="y", color=GRID); a.tick_params(length=0)
b.set(xticks=[6, 7, 8, 9], xticklabels=["06:00", "07:00", "08:00", "09:00"], xlim=(6, 9), ylim=(0, None), ylabel="Halting vehicles", title="Queue at Kreuzplatz, all approaches"); b.grid(axis="y", color=GRID)
fig.legend(*a.get_legend_handles_labels(), frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.5, -.07))
fig.text(.5, -.1, f"Mean of the seeds without gridlock in all three variants (n = {len(ok)}: {', '.join(map(str, ok))})", ha="center", color=MUTED, fontsize=9)
fig.savefig(OUT / "2_time_loss_and_queue.png", dpi=200, bbox_inches="tight", facecolor="white")
