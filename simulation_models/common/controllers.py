"""TraCI controllers used by the scenarios (work with traci and libsumo).

MaxPressure    Varaiya (2013): every STEP seconds the stage with the largest pressure (upstream minus downstream relative occupancy, weighted
               with the number of lanes) gets green. Added for practice: minimum green, maximum red (pedestrians), switching penalty.
SOTL           self-organising control after Gershenson (2005): the red approaches accumulate waiting vehicles x time, a threshold triggers the switch,
               platoons that are about to cross are not cut.
RoundaboutMeter part-time metering of two entries of the Gais roundabout (Akcelik 2005) driven by the queue on Industriestrasse.
AlineaMeter    ramp metering law ALINEA (Papageorgiou et al. 1991) at the same two entries: an integral regulator keeps the occupancy measured on
               Industriestrasse at a target value. Only induction loops are used, all defined in AdditionalFiles.xml.
GaisPressure   the roundabout Gais as tenth max-pressure controller, two stages, coordinated with the ramp to the Kreuzplatz.
Gating         perimeter control (Keyvan-Ekbatani et al. 2012): PI regulator on the number of vehicles in the protected centre sets the maximum
               green of the inflow from Aaretalstrasse at the Rohrerstrasse signal; upstream storage is protected by a queue override.
"""
import os, random, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "network_source"))
import signals, sumolib

class Approach:
    """detector zone: all lanes within REACH metres up- or downstream of a signal, following the lane connections"""
    def __init__(self, net, lane, reach, up):
        self.lanes, seen, stack = [], set(), [(net.getLane(lane), 0.0)]
        while stack:
            l, d = stack.pop()
            if l.getID() in seen or d >= reach: continue
            seen.add(l.getID()); self.lanes.append(l.getID()); nxt = [c for c in (l.getIncoming() if up else [k.getToLane() for k in l.getOutgoing()])]
            if len(nxt) == 1 or up: stack += [(x, d + l.getLength()) for x in nxt if not x.getEdge().isSpecial() and x.allows("passenger") and (x.getEdge().getToNode().getType() != "traffic_light" if up else True)]
        self.cap = max(1.0, sum(net.getLane(i).getLength() for i in self.lanes)/7.5)
    miss, dead, call = 0.0, False, 0      # detector faults, see Faults
    def count(self, S):
        if self.dead: return self.call
        if self.miss: return sum(1 for i in self.lanes for v in S.lane.getLastStepVehicleIDs(i) if zlib.crc32((v + self.lanes[0]).encode())/2**32 >= self.miss)
        return sum(S.lane.getLastStepVehicleNumber(i) for i in self.lanes)
    def waiting(self, S): return 0.0 if self.dead else (1 - self.miss)*sum(S.lane.getWaitingTime(i) for i in self.lanes)
    def halting(self, S): return sum(S.lane.getLastStepHaltingNumber(i) for i in self.lanes)

class Faults:
    """faulty detection for the robustness test: each zone overlooks the share MISS of the vehicles (the same vehicle for its whole stay); the share DEAD of the zones fails for the whole run.
    A failed approach zone reports no vehicle, or with RECALL a constant call of 4 vehicles (fail-safe setting); a failed exit zone always reports a free road"""
    def __init__(self, miss=0.0, dead=0.0, recall=False): self.miss, self.dead, self.recall = miss, dead, recall
    def apply(self, key, up, down):
        rng = random.Random(f"{key}-{os.environ.get('MMST_SEED', 1)}")
        for z, ups in ((up, True), (down, False)):
            for k in sorted(z): z[k].miss = self.miss; z[k].dead = rng.random() < self.dead; z[k].call = 4 if self.recall and ups else 0

