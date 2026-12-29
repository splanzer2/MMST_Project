"""Quality gate for one or several run folders: python check_run.py <run> [<run> ...]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulation_analysis"))
from metrics import safety, detector_counts
def gate(o):
    s = safety(o); c = detector_counts(o); g = float((c.geh < 5).mean())
    s.update(geh5=g, unserved=s["waiting_end"]/s["loaded"]); s["ok"] = s["teleports"] == 0 and s["collisions"] == 0 and s["emergency_stops"] == 0 and s["unserved"] < .01 and g >= .85
    s["errors"] = sum(1 for l in open(o + "/log.txt") if l.startswith("Error")); return s
if __name__ == "__main__":
    R = [(o, gate(o)) for o in sys.argv[1:]]
    for o, s in R: print("OK  " if s["ok"] else "FAIL", os.path.basename(o), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    sys.exit(0 if all(s["ok"] for _, s in R) else 1)
