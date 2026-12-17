"""Helpers to run a SUMO scenario and to parse its outputs (used by the notebooks)."""
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def find_sumo(name="sumo"):
    """Return the path of a SUMO binary (PATH first, then SUMO_HOME)."""
    exe = shutil.which(name)
    if exe:
        return exe
    home = os.environ.get("SUMO_HOME")
    if home:
        for ext in ("", ".exe"):
            p = Path(home) / "bin" / (name + ext)
            if p.exists():
                return str(p)
    raise FileNotFoundError(f"'{name}' not found. Install SUMO and set SUMO_HOME.")


def scenario_dir(scenario):
    return ROOT / "simulation_models" / f"scenario_{scenario}_model"


def run_scenario(scenario=1, seed=1, scale=1.0, end=None, tag=None, edge_period=900, extra_args=()):
    """Run a scenario (plain SUMO, no TraCI) and write all outputs to simulation_output/scenario_X/<tag>/.

    Returns the output folder. Warnings are kept in the log file (needed for the teleport analysis).
    """
    sdir = scenario_dir(scenario)
    out = ROOT / "simulation_output" / f"scenario_{scenario}" / (tag or f"seed{seed}_scale{scale}")
    out.mkdir(parents=True, exist_ok=True)
    add = out / "meandata.add.xml"
    add.write_text(f'<additional>\n    <edgeData id="edges" file="edgedata.xml" period="{edge_period}" excludeEmpty="true"/>\n</additional>\n')
    additional = [str(add)]
    if (sdir / "AdditionalFiles.xml").exists():
        additional.append(str(sdir / "AdditionalFiles.xml"))
    cmd = [find_sumo(), "-c", str(sdir / "Configuration.sumocfg"),
           "--seed", str(seed), "--scale", str(scale),
           "--tripinfo-output", str(out / "tripinfo.xml"), "--tripinfo-output.write-unfinished", "true",
           "--summary-output", str(out / "summary.xml"),
           "--additional-files", ",".join(additional),
           "--log", str(out / "sumo.log"), "--duration-log.statistics", "true", "--no-step-log", "true"]
    if end is not None:
        cmd += ["--end", str(end)]
    cmd += list(extra_args)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stdout + res.stderr)
    return out


# ----------------------------------------------------------------------------- log
_TELEPORT = re.compile(r"Teleporting vehicle '([^']+)'; waited too long \(([^)]+)\), lane='([^']+)', time=(\d+(?:\.\d+)?)")


def parse_log(out):
    """Return (stats: dict, teleports: DataFrame) from sumo.log."""
    text = (Path(out) / "sumo.log").read_text(errors="ignore")
    tele = pd.DataFrame([m.groups() for m in _TELEPORT.finditer(text)], columns=["vehicle", "reason", "lane", "time"])
    if len(tele):
        tele["time"] = tele["time"].astype(float)
    s = {}
    for key, pat in {"inserted": r"Inserted: (\d+)", "loaded": r"Loaded: (\d+)", "running": r"Running: (\d+)",
                     "waiting_to_enter": r"Waiting: (\d+)", "teleports": r"Teleports: (\d+)",
                     "tele_jam": r"Jam: (\d+)", "tele_yield": r"Yield: (\d+)", "tele_wrong_lane": r"Wrong Lane: (\d+)"}.items():
        m = re.search(pat, text)
        s[key] = int(m.group(1)) if m else 0
    stat = text.split("Statistics", 1)[-1]
    for key, pat in {"mean_speed_ms": r"Speed: ([\d.]+)", "mean_duration_s": r"Duration: ([\d.]+)",
                     "mean_waiting_s": r"WaitingTime: ([\d.]+)", "mean_timeloss_s": r"TimeLoss: ([\d.]+)",
                     "mean_depart_delay_s": r"DepartDelay: ([\d.]+)"}.items():
        m = re.search(pat, stat)
        s[key] = float(m.group(1)) if m else float("nan")
    s["share_inserted"] = s["inserted"] / s["loaded"] if s["loaded"] else float("nan")
    return s, tele


# ----------------------------------------------------------------------------- outputs
_VEH = re.compile(r"^(.+?)__(.+)\.(\d+)$")


def read_tripinfo(out, warmup=0):
    """Tripinfo as DataFrame; adds 'origin'/'dest' (counting stations, parsed from the vehicle id)."""
    rows = [dict(t.attrib) for t in ET.parse(Path(out) / "tripinfo.xml").getroot().iter("tripinfo")]
    df = pd.DataFrame(rows)
    for c in ("depart", "departDelay", "duration", "routeLength", "waitingTime", "timeLoss", "arrival"):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    ids = df["id"].str.extract(_VEH)
    df["origin"], df["dest"] = ids[0], ids[1]
    df["finished"] = df["arrival"] >= 0
    return df[df["depart"] >= warmup]


def read_summary(out):
    rows = [dict(s.attrib) for s in ET.parse(Path(out) / "summary.xml").getroot().iter("step")]
    return pd.DataFrame(rows).apply(pd.to_numeric, errors="coerce")


def read_edgedata(out):
    rows = []
    for iv in ET.parse(Path(out) / "edgedata.xml").getroot().iter("interval"):
        for e in iv.iter("edge"):
            rows.append({"begin": float(iv.get("begin")), **e.attrib})
    df = pd.DataFrame(rows)
    for c in df.columns.drop(["id"]):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def read_demand(demand_file, scale=1.0):
    """Expected vehicles per flow (origin__dest) from Demand.xml."""
    rows = []
    for f in ET.parse(demand_file).getroot().iter("flow"):
        vph = float(f.get("vehsPerHour", 0))
        dur = float(f.get("end")) - float(f.get("begin", 0))
        parts = f.get("id").split("__")
        rows.append({"flow": f.get("id"), "origin": parts[0], "dest": parts[1] if len(parts) > 1 else "",
                     "veh_expected": vph * dur / 3600 * scale})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- network geometry
class Net:
    """Minimal geometry of Network.net.xml (edges as polylines, junction coordinates)."""

    def __init__(self, net_file):
        root = ET.parse(net_file).getroot()
        self.junctions = {j.get("id"): (float(j.get("x")), float(j.get("y")), j.get("type")) for j in root.iter("junction")}
        self.edges = {}
        for e in root.iter("edge"):
            if e.get("function") == "internal":
                continue
            lanes = list(e.iter("lane"))
            shape = [tuple(map(float, p.split(","))) for p in lanes[0].get("shape").split()]
            self.edges[e.get("id")] = {"shape": shape, "to": e.get("to"), "from": e.get("from"), "n_lanes": len(lanes)}

    def junction_of_lane(self, lane):
        """Junction at the end of a lane (internal lanes ':J_0_0' belong to junction J)."""
        if lane.startswith(":"):
            return lane[1:].rsplit("_", 2)[0]
        return self.edges[lane.rsplit("_", 1)[0]]["to"]
