"""Vehicle types, scenario folders and single runs."""
import os, subprocess, sys, gzip, shutil
import sumolib, sumo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
os.environ["SUMO_HOME"] = sumo.SUMO_HOME      # always the pinned package, not a system installation
sys.path[:0] = [os.path.join(ROOT, "demand_model_data/od_matrix_estimation"), os.path.join(ROOT, "simulation_models/network_source")]
import signals
BEGIN, END, EVAL0, EVAL1 = 20700, 34200, 21600, 32400     # 05:45 warm-up start, 09:30 end, evaluation of departures 06:00 to 09:00
STEP = 0.5
DEFAULT = dict(pw=dict(tau=1.0, sigma=.5, sf=1.0, dev=.1, minGap=2.5, accel=2.6), lw=dict(tau=1.0, sigma=.5, sf=1.0, dev=.05, minGap=2.5, accel=1.3))

def vtypes(p=DEFAULT):
    a, b = p["pw"], p["lw"]
    return (f'    <vType id="pw" vClass="passenger" length="5.0" width="1.8" minGap="{a["minGap"]}" accel="{a["accel"]}" decel="4.5" emergencyDecel="9.0" impatience="{p.get("imp", .3)}" tau="{a["tau"]}" sigma="{a["sigma"]}" speedFactor="normc({a["sf"]},{a["dev"]},0.6,1.5)" emissionClass="HBEFA4/PC_petrol_Euro-6ab" color="0.95,0.8,0.1"/>\n'
            f'    <vType id="lw" vClass="truck" length="12.0" width="2.5" minGap="{b["minGap"]}" accel="{b["accel"]}" decel="4.0" emergencyDecel="7.0" impatience="{p.get("imp", .3)}" tau="{b["tau"]}" sigma="{b["sigma"]}" speedFactor="normc({b["sf"]},{b["dev"]},0.6,1.3)" maxSpeed="22.22" emissionClass="HBEFA4/RT_le7.5t_Euro-VI_A-C" color="0.85,0.2,0.15"/>')

def additional(path, tls, extra=""):
    """signal programs + count detectors (E1) at the 13 station directions"""
    from common import counts
    net = sumolib.net.readNet(os.path.join(os.path.dirname(path), "Network.net.xml")); L = ["<additional>"]
    L += [tls, "    <!-- induction loops at the cantonal count stations -->"]
    for (s, r), c in counts().items():
        e = net.getEdge(c["edge"])
        for l in e.getLanes():
            if l.allows("passenger"): L.append(f'    <inductionLoop id="st_{s}_{r}_{l.getIndex()}" lane="{l.getID()}" pos="{min(e.getLength()/2, 40):.1f}" period="900" file="detectors.xml"/>')
    open(path, "w").write("\n".join(L + [extra, "</additional>\n"]))

CFG = """<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <input><net-file value="Network.net.xml"/><route-files value="Demand.xml"/><additional-files value="AdditionalFiles.xml"/></input>
    <time><begin value="{b}"/><end value="{e}"/><step-length value="{s}"/></time>
    <processing><time-to-teleport value="300"/><collision.action value="warn"/><time-to-impatience value="120"/></processing>
    <random_number><seed value="1"/></random_number>
    <report><no-step-log value="true"/><duration-log.statistics value="true"/></report>
</configuration>
"""
def config(d): open(os.path.join(d, "Configuration.sumocfg"), "w").write(CFG.format(b=BEGIN, e=END, s=STEP))

def edgeadd(path, out, period=900):
    open(path, "w").write(f'<additional><edgeData id="ed" period="{period}" file="{out}" excludeEmpty="true"/></additional>\n')

def outputs(out, seed, emissions=False):
    os.makedirs(out, exist_ok=True); edgeadd(f"{out}/ed.add.xml", os.path.abspath(f"{out}/edgedata.xml"))
    a = ["--seed", str(seed), "--tripinfo-output", f"{out}/tripinfo.xml", "--tripinfo-output.write-unfinished", "--tripinfo-output.write-undeparted", "--summary-output", f"{out}/summary.xml", "--summary-output.period", "60", "--statistic-output", f"{out}/stats.xml", "--log", f"{out}/log.txt", "--no-warnings", "false"]
    if emissions: a += ["--device.emissions.probability", "1"]
    return a

def run(scen, out, seed, extra=(), emissions=False, stdout=None):
    a = outputs(out, seed, emissions)
    # detectors.xml is written next to the additional file, so a private copy keeps parallel seeds apart
    s = open(os.path.join(scen, "AdditionalFiles.xml")).read().replace('file="detectors.xml"', f'file="{os.path.abspath(out)}/detectors.xml"'); open(f"{out}/add.xml", "w").write(s)
    cmd = [sumolib.checkBinary("sumo"), "-c", os.path.join(scen, "Configuration.sumocfg"), "-a", f"{out}/add.xml,{out}/ed.add.xml", *a, *extra]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-2000:])
    return out
