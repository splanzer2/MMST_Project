"""Figures: base (fixed-time) vs scenario 2 (adaptive). Run compare_scenario_2.py first.
Output: figures_scenario_2/*.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

import sumo_utils as su

BASE = su.ROOT / "simulation_output" / "scenario_2_draft_adaptive"
NET = su.ROOT / "simulation_models" / "scenario_2_draft_adaptive" / "Network.net.xml"
OUT = su.ROOT / "simulation_analysis" / "figures_scenario_2"
OUT.mkdir(exist_ok=True)
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
COL = {"fixed": "#257de0", "adaptive": "#f47230"}
LAB = {"fixed": "Base (fixed-time)", "adaptive": "Scenario 2 (adaptive)"}
MODES = ["fixed", "adaptive"]
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#bbbbbb", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.axisbelow": True})

df = pd.read_csv(su.ROOT / "simulation_analysis" / "scenario_2_draft_results.csv", index_col=["seed", "steuerung"])
w = df.unstack("steuerung").dropna()
grid = w["teleports"] > 0
stable = list(w.index[~grid.any(axis=1)])
note = f"seeds without gridlock in both variants (n = {len(stable)})"


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# 1 stability of all seeds, delay of the stable pairs
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [1, 1.25], "wspace": .3})
seeds = list(w.index)
for y, m in enumerate(MODES):
    for x, s in enumerate(seeds):
        g = grid.loc[s, m]
        a.scatter(x, 1 - y, s=190, marker="X" if g else "o", color="#c62f2f" if g else "#c9ced6", lw=0)
    a.text(-.5, 1 - y + .27, f"{LAB[m]}: gridlock in {grid[m].sum()} of {len(seeds)} runs", fontsize=10)
a.set(xlim=(-.7, len(seeds) - .3), ylim=(-.5, 1.65), yticks=[], xticks=range(len(seeds)), xticklabels=seeds, xlabel="Random seed")
a.set_title("Stability of all runs", pad=12); a.spines["left"].set_visible(False); a.tick_params(length=0)
a.scatter([], [], s=70, color="#c9ced6", label="stable"); a.scatter([], [], s=70, marker="X", color="#c62f2f", label="gridlock (teleports)")
a.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(-.02, -.17), fontsize=9)
tl = w["zeitverlust_s"].loc[stable]
for i, s in enumerate(stable):
    b.plot([tl.loc[s, "adaptive"], tl.loc[s, "fixed"]], [-i, -i], color="#cfcfcf", lw=2, zorder=1)
    for m in MODES:
        b.scatter(tl.loc[s, m], -i, s=75, color=COL[m], zorder=2, label=LAB[m] if i == 0 else None)
        b.text(tl.loc[s, m] + (.6 if m == "fixed" else -.6), -i, f"{tl.loc[s, m]:.0f}", va="center", ha="left" if m == "fixed" else "right", fontsize=9)
b.set(yticks=[-i for i in range(len(stable))], yticklabels=[f"Seed {s}" for s in stable], xlabel="Mean time loss per trip [s], 06:00–09:00", ylim=(-len(stable) + .4, .6))
b.set_xlim(tl.min().min() - 4, tl.max().max() + 4); b.grid(axis="x", color=GRID); b.tick_params(length=0)
b.set_title("Time loss, stable seed pairs", pad=12); b.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(-.02, -.17), fontsize=9)
save(fig, "1_stability_and_time_loss")

# 2 queues
APP = {"A": "Bahnhofstrasse, left", "B": "Bahnhofstrasse, straight", "C": "Bahnhofstrasse, right", "D": "Laurenzenvorstadt",
       "E": "Buchserstrasse, left/straight", "F": "Buchserstrasse, right", "G": "Rohrerstrasse"}
q = {m: pd.concat([pd.read_csv(BASE / f"{m}_seed{s}" / "queues.csv").assign(seed=s) for s in stable]) for m in MODES}
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.2], "wspace": .22})
h = .36
for k, m in enumerate(MODES):
    v = q[m].query("3600 <= time < 7200")[list(APP)].mean()
    y = np.arange(len(APP)) + (k - .5) * (h + .04)
    a.barh(y, v, height=h, color=COL[m], label=LAB[m])
    for yy, x in zip(y, v):
        a.text(x + .08, yy, f"{x:.1f}", va="center", fontsize=8.5)
a.set(yticks=range(len(APP)), yticklabels=APP.values(), xlabel="Halting vehicles, mean 07:00–08:00"); a.invert_yaxis(); a.tick_params(length=0)
a.grid(axis="x", color=GRID); a.set_title("Queue per approach", pad=10)
for m in MODES:
    d = q[m].assign(tot=q[m][list(APP)].sum(axis=1), bin=(q[m]["time"] - 1) // 300)
    p = d.groupby(["seed", "bin"])["tot"].mean().unstack("seed"); x = 6 + (p.index + .5) / 12
    b.fill_between(x, p.min(axis=1), p.max(axis=1), color=COL[m], alpha=.15, lw=0)
    b.plot(x, p.mean(axis=1), color=COL[m], lw=2, label=LAB[m])
b.set(xticks=[6, 7, 8, 9], xticklabels=["06:00", "07:00", "08:00", "09:00"], ylabel="Halting vehicles, all approaches", ylim=(0, None), xlim=(6, 9))
b.grid(axis="y", color=GRID); b.set_title("Total queue over time (line: mean, band: min–max)", pad=10)
hd, lb = a.get_legend_handles_labels(); fig.legend(hd, lb, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.09))
fig.text(.5, -.11, "Kreuzplatz, " + note, ha="center", color=MUTED, fontsize=9)
save(fig, "2_queues_kreuzplatz")

# 3 map of the difference in time loss
net = su.Net(NET)
def loss(m):
    e = pd.concat([su.read_edgedata(BASE / f"{m}_seed{s}") for s in stable])
    return e[(e["begin"] >= 3600) & (e["begin"] < 7200)].groupby("id")["timeLoss"].sum() / 3600 / len(stable)
d = (loss("adaptive") - loss("fixed")).reindex(net.edges).fillna(0)
d = d.loc[d.abs().sort_values().index]; lim = d.abs().max()
cm = LinearSegmentedColormap.from_list("d", ["#0d4f9e", "#6ea8e8", "#d4d4d4", "#ee8a7d", "#b3261e"])
fig, ax = plt.subplots(figsize=(11, 5))
lc = LineCollection([net.edges[e]["shape"] for e in d.index], array=d.values, cmap=cm, norm=TwoSlopeNorm(0, -lim, lim), linewidths=1.6 + 6 * d.abs().values / lim, capstyle="round")
ax.add_collection(lc); ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
cb = plt.colorbar(lc, ax=ax, shrink=.6, pad=.02); cb.outline.set_visible(False); cb.set_label("Change in time loss [veh-h], 07:00–08:00")
jx, jy = 540, 285
ax.annotate("Kreuzplatz", (jx, jy + 25), (jx + 60, jy + 190), arrowprops=dict(arrowstyle="-", color=MUTED), fontsize=10)
ax.annotate("Gais", (728, 128), (690, 20), arrowprops=dict(arrowstyle="-", color=MUTED), fontsize=10)
ax.set_title("Where scenario 2 saves (blue) or adds (red) time loss compared with the base\n", pad=0); ax.text(0, 1.0, note[0].upper() + note[1:], transform=ax.transAxes, color=MUTED, fontsize=9)
save(fig, "3_map_time_loss_change")

# 4 green times
lg = pd.concat([pd.read_csv(BASE / f"adaptive_seed{s}" / "signal_log.csv").assign(seed=s) for s in stable])
lg["bin"] = lg["start"] // 900
fix = {1: 20, 2: 33, 3: 19}
name = {1: "Phase 1: Buchserstrasse", 2: "Phase 2: Rohrerstrasse + Laurenzenvorstadt", 3: "Phase 3: Bahnhofstrasse"}
fig, axs = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
for a, p in zip(axs, (1, 2, 3)):
    g = lg[lg["phase"] == p].groupby("bin")["gruen_s"]; x = 6 + (g.mean().index + .5) / 4
    a.axhline(fix[p], color=COL["fixed"], lw=2, label=LAB["fixed"])
    a.fill_between(x, g.quantile(.1), g.quantile(.9), color=COL["adaptive"], alpha=.15, lw=0)
    a.plot(x, g.mean(), color=COL["adaptive"], lw=2, label=LAB["adaptive"] + ", mean and 10–90 % range")
    a.set(xticks=[6, 7, 8, 9], xticklabels=["06:00", "07:00", "08:00", "09:00"], ylim=(0, 40), xlim=(6, 9)); a.grid(axis="y", color=GRID); a.set_title(name[p], fontsize=10)
axs[0].set_ylabel("Green time [s]")
hd, lb = axs[0].get_legend_handles_labels(); fig.legend(hd, lb, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.12)); fig.tight_layout()
save(fig, "4_green_times")
print("Figures in", OUT, "| edges:", d.tail(6).round(2).to_dict(), "| total:", round(d.sum(), 1), "veh-h | base", round(loss("fixed").sum(), 1))
print(lg.groupby("phase")["gruen_s"].describe().round(1)); print(lg.query("3600<=start<7200").groupby("phase")["gruen_s"].mean().round(1).to_dict())
