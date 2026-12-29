"""Figure zur Sensitivitaet. Vorher: calibrate.py satflow, run, eval. Output: sensitivity.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

H = Path(__file__).resolve().parent
T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}
d = pd.read_csv(H / "results_summary.csv").merge(pd.read_csv(H / "results_satflow.csv"), on="set")
order = ["ref", "tau0.8", "tau1.1", "tau1.2", "sigma0.2", "sigma0.8", "minGap2.0", "minGap3.0"]
d = d.set_index("set").loc[order]
label = {"ref": "Base (tau 1.0, sigma 0.5, minGap 2.5)"} | {k: k.replace("tau", "tau ").replace("sigma", "sigma ").replace("Gap", "Gap ") for k in order[1:]}
INK, MUTED, GRID, BLUE = "#191919", "#666666", "#e4e4e4", "#257de0"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "text.color": INK, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.axisbelow": True})
y = range(len(d))
fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True, gridspec_kw={"wspace": .12})
a.axvspan(1900, 2000, color="#d9d9d9", lw=0); a.text(1950, -.75, "HCM 1900 – HBS 2000", ha="center", fontsize=8.5, color=MUTED)
a.scatter(d.satflow_veh_h, y, s=70, color=BLUE)
for i, v in enumerate(d.satflow_veh_h): a.text(v + 25, i, f"{v:.0f}", va="center", fontsize=9)
a.set(xlabel="Saturation flow [cars/h per lane]", yticks=list(y), yticklabels=[label[k] for k in d.index], xlim=(1750, 2480), ylim=(len(d) - .4, -1.1)); a.set_title("Discharge at a signal", pad=10)
b.barh(list(y), d.gridlock, height=.55, color=BLUE)
for i, v in enumerate(d.gridlock): b.text(v + .15, i, f"{v}", va="center", fontsize=9)
b.set(xlabel=f"Runs with gridlock (of {int(d.runs.iloc[0])})", xlim=(0, 10.5)); b.set_title("Stability of the base", pad=10)
for i, (k, r) in enumerate(d.iterrows()):
    if k == "ref": continue
    if r.n_pairs >= 3:
        e = T95[int(r.n_pairs)] * r.diff_sd / r.n_pairs ** .5
        c.plot([r["diff"] - e, r["diff"] + e], [i, i], color="#b9cfe9", lw=4, solid_capstyle="round"); c.scatter(r["diff"], i, s=60, color=BLUE, zorder=3)
    c.text(1.02, i, f"n = {int(r.n_pairs)}", transform=c.get_yaxis_transform(), va="center", fontsize=8.5, color=MUTED)
c.axvline(0, color=MUTED, lw=1); c.set(xlabel="Change in time loss per trip vs. base [s], 95 % interval"); c.set_title("Time loss, stable seed pairs", pad=10)
for x in (a, b, c): x.grid(axis="x", color=GRID); x.tick_params(length=0)
fig.savefig(H / "sensitivity.png", dpi=200, bbox_inches="tight", facecolor="white")
