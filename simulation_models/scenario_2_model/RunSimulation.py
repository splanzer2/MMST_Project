"""Scenario 2: max-pressure control at all 9 signal controllers of the network. Run: python RunSimulation.py --seed 1 [--gui] [--libsumo]"""
import os, sys
SCEN_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(SCEN_DIR, "..", "common"))
from controllers import *

def make(S, net):
    return [*[MaxPressure(S, net, k) for k in ("KP", "FE", "TR", "SD", "PO", "AA", "GI", "ME", "IR")]]

if __name__ == "__main__": main(SCEN_DIR, make)
