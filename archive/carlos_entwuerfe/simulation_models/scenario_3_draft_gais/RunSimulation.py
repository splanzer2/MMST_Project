"""Szenario 3: Szenario 2 (verkehrsabhaengiger Kreuzplatz) plus Dosierampel beim Kreisel Gais (TraCI).

    python RunSimulation.py --seed 1 [--gui]              verkehrsabhaengig
    python RunSimulation.py --seed 1 --control fixed      Kreuzplatz mit festem Plan der Basis, Gais wie in Szenario 3

Logik: feste Phasenfolge 1-2-3, variable Gruenzeit.
  1. Bei Gruenbeginn: Gruenziel aus der Anzahl Fahrzeuge auf der laengsten Spur der Phase.
  2. Danach verlaengern, solange Fahrzeuge kurz vor der Haltelinie sind, hoechstens bis MAX_GREEN.
  3. Phasen ohne Nachfrage oder mit voller Ausfahrt werden uebersprungen bzw. beendet.
  4. Ohne Nachfrage in anderen Phasen bleibt Gruen stehen. Gelb und Allrot sind immer fix.

Dosierampel Herzogstrasse: normalerweise gilt der normale Vortritt. Staut sich die Linksabbiegespur zur Herzogstrasse,
bekommt der Gegenverkehr (Richtung Kreisel) kurz Rot, bis die Spur leer ist. So bleibt die Kreiselausfahrt frei.
"""
import argparse
import csv
import os
import shutil
import sys
from pathlib import Path

if "SUMO_HOME" in os.environ:
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import traci  # noqa: E402
import traci.constants as tc  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "simulation_output" / "scenario_3_draft_gais"

TL = "Kreuzplatz"
# Haltelinien-Kante -> Signalgruppe (wie in network_patch/build_network.py der Basis)
GROUP = {"26187720#0": "A", "332285457#0": "B", "27692966#0": "C", "89178171#0": "D",
         "327335619#0": "E", "165784444#0": "F", "41529240#0": "G"}
PHASES = ["CEF", "DG", "ABC"]
CORE = ["EF", "DG", "AB"]                     # C faehrt in zwei Phasen und loest allein keine aus
EXIT = {"A": ["West"], "B": ["Nord"], "C": ["Sued"], "D": ["Nord", "Sued"], "E": ["West"], "F": ["Nord"], "G": ["West"]}

MIN_GREEN, MAX_GREEN = 8.0, [21.0, 34.0, 19.0]   # s je Phase; Umlauf hoechstens 92 s (Basis: 90 s)
YELLOW, ALL_RED = 3.0, 3.0                       # s, wie in der Basis
START_LOSS, HEADWAY = 2.0, 1.8                   # s Anfahrverlust, s pro Fahrzeug
CONTROL_STEP = 1.0                               # s zwischen zwei Entscheidungen
EXIT_FULL = 0.6                                  # Anteil gestauter Laenge, ab dem eine Ausfahrt als voll gilt

GATE_TL, GATE_IN = "Herzogstrasse", "-329745831#0"   # Dosierampel und angehaltene Zufahrt
GATE_LEFT = "294875374_1"                        # Linksabbiegespur zur Herzogstrasse
GATE_ON, GATE_MIN, GATE_MAX, GATE_PAUSE = 3, 8.0, 25.0, 12.0   # Fz im Stau, min./max. Rot s, Mindestpause s


class Detectors:
    """Liest alle E2-Detektoren gesammelt pro Zeitschritt (Subscriptions)."""

    def __init__(self):
        self.ids = traci.lanearea.getIDList()
        self.length = {d: traci.lanearea.getLength(d) for d in self.ids}
        for d in self.ids:
            traci.lanearea.subscribe(d, [tc.LAST_STEP_VEHICLE_NUMBER, tc.LAST_STEP_VEHICLE_HALTING_NUMBER, tc.JAM_LENGTH_METERS])


    def _of(self, prefix, name, var):
        return [traci.lanearea.getSubscriptionResults(d)[var] for d in self.ids if d.startswith(f"{prefix}_{name}_")]

    def vehicles(self, group):                 # Fahrzeuge auf der laengsten Spur der Gruppe
        return max(self._of("q", group, tc.LAST_STEP_VEHICLE_NUMBER))

    def halting(self, group):
        return sum(self._of("q", group, tc.LAST_STEP_VEHICLE_HALTING_NUMBER))

    def exit_full(self, name):
        ds = [d for d in self.ids if d.startswith(f"x_{name}_")]
        return min(traci.lanearea.getSubscriptionResults(d)[tc.JAM_LENGTH_METERS] / self.length[d] for d in ds) > EXIT_FULL

    def approaching(self, group):              # Fahrzeug in den letzten 15 m vor der Haltelinie?
        return max(self._of("s", group, tc.LAST_STEP_VEHICLE_NUMBER)) > 0


