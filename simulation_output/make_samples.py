"""Compressed sample output of seed 1 (demand 100 %) for every scenario: python make_samples.py. Full output is written to $MMST_RUNS or runs/."""
import gzip, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.environ.get("MMST_RUNS", os.path.join(H, "..", "runs"))
for k in range(1, 13):
    s, d = f"{RUNS}/scenario_{k}/seed1", os.path.join(H, f"scenario_{k}"); os.makedirs(d, exist_ok=True)
    for f in ("tripinfo.xml", "edgedata.xml", "summary.xml", "detectors.xml"):
        t = open(f"{s}/{f}", "rb").read(); i, j = t.find(b"<!--"), t.find(b"-->"); t = t[:i] + t[j+3:].lstrip()      # header with local paths
        with open(f"{d}/{f}.gz", "wb") as h, gzip.GzipFile("", "wb", 9, h, mtime=0) as b: b.write(t)
    shutil.copy(f"{s}/kpi.json", d); t = open(f"{s}/stats.xml").read(); open(f"{d}/stats.xml", "w").write(t[:t.find("<!--")] + t[t.find("-->")+3:].lstrip())
