"""Record vehicle trajectories and signal states of one run for diagrams and videos: record.py <scenario no.> <scale> <seed> <begin> <end> -> $MMST_RUNS/rec_<k>_<scale>/{fcd.npz,tls.json}"""
import json, sys, gzip, shutil
from batch import *
import numpy as np
from lxml import etree
def record(k, scale=1.0, seed=1, t0=25200, t1=28800, scen=None):
    """scen: other scenario folder, for example with an incident; k is then the name of the recording"""
    scen = scen or path(f"scenario_{k}_model"); out = os.path.join(RUNS, f"rec_{k}_{scale:.2f}"); os.makedirs(out, exist_ok=True)
    if os.path.exists(out + "/fcd.npz"): return out
    net = sumolib.net.readNet(os.path.join(scen, "Network.net.xml"), withPrograms=True); ids = [t.getID() for t in net.getTrafficLights()]
    open(out + "/rec.add.xml", "w").write("<additional>" + "".join(f'<timedEvent type="SaveTLSStates" source="{i}" dest="{out}/tls_raw.xml"/>' for i in ids) + "</additional>")
    x = ["--fcd-output", out + "/fcd.xml.gz", "--device.fcd.begin", str(t0), "--fcd-output.attributes", "x,y,angle,speed,type,lane,pos", "--precision", "2", "--end", str(t1)]
    ctl = os.path.join(scen, "RunSimulation.py")
    if os.path.exists(ctl): r = subprocess.run([sys.executable, ctl, "--seed", str(seed), "--out", out, "--libsumo", "--scale", str(scale), "--sumo-args", " ".join(x)], capture_output=True, text=True); assert os.path.exists(out + "/fcd.xml.gz"), r.stderr
    else:
        s = open(os.path.join(scen, "AdditionalFiles.xml")).read().replace("</additional>", open(out + "/rec.add.xml").read().replace("<additional>", ""))
        d = out + "/scen"; os.makedirs(d, exist_ok=True); [shutil.copy(os.path.join(scen, f), d) for f in ("Network.net.xml", "Demand.xml", "Configuration.sumocfg")]; open(d + "/AdditionalFiles.xml", "w").write(s); run(d, out, seed, x + (["--scale", str(scale)] if scale != 1 else []))
    vid, lid, rows = {}, {}, []
    with gzip.open(out + "/fcd.xml.gz") as f:
        t = 0.0
        for ev, e in etree.iterparse(f, events=("start", "end")):
            if ev == "start" and e.tag == "timestep": t = float(e.get("time"))
            elif ev == "end" and e.tag == "vehicle": rows.append((t, vid.setdefault(e.get("id"), len(vid)), float(e.get("x")), float(e.get("y")), float(e.get("angle")), float(e.get("speed")), e.get("type") == "lw", lid.setdefault(e.get("lane"), len(lid)), float(e.get("pos"))))
            elif ev == "end" and e.tag == "timestep": e.clear()
    np.savez_compressed(out + "/fcd.npz", data=np.array(rows, dtype=np.float32), t0=t0, vid=np.array(list(vid)), lid=np.array(list(lid)))
    T = {}
    for l in open(out + "/tls_raw.xml"):
        if "<tlsState " in l: a = dict(re.findall(r'(\w+)="([^"]*)"', l)); T.setdefault(a["id"], []).append((float(a["time"]), a["state"]))
    json.dump({k: [v[0]] + [b for a, b in zip(v, v[1:]) if b[1] != a[1]] for k, v in T.items()}, open(out + "/tls.json", "w")); os.remove(out + "/fcd.xml.gz"); os.remove(out + "/tls_raw.xml"); return out
if __name__ == "__main__": print(record(int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])))