class AdaptiveControl:
    def __init__(self, det):
        self.det = det
        self.groups = [GROUP[links[0][0].rsplit("_", 1)[0]] for links in traci.trafficlight.getControlledLinks(TL)]
        self.log = []
        self.plan = []                         # noch zu schaltende Zwischenphasen: (Zustand, Dauer)
        self.begin_green(0, 0.0)

    def state(self, green, yellow=""):
        return "".join("G" if g in green else "y" if g in yellow else "r" for g in self.groups)

    def usable(self, g):                       # Nachfrage vorhanden und mindestens eine Ausfahrt frei
        return self.det.vehicles(g) > 0 and not all(self.det.exit_full(x) for x in EXIT[g])

    def begin_green(self, phase, now):
        self.phase, self.t0 = phase, now
        need = max(self.det.vehicles(g) for g in CORE[phase]) if now > 0 else 0
        self.target = min(max(START_LOSS + HEADWAY * need, MIN_GREEN), MAX_GREEN[phase])
        traci.trafficlight.setRedYellowGreenState(TL, self.state(PHASES[phase]))

    def next_phase(self):
        for k in (1, 2):
            p = (self.phase + k) % 3
            if any(self.usable(g) for g in CORE[p]):
                return p
        return None

    def step(self, now):
        if self.plan:                          # Gelb / Allrot laeuft
            if now >= self.until - 1e-6:
                self.plan.pop(0)
                if self.plan:
                    self.until = now + self.plan[0][1]
                    traci.trafficlight.setRedYellowGreenState(TL, self.plan[0][0])
                else:
                    self.begin_green(self.target_phase, now)
            return
        t = now - self.t0
        if t < MIN_GREEN:
            return
        nxt = self.next_phase()
        if nxt is None:
            return
        served = [g for g in CORE[self.phase] if self.usable(g)]
        if served and t < MAX_GREEN[self.phase] and (t < self.target or any(self.det.approaching(g) for g in served)):
            return
        reason = "leer/voll" if not served else "max" if t >= MAX_GREEN[self.phase] else "luecke"
        self.log.append([round(self.t0, 1), self.phase + 1, round(t, 1), reason])
        old, new = PHASES[self.phase], PHASES[nxt]
        keep = "".join(g for g in old if g in new)
        self.target_phase = nxt
        self.plan = [(self.state(keep, old), YELLOW), (self.state(keep), ALL_RED)]
        self.until = now + YELLOW
        traci.trafficlight.setRedYellowGreenState(TL, self.plan[0][0])


class Gate:
    """Haelt den Gegenverkehr kurz an, wenn sich die Linksabbieger zur Herzogstrasse stauen."""

    def __init__(self):
        self.inn = [links[0][0].rsplit("_", 1)[0] for links in traci.trafficlight.getControlledLinks(GATE_TL)]
        self.foes = traci.trafficlight.getControlledLinks(GATE_TL)
        self.mode, self.t0, self.log = "frei", -GATE_PAUSE, []
        self.show("G")

    def show(self, gated):                     # g = Vortritt beachten; Linksabbieger und Herzogstrasse sind immer wartepflichtig
        minor = lambda k, e: e.startswith("Q_") or self.foes[k][0][0] == GATE_LEFT
        traci.trafficlight.setRedYellowGreenState(
            GATE_TL, "".join(gated if e == GATE_IN else "g" if minor(k, e) else "G" for k, e in enumerate(self.inn)))

    def step(self, now):
        t, queue = now - self.t0, traci.lane.getLastStepHaltingNumber(GATE_LEFT)
        if self.mode == "frei" and t >= GATE_PAUSE and queue >= GATE_ON:
            self.mode, self.t0 = "gelb", now
            self.show("y")
        elif self.mode == "gelb" and t >= YELLOW:
            self.mode, self.t0 = "rot", now
            self.show("r")
        elif self.mode == "rot" and t >= GATE_MIN and (traci.lane.getLastStepVehicleNumber(GATE_LEFT) == 0 or t >= GATE_MAX):
            self.log.append([round(self.t0, 1), round(t, 1)])
            self.mode, self.t0 = "frei", now
            self.show("G")


def run(seed, control="adaptive", gui=False):
    out = OUT / f"{control}_seed{seed}"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "meandata.add.xml").write_text('<additional><edgeData id="edges" file="edgedata.xml" period="900" excludeEmpty="true"/></additional>\n')
    traci.start(["sumo-gui" if gui else "sumo", "-c", str(HERE / "Configuration.sumocfg"), "--seed", str(seed),
                 "--additional-files", f"{HERE / 'AdditionalFiles.xml'},{out / 'meandata.add.xml'}",
                 "--tripinfo-output", str(out / "tripinfo.xml"), "--tripinfo-output.write-unfinished", "true",
                 "--summary-output", str(out / "summary.xml"), "--log", str(out / "sumo.log")],
                stdout=open(os.devnull, "w"))
    det = Detectors()
    ctrl = AdaptiveControl(det) if control == "adaptive" else None
    gate = Gate() if GATE_TL in traci.trafficlight.getIDList() else None
    end, queues, n = traci.simulation.getEndTime(), [], 0
    while traci.simulation.getTime() < end:
        traci.simulationStep(traci.simulation.getTime() + CONTROL_STEP)
        now = traci.simulation.getTime()
        if ctrl:
            ctrl.step(now)
        if gate:
            gate.step(now)
        n += 1
        if n % 10 == 0:                        # alle 10 s: haltende Fahrzeuge je Signalgruppe
            queues.append([now] + [det.halting(g) for g in "ABCDEFG"])
    traci.close()
    with open(out / "queues.csv", "w", newline="") as f:
        csv.writer(f).writerows([["time", *"ABCDEFG"]] + queues)
    if ctrl:
        with open(out / "signal_log.csv", "w", newline="") as f:
            csv.writer(f).writerows([["start", "phase", "gruen_s", "ende"]] + ctrl.log)
    if gate:
        with open(out / "gate_log.csv", "w", newline="") as f:
            csv.writer(f).writerows([["start", "rot_s"]] + gate.log)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--control", choices=["adaptive", "fixed"], default="adaptive")
    ap.add_argument("--gui", action="store_true")
    a = ap.parse_args()
    print("Outputs:", run(a.seed, a.control, a.gui))
