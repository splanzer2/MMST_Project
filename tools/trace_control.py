"""Logs what the controls see and decide, for the explaining animations: trace_control.py <scenario no.> <scale> <seed> -> $MMST_RUNS/rec_<k>_<scale>/control.json
Same seed as the recorded trajectories, so signals and vehicles fit together. Once per second: Kreuzplatz = pressures and stage; Gais = pressures, hold state."""
import json, sys
from batch import *
sys.path.insert(0, os.path.join(MODELS, "common"))
import controllers as C
def trace(k, scale=1.1, seed=1):
    scen = path(f"scenario_{k}_model"); out = os.path.join(RUNS, f"rec_{k}_{scale:.2f}"); K, G = [], []; s0, g0 = C.MaxPressure.step, C.GaisPressure.step
    def ms(self, t):
        s0(self, t)
        if self.key == "KP" and 25200 <= t <= 28800: K.append((t, [round(self.pressure(j), 1) for j in range(self.n)], self.cur, self.pending[0] if self.pending else -1))
    def gs(self, t):
        g0(self, t)
        if 25200 <= t <= 28800: G.append((t, round(self.gain*self.p_ind(), 1), round(self.p_ring(), 1), int(self.on), round(min(self.ramp.count(self.S)/self.ramp.cap, 1), 2)))
    C.MaxPressure.step, C.GaisPressure.step = ms, gs; ns = {"__name__": "m", "__file__": os.path.join(scen, "RunSimulation.py")}; exec(open(ns["__file__"]).read(), ns)
    C.main(scen, ns["make"], ["--seed", str(seed), "--scale", str(scale), "--libsumo", "--out", os.path.join(out, "trace")])
    json.dump(dict(kreuzplatz=K, gais=G), open(out + "/control.json", "w")); print(out, len(K), len(G))
if __name__ == "__main__": trace(int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]))
