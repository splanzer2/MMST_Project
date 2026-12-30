"""All final runs. Resumable, number of parallel runs in $MMST_WORKERS (default 2).
python production.py             the three scenarios: ten seeds at 100 % and 110 % demand, five seeds at 80 % and 90 %, three seeds at 120 %
python production.py --variants  the further variants 4 to 15: three seeds at 100 % and 110 %, variants 4, 12 and 14 with the seeds of the main scenarios"""
from batch import *
MAIN, VARIANTS, DEEP = (1, 2, 3), range(4, 16), (4, 12, 14); SEEDS = {1.0: 10, 1.1: 10, .8: 5, .9: 5, 1.2: 3}
def jobs(variants=False):
    deep = lambda ks: [(k, s, x) for x, n in SEEDS.items() for s in range(1, n+1) for k in ks]
    j = [(k, s, x) for x in (1.0, 1.1) for s in (1, 2, 3) for k in VARIANTS if k not in DEEP] + deep(DEEP) if variants else deep(MAIN)
    return [(f"scenario_{k}", path(f"scenario_{k}_model"), s, x) for k, s, x in j]
if __name__ == "__main__": batch(jobs("--variants" in sys.argv))
