"""Scenario 3: ramp metering control (ALINEA) at two entries of the roundabout Gais. Run: python RunSimulation.py --seed 1 [--gui] [--libsumo]"""
import os, sys
SCEN_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(SCEN_DIR, "..", "common"))
from controllers import *

def make(S, net):
    return [AlineaMeter(S, net)]

if __name__ == "__main__": main(SCEN_DIR, make)