class StageControl:
    """common part: stage states, yellow and all-red transitions"""
    def __init__(self, S, net, key, reach=120):
        self.S, self.key = S, key; self.tls = signals.TLSID.get(key, key); self.states = signals.states(net, key); self.n = len(self.states); self.cur = 0; self.t_change = -1e9; self.pending = None
        t, _ = signals.controlled(net, key); self.links = {}
        for a, b, i in t.getConnections(): self.links[i] = (a.getID(), b.getID())
        self.up = {a: Approach(net, a, reach, True) for a, _ in self.links.values()}; self.down = {b: Approach(net, b, 80, False) for _, b in self.links.values()}
        self.lanes = [sorted({self.links[i][0] for i, c in enumerate(s) if c in "Gg"}) for s in self.states]; self.last_green = [0.0]*self.n
        self.mn = [m for _, m, _ in signals.STAGES[key]]; S.trafficlight.setRedYellowGreenState(self.tls, self.states[0])
    def request(self, j, t):
        if j == self.cur or self.pending: return
        a, b = self.states[self.cur], self.states[j]; keep = lambda x, y: x in "Gg" and y in "Gg"
        self.pending = (j, t); self.S.trafficlight.setRedYellowGreenState(self.tls, "".join(x if keep(x, y) or x == "r" else "y" for x, y in zip(a, b)))
    def advance(self, t):
        """returns True when a stage is running and may be reconsidered"""
        if self.pending:
            j, t0 = self.pending; a, b = self.states[self.cur], self.states[j]
            if t - t0 >= signals.YELLOW + signals.ALLRED: self.S.trafficlight.setRedYellowGreenState(self.tls, b); self.last_green[self.cur] = t0; self.cur = j; self.t_change = t; self.pending = None
            elif t - t0 >= signals.YELLOW: self.S.trafficlight.setRedYellowGreenState(self.tls, "".join(x if x in "Gg" and y in "Gg" else "r" for x, y in zip(a, b)))
            return False
        return t - self.t_change >= self.mn[self.cur]

class MaxPressure(StageControl):
    def __init__(self, S, net, key, step=2, max_red=90, switch=2.0, reach=120, wait=0.05, down=0.3, faults=None, safe=False, fallback=False):
        """safe: the maximum red also holds for stages without any detected vehicle; fallback: a controller with a failed approach zone runs its stages in turn with fixed greens"""
        super().__init__(S, net, key, reach); faults and faults.apply(key, self.up, self.down); self.dt, self.max_red, self.switch, self.next, self.wait, self.dw, self.safe = step, max_red, switch, 0, wait, down, safe
        self.fixed = [m for m, _, _ in signals.STAGES[key]] if fallback and any(a.dead for a in self.up.values()) else None
    def pressure(self, j):
        """sum over the green approach lanes: vehicles + WAIT * accumulated waiting time (delay-based term, Liu & Gayah 2022) - DOWN * vehicles downstream; blocked exits count negative"""
        p = 0.0; seen = {}
        for i, c in enumerate(self.states[j]):
            if c not in "Gg": continue
            a, b = self.links[i]; d = self.down[b].count(self.S); full = d/self.down[b].cap
            q = self.up[a].count(self.S) + self.wait*self.up[a].waiting(self.S)
            v = -1.0 if full > .95 else q*min(1.0, (1 - full)/.4) - self.dw*d; seen[a] = max(seen.get(a, -99), v*(.7 if c == "g" else 1))
        return sum(seen.values())
    def step(self, t):
        if not self.advance(t) or t < self.next: return
        if self.fixed:
            if t - self.t_change >= self.fixed[self.cur]: self.request((self.cur + 1) % self.n, t)
            return
        self.next = t + self.dt; late = [j for j in range(self.n) if j != self.cur and t - self.last_green[j] > self.max_red and (self.safe or any(self.up[a].count(self.S) for a in self.lanes[j]))]
        if late: return self.request(min(late, key=lambda j: self.last_green[j]), t)
        p = [self.pressure(j) + (self.switch if j == self.cur else 0) for j in range(self.n)]; self.request(max(range(self.n), key=lambda j: p[j]), t)

