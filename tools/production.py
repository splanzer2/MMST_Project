"""All final runs: screening (12 scenarios, 3 seeds, demand 100 % and 110 %), finalists with 10 seeds, demand sensitivity. Resumable."""
from batch import *
ALL = range(1, 13); FINAL = (1, 2, 4, 12)
def jobs():
    j = [(f"scenario_{k}", s, 1.0) for s in (1, 2, 3) for k in ALL] + [(f"scenario_{k}", s, 1.0) for s in range(4, 11) for k in FINAL]
    j += [(f"scenario_{k}", s, 1.1) for s in (1, 2, 3) for k in ALL if k != 8] + [(f"scenario_{k}", s, x) for x in (.8, .9) for s in (1, 2, 3, 4, 5) for k in FINAL]
    j += [(f"scenario_{k}", s, 1.1) for s in range(4, 11) for k in FINAL] + [("scenario_8", s, 1.1) for s in (1, 2, 3)] + [(f"scenario_{k}", s, 1.2) for s in (1, 2, 3) for k in FINAL]
    return [(n, path(n + "_model"), s, x) for n, s, x in j]
if __name__ == "__main__": batch(jobs())
