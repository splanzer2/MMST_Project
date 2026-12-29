"""Scenario 3: TraCI control. Run: python RunSimulation.py --seed 1 [--gui]"""
import argparse
import os
import sys

if "SUMO_HOME" in os.environ:
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import traci  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--gui", action="store_true")
    args = ap.parse_args()

    binary = "sumo-gui" if args.gui else "sumo"
    traci.start([binary, "-c", os.path.join(HERE, "Configuration.sumocfg"),
                 "--seed", str(args.seed)])
    step = 0
    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        # TODO: control logic (signal control, ramp metering, VSL, rerouting, ...)
        step += 1
    traci.close()


if __name__ == "__main__":
    main()