class SOTL(StageControl):
    def __init__(self, S, net, key, theta=60, omega=25, mu=3, reach=80):
        super().__init__(S, net, key, reach); self.theta, self.omega, self.mu = theta, omega, mu; self.k = [0.0]*self.n; self.net = net; self.prev = None
    def step(self, t):
        dt = 0 if self.prev is None else t - self.prev; self.prev = t; cur = set(self.lanes[self.cur])
        for j in range(self.n):
            if j != self.cur: self.k[j] += dt*sum(self.up[a].count(self.S) for a in self.lanes[j] if a not in cur)
        if not self.advance(t): return
        j = max((x for x in range(self.n) if x != self.cur), key=lambda x: self.k[x])
        if self.k[j] < self.theta: return
        near = 0
        for a in self.lanes[self.cur]:
            L = self.S.lane.getLength(a); near += sum(1 for v in self.S.lane.getLastStepVehicleIDs(a) if L - self.S.vehicle.getLanePosition(v) < self.omega)
        if 0 < near <= self.mu and t - self.t_change < 50: return
        self.k[j] = 0; self.request(j, t)

class RoundaboutMeter:
    """red 'r' at the metered entries for RED s, then GREEN s, as long as the queue detector on Industriestrasse is occupied"""
    HBS, BUC, IND = "2215465379", "8440238672", "1288179076_0"
    def __init__(self, S, net, on=6, off=2, green=12, red=6, zone=100, entries=("HBS", "BUC")):
        self.S, self.on, self.off, self.g, self.r, self.zone = S, on, off, green, red, zone; self.L = net.getLane(self.IND).getLength(); self.active = False; self.t0 = 0; self.time_active = 0
        self.tls = [getattr(self, e) for e in entries]; self.links = {x: len(S.trafficlight.getRedYellowGreenState(x)) for x in (self.HBS, self.BUC)}
        n = sumolib.net.readNet; self.metered = {}
        for x in (self.HBS, self.BUC):
            self.metered[x] = [i for i, c in enumerate(S.trafficlight.getControlledLinks(x)) if c and c[0][0].rsplit("_", 1)[0] in ("-294875374", "-1167955369#0")]
        self.guard = {self.HBS: "-784031103", self.BUC: "-1383642522"}
    def state(self, x, ch): return "".join(ch if i in self.metered[x] else "G" for i in range(self.links[x]))
    def step(self, t):
        q = sum(1 for v in self.S.lane.getLastStepVehicleIDs(self.IND) if self.L - self.S.vehicle.getLanePosition(v) < self.zone and self.S.vehicle.getSpeed(v) < 3)
        if not self.active and q >= self.on: self.active, self.t0 = True, t
        elif self.active and q <= self.off and (t - self.t0) % (self.g + self.r) < self.g: self.active = False
        ph = (t - self.t0) % (self.g + self.r) if self.active else 0
        for x in (self.HBS, self.BUC):
            m = self.active and x in self.tls; ch = "G" if not m or ph < self.g - 2 else ("y" if ph < self.g else "r"); self.S.trafficlight.setRedYellowGreenState(x, self.state(x, ch))
        self.time_active += self.active

class AlineaMeter:
    """r(k) = r(k-1) + K * (target - occupancy(k)), once per cycle; r is the metering rate per lane [veh/h], green = r / SAT * CYCLE.
    al_ind        loop on Industriestrasse before the yield line: the occupancy to be regulated
    al_hbs/al_buc loops upstream of the metered entries: if the queue reaches one of them, this entry is not metered in the next cycle"""
    ENTRY = {"hbs": ("2215465379", ("-294875374",)), "buc": ("8440238672", ("-1167955369#0",))}      # signal and metered approach; the exits always have green
    SAT, YELLOW, MIN_GREEN, MIN_RED = 1800.0, 3, 6, 4
    def __init__(self, S, net, target=20.0, K=20.0, cycle=30, rmin=900.0, override=50.0, entries=("hbs", "buc")):
        self.S, self.target, self.K, self.C, self.rmin, self.override, self.entries = S, target, K, cycle, rmin, override, entries; self.r = self.SAT; self.t0 = None; self.log = []
        self.occ = {d: 0.0 for d in ("al_ind", "al_hbs", "al_buc")}; self.n = 0; self.green = {e: cycle for e in self.ENTRY}; self.links = {}
        for e, (tls, app) in self.ENTRY.items(): self.links[e] = [bool(c) and c[0][0].rsplit("_", 1)[0] in app for c in S.trafficlight.getControlledLinks(tls)]
    def step(self, t):
        for d in self.occ: self.occ[d] += self.S.inductionloop.getLastStepOccupancy(d)
        self.n += 1
        if self.t0 is None or t - self.t0 >= self.C:                                                     # 1 observe, 2 decide
            o = {d: v/self.n for d, v in self.occ.items()}; self.occ = dict.fromkeys(self.occ, 0.0); self.n = 0; self.t0 = t
            self.r = min(self.SAT, max(self.rmin, self.r + self.K*(self.target - o["al_ind"])))
            g = max(self.MIN_GREEN, int(round(self.r/self.SAT*self.C)))
            for e in self.ENTRY: self.green[e] = self.C if e not in self.entries or g > self.C - self.YELLOW - self.MIN_RED or o["al_" + e] > self.override else g
            self.log.append((t, o["al_ind"], self.r, self.green["hbs"], self.green["buc"]))
        for e, (tls, _) in self.ENTRY.items():                                                           # 3 act
            c, g = t - self.t0, self.green[e]; ch = "G" if g >= self.C or c < g else ("y" if c < g + self.YELLOW else "r")
            self.S.trafficlight.setRedYellowGreenState(tls, "".join(ch if m else "G" for m in self.links[e]))

