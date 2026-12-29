"""Compressed sample output of seed 1 (demand 100 %) for the three scenarios (the variants were written with the same function): python make_samples.py. Full output is written to $MMST_RUNS or runs/."""
import gzip, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.environ.get("MMST_RUNS", os.path.join(H, "..", "runs"))
for k in (1, 2, 3):
    s, d = f"{RUNS}/scenario_{k}/seed1", os.path.join(H, f"scenario_{k}"); os.makedirs(d, exist_ok=True)
    for f in ("tripinfo.xml", "edgedata.xml", "summary.xml", "detectors.xml"):
        t = open(f"{s}/{f}", "rb").read(); i, j = t.find(b"<!--"), t.find(b"-->"); t = t[:i] + t[j+3:].lstrip()      # header with local paths
        with open(f"{d}/{f}.gz", "wb") as h, gzip.GzipFile("", "wb", 9, h, mtime=0) as b: b.write(t)
    shutil.copy(f"{s}/kpi.json", d); [shutil.copy(f"{s}/control.csv", d) for _ in (0,) if os.path.exists(f"{s}/control.csv")]; open(f"{d}/log.txt", "w").write(open(f"{s}/log.txt").read().replace(os.path.abspath(os.path.join(H, "..")) + "/", "").replace("tools/../", "").replace(os.path.abspath(RUNS), "runs")); t = open(f"{s}/stats.xml").read(); open(f"{d}/stats.xml", "w").write(t[:t.find("<!--")] + t[t.find("-->")+3:].lstrip())
