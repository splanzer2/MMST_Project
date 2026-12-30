"""All report figures: python figures.py [name ...]. Reads results/*.csv, od_final.json and recorded trajectories ($MMST_RUNS/rec_*)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path[:0] = [HERE, os.path.join(ROOT, "tools"), os.path.join(ROOT, "simulation_models/network_source"), os.path.join(ROOT, "demand_model_data/od_matrix_estimation")]
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from scipy import stats
OUT = os.path.join(ROOT, "report/figures"); RES = os.path.join(HERE, "results"); RUNS = os.environ.get("MMST_RUNS", os.path.join(ROOT, "runs")); W = 6.3
from matplotlib import font_manager as _fm
FONT = "Arial" if any(f.name == "Arial" for f in _fm.fontManager.ttflist) else "Liberation Sans"     # metric-compatible substitute on Linux
plt.rcParams.update({"font.family": FONT, "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "axes.titlelocation": "left", "savefig.dpi": 300, "pdf.fonttype": 42, "axes.grid": False, "lines.linewidth": 1.5})
NAMES = {1: "Base", 2: "Max-pressure", 3: "Gais metering", 4: "Gais bypass", 5: "Webster fixed time", 6: "Retimed actuated", 7: "Self-organising", 8: "Gating", 9: "30 km/h centre", 10: "Route guidance", 11: "Max-pressure + simple metering", 12: "Max-pressure + bypass", 13: "Gais simple metering", 14: "Max-pressure incl. Gais", 15: "Max-pressure + ALINEA"}; SCREEN = range(1, 14)     # the figure of the report shows 1 to 13
COL = {1: "#4a4a4a", 2: "#0072B2", 3: "#D55E00", 4: "#E69F00", 12: "#009E73"}; MK = {1: "o", 2: "s", 3: "D", 4: "^", 12: "v"}; LS = {1: "-", 2: "--", 3: "-.", 4: ":", 12: "-"}
MAIN = (1, 2, 3); LONG = {1: "Scenario 1 (base)", 2: "Scenario 2 (max-pressure)", 3: "Scenario 3 (metering at Gais)"}      # the three scenarios of the report
def save(f, n): os.makedirs(OUT, exist_ok=True); f.savefig(os.path.join(OUT, n + ".pdf")); f.savefig(os.path.join(OUT, n + ".png")); plt.close(f); print(n)
def runs():
    d = pd.read_csv(RES + "/runs.csv"); d["k"] = d.scenario.str.extract(r"_(\d+)$")[0].astype(int); return d
def ci(x): x = np.asarray(x, float); return stats.t.ppf(.975, len(x)-1)*x.std(ddof=1)/len(x)**.5 if len(x) > 1 else np.nan

def fig_map():
    import sumolib; from pyproj import Transformer; from swisstopo import get; import estimate_od as E, signals
    G = Transformer.from_crs(4326, 3857, always_xy=True); L = Transformer.from_crs(2056, 3857, always_xy=True); net = sumolib.net.readNet(E.NETFILE, withPrograms=True); m = lambda p: G.transform(*net.convertXY2LonLat(*p[:2]))
    b = (8.0452, 47.3893, 8.0785, 47.4035); im, ext = get(*b, 16, "ch.swisstopo.pixelkarte-grau"); f, a = plt.subplots(figsize=(W, 4.05)); a.imshow(np.asarray(im)//2 + 127, extent=ext)
    for e in net.getEdges(): a.plot(*zip(*[m(p) for p in e.getShape()]), c="#1f4e79", lw=.6 + .5*e.getLaneNumber(), solid_capstyle="round")
    Z = E.zones(net); lab = dict(A1R=(-10, 60), MUE=(-25, 70), HBS=(-20, -70), BUC=(30, -60), BAH=(-10, -90), LAU=(-110, 40), TEN=(90, 0), ROH=(60, 40), NEU=(110, -20), IND=(20, -80))
    for z, d in Z.items():
        e = net.getEdge(d["inn"] or d["out"]); p = m(e.getShape()[0] if d["inn"] else e.getShape()[-1])
        if d["kind"] == "gate": a.plot(*p, "s", ms=6, mfc="#E69F00", mec="k", mew=.6, zorder=5); a.annotate(z, p, (p[0]+lab[z][0], p[1]+lab[z][1]), fontsize=7.5, weight="bold", ha="center", path_effects=[pe.withStroke(linewidth=2, foreground="w")], zorder=7)
        else: a.plot(*p, "o", ms=3, mfc="w", mec="#1f4e79", mew=.9, zorder=4)
    for k in signals.STAGES:
        t = signals.TLSID.get(k, k); ns = [n for n in net.getNodes() if n.getID() == t] or [n for n in net.getNodes() if n.getID() in ("IN", "IS")]; p = m(np.mean([n.getCoord()[:2] for n in ns], axis=0)); a.plot(*p, "P", ms=8, mfc="#CC3311", mec="w", mew=.7, zorder=6)
    S = {"1392": (2647983, 1249877), "3050": (2646184, 1249207), "3011": (2647671, 1249503), "1624": (2646754, 1249160), "1047": (2646004, 1249573), "1004": (2646449, 1249665), "1389": (2646082, 1248998)}
    for i, (k, v) in enumerate(S.items()): p = L.transform(*v); a.plot(*p, "^", ms=7, mfc="#009E73", mec="k", mew=.6, zorder=6); a.annotate(k, p, (6, 5), textcoords="offset points", fontsize=7, color="#005c43", path_effects=[pe.withStroke(linewidth=2, foreground="w")], zorder=7)
    for t, lo, la, dx, dy in (("Kreuzplatz", 8.0551, 47.3931, 120, 190), ("Roundabout Gais", 8.0572, 47.3919, 130, 250), ("Rohr interchange", 8.0693, 47.3982, -330, 130)): p = G.transform(lo, la); a.annotate(t, p, (p[0]+dx, p[1]+dy), fontsize=8, ha="center", arrowprops=dict(arrowstyle="-", lw=.8), bbox=dict(fc="w", ec="k", lw=.5, pad=1.5), zorder=8)
    x0, y0 = G.transform(*b[:2]); x1, y1 = G.transform(*b[2:]); a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_xticks([]); a.set_yticks([]); [s.set_visible(True) for s in a.spines.values()]
    k = 1/np.cos(np.radians(47.396)); a.plot([x1-620*k*1.0, x1-120*k], [y0+90]*2, "k-", lw=2.5); a.text(x1-370*k, y0+125, "500 m", ha="center", fontsize=8, path_effects=[pe.withStroke(linewidth=2, foreground="w")])
    from matplotlib.lines import Line2D as Q; h = [Q([], [], marker="s", ls="", mfc="#E69F00", mec="k", label="Gate"), Q([], [], marker="o", ls="", mfc="w", mec="#1f4e79", ms=4, label="Neighbourhood access"), Q([], [], marker="^", ls="", mfc="#009E73", mec="k", label="Count station"), Q([], [], marker="P", ls="", mfc="#CC3311", mec="w", ms=8, label="Signal controller")]
    f.legend(handles=h, loc="lower center", ncols=4, handletextpad=.3, columnspacing=1.4); f.subplots_adjust(0.005, .075, .995, .995); save(f, "fig_map")

def fig_gais():
    """detail of scenario 3: metering signals and control detectors at the roundabout Gais"""
    import sumolib; from swisstopo import get, merc; from build_all import ALINEA_LOOPS
    net = sumolib.net.readNet(f"{ROOT}/simulation_models/scenario_3_model/Network.net.xml", withPrograms=True); m = lambda p: merc(*net.convertXY2LonLat(*p[:2])); b = (8.0536, 47.3905, 8.0615, 47.3927); im, ext = get(*b, 18); f, a = plt.subplots(figsize=(W, 2.6)); a.imshow(np.asarray(im)//2 + 127, extent=ext)
    for e in net.getEdges():
        if e.allows("passenger"): a.plot(*zip(*[m(p) for p in e.getShape()]), c="#1f4e79", lw=1.6, solid_capstyle="round", alpha=.75)
    halo = [pe.withStroke(linewidth=2.5, foreground="w")]
    for i, l, pos in ALINEA_LOOPS:
        L = net.getLane(l); q = sumolib.geomhelper.positionAtShapeOffset(L.getShape(), pos if pos >= 0 else L.getLength() + pos); p = m(q); a.plot(*p, "D", ms=8, mfc="#009E73", mec="w", mew=1, zorder=6); print(i, l, pos, L.getLength())
        t, dx, dy = {"al_ind": ("Detector 1: queue on\nIndustriestrasse", 75, -45), "al_hbs": ("Detector 2:\nqueue override", 30, -62), "al_buc": ("Detector 3:\nqueue override", -20, 62)}[i]; a.annotate(t, p, (p[0]+dx, p[1]+dy), fontsize=8, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=.8), bbox=dict(fc="w", ec="k", lw=.5, pad=1.5), zorder=8)
    for t, n, dx, dy in (("2215465379", "Signal Hintere\nBahnhofstrasse", 40, -60), ("8440238672", "Signal\nBuchserstrasse", 25, -65)):
        p = m(net.getNode(t).getCoord()); a.plot(*p, "P", ms=11, mfc="#CC3311", mec="w", mew=1, zorder=7); a.annotate(n, p, (p[0]+dx, p[1]+dy), fontsize=8, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=.8), bbox=dict(fc="w", ec="k", lw=.5, pad=1.5), zorder=8)
    x0, y0 = merc(*b[:2]); x1, y1 = merc(*b[2:]); a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_xticks([]); a.set_yticks([]); [s.set_visible(True) for s in a.spines.values()]
    k = 1/np.cos(np.radians(47.39)); a.plot([x0+15*k, x0+65*k], [y0+12]*2, "k-", lw=2.5); a.text(x0+40*k, y0+17, "50 m", ha="center", fontsize=8, path_effects=halo); f.subplots_adjust(.005, .005, .995, .995); save(f, "fig_gais")

def fig_calibration():
    import metrics as M; d = pd.concat([M.detector_counts(f"{RUNS}/scenario_1/seed{s}").assign(seed=s) for s in range(1, 11)]); g = d.groupby(["station", "direction", "hour"])[["counted", "simulated"]].mean().reset_index(); R = runs(); b = R[(R.k == 1) & (R.scale == 1)]
    f, a = plt.subplots(1, 2, figsize=(W, 2.75), gridspec_kw=dict(width_ratios=(1, 1.25))); x = np.linspace(80, 1700, 200)
    up = [max(v for v in np.linspace(c, 3*c+200, 4000) if M.geh(v, c) <= 5) for c in x]; lo = [min(v for v in np.linspace(1, c, 4000) if M.geh(v, c) <= 5) for c in x]; a[0].fill_between(x, lo, up, color="#d9d9d9", lw=0, label="GEH < 5"); a[0].plot(x, x, c="#777", lw=.8)
    for h, mk, c in (("06", "^", "#56B4E9"), ("07", "o", "#0072B2"), ("08", "s", "#E69F00")): q = g[g.hour == h]; a[0].plot(q.counted, q.simulated, mk, ms=4.5, mfc=c, mec="k", mew=.4, label=f"{h}:00–{int(h)+1:02d}:00")
    a[0].set(xlabel="Counted [veh/h]", ylabel="Simulated, mean of 10 seeds [veh/h]", xlim=(50, 1750), ylim=(50, 1750)); a[0].legend(loc="upper left", handletextpad=.3, borderaxespad=0); a[0].set_title("a   Hourly volumes, 13 directions")
    ks = list(M.TOMTOM); y = np.arange(len(ks))[::-1]
    a[1].barh(y+.2, [M.TOMTOM[k][2]/60 for k in ks], .36, color="#bdbdbd", ec="k", lw=.5, label="TomTom typical 07:30"); s = [b["tt_"+k]/60 for k in ks]; a[1].barh(y-.2, [v.mean() for v in s], .36, color="#0072B2", ec="k", lw=.5, xerr=[ci(v) for v in s], error_kw=dict(lw=1, capsize=2), label="Simulated 07–08 (95 % CI)")
    a[1].plot([M.TOMTOM[k][3]/60 for k in ks], y+.2, "|", c="k", ms=9, mew=1.5, label="TomTom free flow"); a[1].set_yticks(y, [k.replace(">", " → ") for k in ks]); a[1].set_xlabel("Travel time [min]"); a[1].set_xlim(0, 6); a[1].set_title("b   Travel times on six relations"); a[1].legend(loc="upper center", bbox_to_anchor=(.5, -.2), ncols=2, columnspacing=1, handletextpad=.4)
    f.tight_layout(w_pad=1.5, pad=.3); save(f, "fig_calibration")

def fig_screening():
    d = runs(); f, a = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True); base = {s: d[(d.k == 1) & (d.scale == s) & (d.seed <= 3)].delay.mean() for s in (1.0, 1.1)}
    o = [1] + sorted([k for k in SCREEN if k != 1], key=lambda k: d[(d.k == k) & (d.scale == 1.1) & (d.seed <= 3)].delay.mean()); y = {k: len(o)-1-i for i, k in enumerate(o)}; XM = {1.0: 100, 1.1: 220}
    for ax, s, t in zip(a, (1.0, 1.1), ("a   Demand of today (100 %)", "b   Demand +10 %")):
        ax.axvline(base[s], c="#777", lw=.8, ls=":")
        for k in o:
            v = d[(d.k == k) & (d.scale == s) & (d.seed <= 3)].delay; c = COL.get(k, "#8a8a8a"); mx = XM[s]
            ax.plot(np.minimum(v, mx*.97), [y[k]]*len(v), "o", ms=3, mfc="none", mec=c, mew=.8); ax.plot(min(v.mean(), mx*.97), y[k], "D" if k in COL else "o", ms=6, c=c)
            if v.mean() > mx*.97: ax.text(mx*.94, y[k], f"{v.mean():.0f} s →", ha="right", va="center", fontsize=8)
        ax.set_xlim(0, XM[s]); ax.set_title(t); ax.set_xlabel("Mean delay [s/veh]"); ax.grid(axis="y", lw=.3, c="#ccc"); ax.set_axisbelow(True)
    a[0].set_yticks(list(y.values()), [f"{NAMES[k]} ({k})" for k in o]); f.tight_layout(); save(f, "fig_screening")

def fig_sensitivity():
    d = runs(); f, a = plt.subplots(1, 2, figsize=(W, 2.7))
    for k in MAIN:
        q = d[d.k == k].groupby("scale"); x = 100*q.delay.mean().index; m = q.delay.mean(); e = q.delay.apply(ci).where(q.delay.size() > 3); z = d[(d.k == k) & (d.scale == 1.2)]; a[0].plot([120 + {1: -.9, 2: 0, 3: .9}[k]]*len(z), z.delay, MK[k], ms=3.5, mfc="none", mec=COL[k], mew=.8); a[0].errorbar(x + {1: -.5, 2: 0, 3: .5}[k], m, e, c=COL[k], marker=MK[k], ls=LS[k], ms=4.5, capsize=2, label=LONG[k])
        t = q.p95_peak.mean()/60; a[1].plot(x, t, c=COL[k], marker=MK[k], ls=LS[k], ms=4.5, label=NAMES[k])
    for ax, yl, t in zip(a, ("Mean delay [s/veh], log scale", "95th perc. of delay [min], log"), ("a   Mean delay, 06–09 h", "b   Worst 5 % of the trips, 07–08 h")): ax.set_yscale("log"); ax.set_xlabel("Demand [% of the counts]"); ax.set_ylabel(yl); ax.set_title(t); ax.set_xticks([80, 90, 100, 110, 120]); ax.grid(axis="y", lw=.3, c="#ccc", which="both")
    a[0].set_ylim(35, 1700); a[0].set_yticks([50, 100, 200, 500, 1000], ["50", "100", "200", "500", "1000"]); a[1].set_yticks([1, 2, 5, 10, 20, 50, 100], ["1", "2", "5", "10", "20", "50", "100"]); [x.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()) for x in a]
    h, l = a[0].get_legend_handles_labels(); f.legend(h, l, loc="lower center", ncols=3, columnspacing=1.4); f.tight_layout(rect=(0, .07, 1, 1)); save(f, "fig_sensitivity")

AXIS = ["-1382590060", "1382590061"]
def corridor(net, bypass=False):
    """Industriestrasse corridor: Nordring roundabout > Gais > Kreuzplatz, distance along the path per edge"""
    import estimate_od as E
    g = E.Graph(net); p = g.sp("342552525", "30240290"); return p
def rec_axis(k, scale):
    import sumolib, record; o = f"{RUNS}/rec_{k}_{scale:.2f}"; z = np.load(o + "/fcd.npz"); net = sumolib.net.readNet(f"{ROOT}/simulation_models/scenario_{k}_model/Network.net.xml", withInternal=True); p = corridor(net); off, x = {}, 0.0
    for i, e in enumerate(p):
        off[e] = x; x += net.getEdge(e).getLength()
        if i + 1 < len(p):
            c = [c for c in net.getEdge(e).getOutgoing()[net.getEdge(p[i+1])]]; v = c[0].getViaLaneID()
            if v: off[v.rsplit("_", 1)[0]] = x; x += net.getLane(v).getLength()
    D = z["data"]; L = [str(s).rsplit("_", 1)[0] for s in z["lid"]]; ox = np.array([off.get(e, np.nan) for e in L]); s = ox[D[:, 7].astype(int)] + D[:, 8]; ok = np.isfinite(s); marks = {"Roundabout\nNordring": off["342552525"] + net.getEdge("342552525").getLength(), "Roundabout\nGais": off["1288179076"] + net.getEdge("1288179076").getLength(), "Kreuzplatz": off["165784446"] + net.getEdge("165784446").getLength()}; return D[ok], s[ok], x, marks, z["t0"] if "t0" in z else 25200
def fig_spacetime(scale=1.1, ks=MAIN):
    f, a = plt.subplots(2, len(ks), figsize=(W, 3.9), gridspec_kw=dict(height_ratios=(1, 1), hspace=.34, wspace=.12), sharex="row", sharey=True)
    for j, k in enumerate(ks):
        D, s, X, mk, _ = rec_axis(k, scale); t = D[:, 0]; tb = np.arange(25200, 28801, 30); xb = np.arange(0, X+20, 20); n, _, _ = np.histogram2d(s, t, (xb, tb)); v, _, _ = np.histogram2d(s, t, (xb, tb), weights=D[:, 5]); q = np.ma.masked_less(n, 1); h = a[0, j].pcolormesh((tb-21600)/3600+6, xb, v/q*3.6, cmap="viridis", vmin=0, vmax=50, rasterized=True)
        a[0, j].set_title(f"{'abc'[j]}   Scenario {k}: speed"); a[0, j].set_xticks([7, 7.25, 7.5, 7.75, 8], ["7:00", "", "7:30", "", ""]); w = (t >= 27000) & (t < 27600)
        for i in np.unique(D[w, 1]):
            r = w & (D[:, 1] == i); tt, ss, vv = t[r], s[r], D[r, 5]; br = np.where((np.diff(ss) < -30) | (np.diff(tt) > 2))[0] + 1
            for u in np.split(np.arange(len(tt)), br):
                if len(u) > 3: a[1, j].plot((tt[u]-27000)/60, ss[u], c="#1f4e79", lw=.45, rasterized=True)
        a[1, j].set_title(f"{'def'[j]}   Scenario {k}: trajectories"); a[1, j].set_xlabel("Minutes after 07:30"); a[1, j].set_xlim(0, 10); a[1, j].set_xticks([0, 2.5, 5, 7.5, 10], ["0", "", "5", "", ""])
        for ax in a[:, j]: [ax.axhline(y, c="#CC3311", lw=.7, ls="--") for y in mk.values()]
    for i in (0, 1): a[i, 0].set_yticks(list(mk.values()), list(mk)); a[i, 0].set_ylim(0, X)
    f.subplots_adjust(.125, .1, .885, .94); b = a[0, -1].get_position(); c = f.colorbar(h, cax=f.add_axes([.905, b.y0, .014, b.height])); c.set_label("Speed [km/h]"); save(f, "fig_spacetime")

def fig_comparison():
    """six indicators, three scenarios, two demand levels: mean of ten seeds with 95 % confidence interval"""
    d = runs(); q = pd.read_csv(RES + "/comparison_queue.csv"); q = q[(q.place == "gais") & (q.t >= 21600) & (q.t < 32400)].groupby(["k", "scale", "seed"]).standing.max().reset_index()
    d["p95min"] = d.p95_peak/60; d["co2t"] = d.co2/1000; d = d.merge(q, on=["k", "scale", "seed"], how="left"); f, a = plt.subplots(2, 3, figsize=(W, 3.7)); X = {1.0: 0, 1.1: 1}
    for ax, (c, t, u, n) in zip(a.flat, (("delay", "Mean delay", "s per vehicle", 1), ("p95min", "95th percentile of delay, 07–08 h", "min", 1), ("standing", "Longest queue before Gais", "standing vehicles", 0), ("speed", "Mean speed", "km/h", 1), ("stops", "Stops", "per vehicle", 2), ("co2t", "CO$_2$, 06–09 h", "t", 2))):
        top = 0
        for s, x in X.items():
            for k in MAIN:
                v = d[(d.k == k) & (d.scale == s) & (d.seed <= 10)][c]; e = ci(v); p = x + (k-2)*.27; ax.bar(p, v.mean(), .24, color=COL[k], label=LONG[k] if s == 1 else None); ax.errorbar(p, v.mean(), e, c="k", lw=.9, capsize=2); ax.text(p, v.mean() + e, f"{v.mean():.{n}f}", ha="center", va="bottom", fontsize=7); top = max(top, v.mean() + e)
        ax.set_ylim(0, top*1.16); ax.set_xticks(list(X.values()), ["Today", "Demand +10 %"]); ax.set_title("abcdef"[list(a.flat).index(ax)] + "   " + t, fontsize=8); ax.set_ylabel(u, fontsize=8); ax.tick_params(axis="x", length=0)
    h, l = a[0, 0].get_legend_handles_labels(); f.legend(h, l, loc="lower center", ncols=3, columnspacing=1.4, handlelength=1); f.tight_layout(rect=(0, .06, 1, 1), w_pad=1, h_pad=1); save(f, "fig_comparison")

ENTRY = {"A1R": "Aaretalstr. A1R", "MUE": "Mühlemattstr.", "HBS": "Hintere Bahnhofstr.", "BUC": "Buchserstr.", "BAH": "Bahnhofstr. west", "LAU": "Laurenzenvorst.", "TEN": "Tellistr. north", "ROH": "Hauptstr. Rohr", "NEU": "Neubuchsstr. south", "IND": "Industriestr. south", "Neighbourhoods": "Neighbourhoods"}
def fig_profile(scale=1.1):
    """who gains and when: delay by departure time, and change of the mean peak hour delay per entry (paired over ten seeds)"""
    p = pd.read_csv(RES + "/comparison_profile.csv"); p = p[p.scale == scale]; o = pd.read_csv(RES + "/comparison_origin.csv"); o = o[o.scale == scale]; f, a = plt.subplots(1, 2, figsize=(W, 3.0), gridspec_kw=dict(width_ratios=(1, 1.05)))
    for k in MAIN:
        g = p[p.k == k].groupby("t")["mean"]; x = g.mean().index/3600 + .125; m, e = g.mean(), g.apply(ci); a[0].fill_between(x, m-e, m+e, color=COL[k], alpha=.15, lw=0); a[0].plot(x, m, c=COL[k], ls=LS[k], marker=MK[k], ms=3.5, label=LONG[k])
    a[0].set(xlabel="Planned departure [h]", ylabel="Mean delay [s per vehicle]", xticks=range(6, 10), ylim=(0, None)); a[0].set_title("a   Delay over the morning")
    P = o.pivot_table(index=["group", "seed"], columns="k", values="mean"); B = P[1].groupby("group").mean(); D = {k: (P[k]-P[1]).groupby("group") for k in (2, 3)}; G = list(D[3].mean().sort_values(ascending=False).index)
    for i, g in enumerate(G):
        for k, y in ((2, .17), (3, -.17)): v = D[k].get_group(g); a[1].errorbar(v.mean(), i + y, xerr=ci(v), fmt=MK[k], c=COL[k], ms=4.5, capsize=2, lw=1)
    a[1].axvline(0, c="#777", lw=.8); a[1].set_yticks(range(len(G)), [f"{ENTRY[g]} ({B[g]:.0f} s)" for g in G], fontsize=7.5); a[1].set_xlabel("Change of delay against scenario 1 [s]"); a[1].set_title("b   Change per entry, 07–08 h"); a[1].grid(axis="x", lw=.3, c="#ccc"); a[1].set_axisbelow(True)
    h, l = a[0].get_legend_handles_labels(); f.legend(h, l, loc="lower center", ncols=3, columnspacing=1.4); f.tight_layout(rect=(0, .07, 1, 1), w_pad=1); save(f, "fig_profile")

def fig_control(scale=1.1, seed=1):
    """what the metering does: measured occupancy and green time of one run, and the queues it moves (mean of ten seeds)"""
    d = pd.read_csv(f"{RUNS}/scenario_3_x{scale:.2f}/seed{seed}/control.csv"); d = d[(d.time >= 21600) & (d.time < 32400)]; h = d.time/3600; f = plt.figure(figsize=(W, 3.1)); g = f.add_gridspec(2, 2, width_ratios=(1.15, 1), hspace=.5, wspace=.3); a, b, c = f.add_subplot(g[0, 0]), f.add_subplot(g[1, 0]), f.add_subplot(g[:, 1])
    a.plot(h, d.occupancy, c="#009E73", lw=.9); a.axhline(20, c="k", lw=.8, ls="--"); a.text(9.02, 20, "target", va="center", fontsize=7.5); a.set(ylabel="Occupancy [%]", ylim=(0, 100), xlim=(6, 9), xticks=range(6, 10)); a.set_title("a   Detector 1, Industriestrasse")
    b.step(h, d[["green_hbs", "green_buc"]].mean(axis=1), where="post", c=COL[3], lw=.9); b.set(ylabel="Green per 30 s [s]", ylim=(0, 32), xlim=(6, 9), xticks=range(6, 10), xlabel="Time of day [h]"); b.set_title("b   Green time, mean of both signals")
    q = pd.read_csv(RES + "/comparison_queue.csv"); q = q[(q.scale == scale) & (q.t >= 21600) & (q.t < 32400)]
    for k in MAIN:
        for p, l in (("gais", "-"), ("metered", ":")): r = q[(q.k == k) & (q.place == p)].groupby("t").standing.mean(); c.plot(r.index/3600 + .125, r, c=COL[k], ls=l, marker=MK[k], ms=3.2)
    from matplotlib.lines import Line2D as L; c.legend(handles=[L([], [], c=COL[k], marker=MK[k], ls="", ms=4, label=f"Scenario {k}") for k in MAIN] + [L([], [], c="k", ls="-", label="Industriestrasse"), L([], [], c="k", ls=":", label="two metered entries")], loc="upper left", fontsize=7.5); c.set(xlabel="Time of day [h]", ylabel="Standing vehicles", xticks=range(6, 10), ylim=(0, None)); c.set_title("c   Queues at Gais, ten seeds")
    f.subplots_adjust(.085, .13, .985, .93); save(f, "fig_control")

def mfd(tag, seeds):
    from lxml import etree; import sumolib; out = []
    for s in seeds:
        for _, i in etree.iterparse(f"{RUNS}/{tag}/seed{s}/edgedata.xml", tag="interval"):
            t = float(i.get("begin")); T = sum(float(e.get("sampledSeconds") or 0) for e in i); D = sum(float(e.get("sampledSeconds") or 0)*float(e.get("speed") or 0) for e in i); out.append((s, t, T/900, D/900*3.6)); i.clear()
    return pd.DataFrame(out, columns="seed t n prod".split())
def fig_mfd():
    f, a = plt.subplots(1, 2, figsize=(W, 2.75))
    for k in MAIN:
        P = pd.concat([mfd(f"scenario_{k}{'' if x == 1 else f'_x{x:.2f}'}", range(1, 4)).assign(x=x) for x in (.8, 1.0, 1.1, 1.2) if glob.glob(f"{RUNS}/scenario_{k}{'' if x == 1 else f'_x{x:.2f}'}/seed3/kpi.json")]); P = P[(P.t >= 21600) & (P.t < 32400)]; a[0].plot(P.n, P["prod"]/1000, MK[k], ms=3, mfc="none", mec=COL[k], mew=.8, label=NAMES[k])
    a[0].set(xlabel="Vehicles in the network", ylabel="Production [1000 veh-km/h]"); a[0].set_title("a   MFD, 15 min, demand 80–120 %"); h, l = a[0].get_legend_handles_labels(); f.legend(h, l, loc="lower center", ncols=4, handletextpad=.1, columnspacing=1.4); from lxml import etree
    for k in MAIN:
        Q = []
        for s in range(1, 6):
            x = np.zeros(15)
            for _, i in etree.iterparse(f"{RUNS}/scenario_{k}_x1.10/seed{s}/edgedata.xml", tag="interval"):
                j = int((float(i.get("begin"))-20700)//900); x[min(j, 14)] += sum(float(e.get("waitingTime") or 0) for e in i if e.get("id") in ("1288179076", "377115015", "342552525"))/900; i.clear()
            Q.append(x)
        Q = np.array(Q); t = 5.75 + .125 + np.arange(15)*.25; a[1].plot(t, Q.mean(0), c=COL[k], ls=LS[k], marker=MK[k], ms=3.5, label=NAMES[k])
    a[1].set(xlabel="Time of day [h]", ylabel="Standing vehicles", xticks=range(6, 10)); a[1].set_title("b   Queue Industriestrasse / Nordring, +10 %"); f.tight_layout(w_pad=1.5, rect=(0, .07, 1, 1)); save(f, "fig_mfd")

def fig_traveltime(scale=1.1):
    import metrics as M; f, a = plt.subplots(figsize=(W, 2.6)); rel = {"IND/NEU/A1R > MUE": None}; O = {"HBS → A1R": ("HBS", "27527860"), "BUC → MUE": ("BUC", "337468647"), "MUE → A1R": ("MUE", "27527860"), "A1R → MUE": ("A1R", "337468647"), "NEU → MUE": ("NEU", "337468647")}
    for j, k in enumerate(MAIN):
        T = pd.concat([M.trips(f"{RUNS}/scenario_{k}{'' if scale == 1 else f'_x{scale:.2f}'}/seed{s}") for s in range(1, 11)]); T = T[(T.planned >= 25200) & (T.planned < 28800) & (T.arrival > 0)]
        for i, (n, (o, d)) in enumerate(O.items()):
            v = (T[(T.origin == o) & (T.arrEdge == d)].duration + T[(T.origin == o) & (T.arrEdge == d)].departDelay)/60; q = np.percentile(v, [5, 25, 50, 75, 95]); x = i + (j-1.5)*.19; a.plot([x, x], [q[0], q[4]], c=COL[k], lw=1); a.bar(x, q[3]-q[1], .15, q[1], color=COL[k], alpha=.45, ec=COL[k]); a.plot(x, q[2], MK[k], ms=4.5, c=COL[k], mec="w", mew=.5, label=NAMES[k] if i == 0 else None)
    a.set_xticks(range(len(O)), list(O)); a.set_ylabel("Travel time [min]"); a.set_ylim(0); a.legend(ncols=4, loc="lower center", bbox_to_anchor=(.5, 1), handletextpad=.1, columnspacing=1.2); f.tight_layout(); save(f, "fig_traveltime")
if __name__ == "__main__":
    for n in (sys.argv[1:] or ["map", "gais", "calibration", "comparison", "profile", "control", "spacetime", "sensitivity", "screening", "mfd", "traveltime"]): globals()["fig_" + n]()