class GaisPressure:
    """The roundabout Gais as tenth max-pressure controller. Two stages, signals at the pedestrian crossings of Hintere Bahnhofstrasse and Buchserstrasse:
    FLOW (both green, Industriestrasse yields as today) and HOLD (both red, Industriestrasse enters freely). HOLD starts when its extra service is worth more:
    gain * pressure(Industriestrasse) > pressure(HBS) + pressure(BUC). Pressure = vehicles within REACH + 0.05 * waiting time, as in MaxPressure.
    Coordination with the Kreuzplatz: no HOLD while the ramp to the Kreuzplatz is full, because nobody could leave the roundabout."""
    TLS = {"2215465379": "-294875374", "8440238672": "-1167955369#0"}; IND, RAMP = "1288179076_0", "783834332_0"; YELLOW = 3
    def __init__(self, S, net, gain=1.0, reach=120, reach_ind=250, hold=(6, 20), flow=24, full=.8, wait=.05):
        self.S, self.gain, self.hold, self.flow, self.full, self.w = S, gain, hold, flow, full, wait; self.m = {x: [bool(c) and c[0][0].rsplit("_", 1)[0] == e for c in S.trafficlight.getControlledLinks(x)] for x, e in self.TLS.items()}
        ln = lambda e: [l.getID() for l in net.getEdge(e).getLanes()]; self.ring = [Approach(net, l, reach, True) for e in self.TLS.values() for l in ln(e)]; self.ind = net.getLane(self.IND).getLength() - reach_ind; self.ramp = Approach(net, self.RAMP, 80, False)
        self.on, self.t0, self.log = False, -1e9, []
    def p_ring(self): return sum(a.count(self.S) + self.w*a.waiting(self.S) for a in self.ring)
    def p_ind(self): return sum(1 + self.w*self.S.vehicle.getWaitingTime(v) for v in self.S.lane.getLastStepVehicleIDs(self.IND) if self.S.vehicle.getLanePosition(v) > self.ind)
    def step(self, t):
        d = t - self.t0
        if self.on and d >= self.YELLOW + self.hold[0] or not self.on and d >= self.flow:
            free = self.ramp.count(self.S)/self.ramp.cap < self.full; want = free and self.gain*self.p_ind() > self.p_ring()
            if self.on and (not want or d >= self.YELLOW + self.hold[1]): self.log.append((self.t0, t)); self.on, self.t0 = False, t
            elif not self.on and want: self.on, self.t0 = True, t
        ch = "G" if not self.on else ("y" if t - self.t0 < self.YELLOW else "r")
        for x, m in self.m.items(): self.S.trafficlight.setRedYellowGreenState(x, "".join(ch if k else "G" for k in m))

