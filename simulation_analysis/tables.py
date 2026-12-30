"""Statistics over seeds: scenario table with 95 % confidence intervals and paired tests, seed convergence, sensitivity table. Output: results/*.csv and docs/*.md"""
import os, numpy as np, pandas as pd
from scipy import stats
from figures import runs, ci, NAMES, RES, ROOT
d = runs(); K = dict(delay="Mean delay [s]", delay_peak="Delay 07-08 [s]", p95_peak="95th pct. 07-08 [s]", tt="Travel time [s]", stops="Stops", speed="Speed [km/h]", co2="CO2 [t]", teleports="Teleports")
d["co2"] = d.co2/1000
def table(s, seeds, ks):
    R = []; q = d[(d.scale == s) & (d.seed <= seeds)]; b = q[q.k == 1].set_index("seed")
    for k in ks:
        x = q[q.k == k].set_index("seed"); r = dict(k=k, name=NAMES[k], n=len(x))
        for c in K: r[c] = x[c].mean(); r[c + "_ci"] = ci(x[c])
        df = (x.delay - b.delay).dropna(); r["diff"] = df.mean()/b.delay.mean()*100; r["diff_abs"] = df.mean(); r["diff_ci"] = ci(df); r["p"] = stats.ttest_1samp(df, 0).pvalue if k != 1 and len(df) > 1 else np.nan; R.append(r)
    return pd.DataFrame(R)
def md(t, cols): return "| " + " | ".join(cols.values()) + " |\n|" + "---|"*len(cols) + "\n" + "\n".join("| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in t.iterrows()) + "\n"
def fmt(t):
    o = pd.DataFrame(dict(k=t.k, name=t.name)) if False else t[["k", "name", "n"]].copy()
    for c, p in (("delay", 1), ("delay_peak", 1), ("p95_peak", 0), ("stops", 2), ("speed", 1), ("co2", 2), ("teleports", 1)): o[c] = [f"{a:.{p}f}" + ("" if c == "teleports" or np.isnan(e) else f" ± {e:.{p}f}") for a, e in zip(t[c], t[c + "_ci"])]
    o["diff"] = ["" if k == 1 else f"{v:+.1f} %" for k, v in zip(t.k, t["diff"])]; o["p"] = ["" if np.isnan(v) else ("< 0.001" if v < .001 else f"{v:.3f}") for v in t.p]; return o
C = dict(k="No.", name="Scenario", n="Seeds", delay="Mean delay [s/veh]", diff="vs. base", p="p (paired t)", delay_peak="Delay 07-08 [s/veh]", p95_peak="95th percentile 07-08 [s]", stops="Stops/veh", speed="Speed [km/h]", co2="CO2 06-09 [t]", teleports="Teleports")
if __name__ == "__main__":
    A, B = table(1.0, 3, range(1, 16)), table(1.1, 3, range(1, 16)); F = {s: table(s, 10, (1, 2, 3, 4, 12, 14)) for s in (.8, .9, 1.0, 1.1, 1.2)}
    A.to_csv(RES + "/screening_100.csv", index=False); B.to_csv(RES + "/screening_110.csv", index=False); pd.concat([t.assign(scale=s) for s, t in F.items()]).to_csv(RES + "/finalists.csv", index=False)
    b = d[(d.k == 1) & (d.scale == 1)].sort_values("seed").delay.values; conv = pd.DataFrame([dict(n=n, mean=b[:n].mean(), halfwidth=ci(b[:n]), relative=ci(b[:n])/b[:n].mean()) for n in range(2, len(b)+1)]); conv.to_csv(RES + "/seed_convergence.csv", index=False)
    open(os.path.join(ROOT, "docs/scenario_screening.md"), "w").write("# Scenario screening\n\nThe three scenarios of the report (1 to 3) and twelve further variants (4 to 15, `simulation_models/variants/`), three seeds each. Variant 13 is the simple on/off metering that scenario 3 replaced. Delay = time loss + waiting time before entry, all trips planned to depart 06:00 to 09:00. Values with 95 % confidence interval (t distribution); p from a paired t-test over common seeds.\n\n## Demand of today\n\n" + md(fmt(A), C) + "\n## Demand +10 %\n\n" + md(fmt(B), C) + "\nScenarios 1 to 3 and the variants 4, 12 and 14 were simulated with ten seeds, see `sensitivity.md`.\n\n" + open(os.path.join(ROOT, "docs/_tuning.md")).read())
    open(os.path.join(ROOT, "docs/sensitivity.md"), "w").write("# Main scenarios with ten seeds and demand sensitivity\n\n" + "\n".join(f"## Demand {100*s:.0f} %\n\n" + md(fmt(t), C) for s, t in F.items()) + "\n## Number of seeds\n\nHalf width of the 95 % confidence interval of the mean base delay:\n\n" + md(conv.round(3).astype(str), dict(n="Seeds", mean="Mean [s]", halfwidth="Half width [s]", relative="Relative")) + ("\n" + open(os.path.join(ROOT, "docs/_assumptions.md")).read() if os.path.exists(os.path.join(ROOT, "docs/_assumptions.md")) else ""))
    print(fmt(A).to_string()); print(fmt(B).to_string()); [print(s, "\n", fmt(t).to_string()) for s, t in F.items()]; print(conv.round(3).to_string())
