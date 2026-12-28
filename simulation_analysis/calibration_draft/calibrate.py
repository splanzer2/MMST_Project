"""Kalibrierung / Sensitivitaet des Fahrverhaltens auf der Basis. Die Basis selbst wird nicht veraendert.

    python calibrate.py satflow            Saettigungsfluss je Parametersatz (eine Spur, ein Lichtsignal)
    python calibrate.py run [--jobs 5]     Basis mit jedem Parametersatz, Seeds 11 bis 20 (fertige Laeufe werden uebersprungen)
    python calibrate.py eval               Tabelle: Gridlock, GEH, Zeitverlust
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import draft_utils as du  # noqa: E402
import sumo_utils as su  # noqa: E402

OUT = su.ROOT / "simulation_output" / "calibration_draft"
REF = {"tau": 1.0, "sigma": 0.5, "minGap": 2.5}
SETS = {"ref": {}, "tau0.8": {"tau": 0.8}, "tau1.1": {"tau": 1.1}, "tau1.2": {"tau": 1.2}, "sigma0.2": {"sigma": 0.2}, "sigma0.8": {"sigma": 0.8},
        "minGap2.0": {"minGap": 2.0}, "minGap3.0": {"minGap": 3.0}}
SEEDS = range(11, 21)


def demand_file(name):
    """Kopie der Basis-Nachfrage, nur mit geaenderten vType-Attributen (PW und Lastwagen)."""
    f = OUT / "demand" / f"{name}.xml"
    f.parent.mkdir(parents=True, exist_ok=True)
    text = (du.MODEL / "Demand.xml").read_text()
    for k, v in SETS[name].items():
        text, n = re.subn(rf'(<vType [^>]*\b{k}=")[^"]+', rf"\g<1>{v}", text)
        assert n == 2, (name, k, n)
    f.write_text(text)
    return f


def one(job):
    name, seed = job
    out = OUT / "runs" / f"{name}_seed{seed}"
    log = out / "sumo.log"
    if log.exists() and "Simulation ended" in log.read_text(errors="ignore"):
        return
    out.mkdir(parents=True, exist_ok=True)
    (out / "m.add.xml").write_text('<additional><edgeData id="edges" file="edgedata.xml" period="900" excludeEmpty="true"/></additional>')
    subprocess.run(["sumo", "-c", du.MODEL / "Configuration.sumocfg", "--route-files", OUT / "demand" / f"{name}.xml", "--seed", str(seed),
                    "--additional-files", out / "m.add.xml", "--tripinfo-output", out / "tripinfo.xml", "--tripinfo-output.write-unfinished", "true",
                    "--summary-output", out / "summary.xml", "--log", log], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run(jobs):
    for n in SETS:
        demand_file(n)
    with ThreadPoolExecutor(jobs) as ex:           # Seeds aussen: jeder Seed ist fuer alle Saetze vergleichbar
        list(ex.map(one, [(n, s) for s in SEEDS for n in SETS]))


def evaluate():
    rows = []
    for n in SETS:
        for s in SEEDS:
            o = OUT / "runs" / f"{n}_seed{s}"
            st, _ = du.stats(o)
            t = su.read_tripinfo(o)
            pk = t[t["finished"] & t["depart"].between(3600, 7200, inclusive="left")]
            log = (o / "sumo.log").read_text(errors="ignore")
            rows.append({"set": n, "seed": s, "teleports": st["teleports"], "waiting": st["waiting_to_enter"], "timeloss": st["mean_timeloss_s"],
                         "timeloss_peak": pk["timeLoss"].mean(), "geh_ok": (du.compare_counts(o)["geh"] < 5).sum(), "collisions": log.count("collision")})
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "results_runs.csv", index=False, float_format="%.2f")
    ref = df[df["set"] == "ref"].set_index("seed")
    tab = []
    for n in SETS:
        d = df[df["set"] == n].set_index("seed")
        ok = [s for s in d.index if d.teleports[s] == 0 and ref.teleports[s] == 0]
        x = d.timeloss.loc[ok] - ref.timeloss.loc[ok]
        tab.append({"set": n, "gridlock": int((d.teleports > 0).sum()), "runs": len(d), "geh_ok_stable": d.geh_ok[d.teleports == 0].mean(),
                    "geh_min_stable": d.geh_ok[d.teleports == 0].min(), "n_pairs": len(ok), "timeloss_ref": ref.timeloss.loc[ok].mean(),
                    "timeloss": d.timeloss.loc[ok].mean(), "diff": x.mean(), "diff_sd": x.std(), "collisions": int(d.collisions.sum())})
    tab = pd.DataFrame(tab)
    tab.to_csv(HERE / "results_summary.csv", index=False, float_format="%.2f")
    print(df.pivot(index="set", columns="seed", values="teleports").loc[list(SETS)].astype(int).to_string())
    print(tab.round(2).to_string(index=False))


def satflow():
    """Gesaettigte Spur, 50 km/h, 40 s Gruen: Zeitluecken an der Haltelinie ab dem 5. PW."""
    d = OUT / "satflow"
    d.mkdir(parents=True, exist_ok=True)
    (d / "n.nod.xml").write_text('<nodes><node id="a" x="0" y="0"/><node id="b" x="800" y="0" type="traffic_light"/><node id="c" x="1200" y="0"/></nodes>')
    (d / "e.edg.xml").write_text('<edges><edge id="in" from="a" to="b" numLanes="1" speed="13.89"/><edge id="out" from="b" to="c" numLanes="1" speed="13.89"/></edges>')
    subprocess.run(["netconvert", "-n", d / "n.nod.xml", "-e", d / "e.edg.xml", "-o", d / "net.xml"], check=True, capture_output=True)
    rows = []
    for n, p in SETS.items():
        v = {**REF, **p}
        (d / "r.xml").write_text(f'<routes><vType id="pw" length="5" accel="2.6" decel="4.5" speedFactor="normc(1.0,0.1,0.8,1.2)" sigma="{v["sigma"]}" tau="{v["tau"]}" minGap="{v["minGap"]}"/>'
                                 '<flow id="f" type="pw" begin="0" end="7200" period="1.5" departSpeed="max"><route edges="in out"/></flow></routes>')
        (d / "a.xml").write_text(f'<additional><tlLogic id="b" type="static" programID="x"><phase duration="40" state="G"/><phase duration="3" state="y"/><phase duration="47" state="r"/></tlLogic>'
                                 f'<instantInductionLoop id="l" lane="out_0" pos="0.1" file="{n}.xml"/></additional>')
        subprocess.run(["sumo", "-n", d / "net.xml", "-r", d / "r.xml", "-a", d / "a.xml", "--end", "7200", "--step-length", "0.5", "--seed", "1"], check=True, capture_output=True)
        t = [float(x) for x in re.findall(r'time="([\d.]+)" state="enter"', (d / f"{n}.xml").read_text())]
        gaps = []
        for c in range(5, 80):                     # die ersten 5 Umlaeufe sind Aufbau der Schlange
            g = [x for x in t if c * 90 <= x < c * 90 + 40]
            gaps += [b - a for a, b in zip(g[4:], g[5:])]
        rows.append({"set": n, **v, "headway_s": sum(gaps) / len(gaps), "satflow_veh_h": 3600 * len(gaps) / sum(gaps)})
    r = pd.DataFrame(rows)
    r.to_csv(HERE / "results_satflow.csv", index=False, float_format="%.3f")
    print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["satflow", "run", "eval"])
    ap.add_argument("--jobs", type=int, default=5)
    a = ap.parse_args()
    {"satflow": satflow, "run": lambda: run(a.jobs), "eval": evaluate}[a.cmd]()