class Gating:
    def __init__(self, S, net, target=130, kp=.25, ki=.04, period=75, gmin=20, gmax=57, qmax=45):
        self.S, self.target, self.kp, self.ki, self.T, self.gmin, self.gmax, self.qmax = S, target, kp, ki, period, gmin, gmax, qmax; self.g = gmax; self.prev = None; self.next = 0
        self.edges = []; self.up = Approach(net, "396925742_0", 400, True)
        for e in net.getEdges():
            x = sum(p[0] for p in e.getShape())/len(e.getShape()); y = sum(p[1] for p in e.getShape())/len(e.getShape()); lo, la = net.convertXY2LonLat(x, y)
            if 8.0495 < lo < 8.0590 and 47.3910 < la < 47.3950: self.edges.append(e.getID())
        self.states = signals.states(net, "AA"); self.phase = 0; self.t0 = 0; self.log = []
    def step(self, t):
        if t >= self.next:
            self.next = t + self.T; n = sum(self.S.edge.getLastStepVehicleNumber(e) for e in self.edges)
            if self.prev is not None: self.g = min(self.gmax, max(self.gmin, self.g - self.kp*(n - self.prev) + self.ki*(self.target - n)))
            self.prev = n; self.log.append(n)
            if self.up.halting(self.S) > self.qmax: self.g = self.gmax          # protect the motorway link from spillback
        a, b = self.states; cyc = 75; c = (t - self.t0) % cyc; green = min(self.g, cyc - 18)
        st = a if c < green else ("".join("y" if x == "G" else x for x in a) if c < green + 3 else (b if green + 5 <= c < green + 13 else "r"*len(a)))
        if green + 13 <= c < green + 16: st = "".join("y" if x == "G" else x for x in b)
        self.S.trafficlight.setRedYellowGreenState("AA", st)

def main(scen_dir, make, argv=None):
    """shared command line of all RunSimulation.py files. make(S, net) returns the list of controllers"""
    import argparse; sys.path.insert(0, os.path.join(HERE, "..", "..", "tools")); import simlib
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--out"); ap.add_argument("--gui", action="store_true"); ap.add_argument("--libsumo", action="store_true", help="same API as TraCI, about 5 times faster")
    ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--emissions", action="store_true"); ap.add_argument("--sumo-args", default="", help="further SUMO options as one string"); a = ap.parse_args(argv); os.environ["MMST_SEED"] = str(a.seed)
    name = os.path.basename(scen_dir.rstrip("/")).replace("_model", ""); out = os.path.abspath(a.out or os.path.join(os.environ.get("MMST_RUNS", os.path.join(HERE, "..", "..", "runs")), "manual", name, f"seed{a.seed}")); os.makedirs(out, exist_ok=True)
    opts = simlib.outputs(out, a.seed, a.emissions) + (["--scale", str(a.scale)] if a.scale != 1 else []) + (["-g", os.path.join(HERE, "gui_settings.xml")] if a.gui else []) + a.sumo_args.split()
    s = open(os.path.join(scen_dir, "AdditionalFiles.xml")).read().replace('file="detectors.xml"', f'file="{out}/detectors.xml"'); open(f"{out}/add.xml", "w").write(s)
    if a.libsumo: import libsumo as S
    else: import traci as S
    S.start([sumolib.checkBinary("sumo-gui" if a.gui else "sumo"), "-c", os.path.join(scen_dir, "Configuration.sumocfg"), "-a", ",".join([f"{out}/add.xml", f"{out}/ed.add.xml"] + ([f"{out}/rec.add.xml"] if os.path.exists(f"{out}/rec.add.xml") else [])), *opts])
    net = sumolib.net.readNet(os.path.join(scen_dir, "Network.net.xml"), withPrograms=True); C = make(S, net); t = S.simulation.getTime(); END = simlib.END
    while t < END:
        S.simulationStep(); t = S.simulation.getTime()
        if t == int(t):
            for c in C: c.step(t)
    S.close()
    for c in C:
        if isinstance(c, AlineaMeter): open(f"{out}/control.csv", "w").write("time,occupancy,rate,green_hbs,green_buc\n" + "".join(f"{t:.0f},{o:.1f},{r:.0f},{a},{b}\n" for t, o, r, a, b in c.log))
