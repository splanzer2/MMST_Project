"""All final runs. Resumable, number of parallel runs in $MMST_WORKERS (default 2).
python production.py             the three scenarios: ten seeds at 100 % and 110 % demand, five seeds at 80 % and 90 %, three seeds at 120 %
python production.py --variants  the further variants 4 to 13: three seeds at 100 % and 110 %"""
from batch import *
MAIN, VARIANTS = (1, 2, 3), range(4, 14); SEEDS = {1.0: 10, 1.1: 10, .8: 5, .9: 5, 1.2: 3}
def jobs(variants=False):
    j = [(k, s, x) for x in (1.0, 1.1) for s in (1, 2, 3) for k in VARIANTS] if variants else [(k, s, x) for x, n in SEEDS.items() for s in range(1, n+1) for k in MAIN]
    return [(f"scenario_{k}", path(f"scenario_{k}_model"), s, x) for k, s, x in j]
if __name__ == "__main__": batch(jobs("--variants" in sys.argv))
