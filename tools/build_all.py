"""Builds the scenario folders from the raw inputs: python build_all.py [--variants]. Scenarios 1 to 3 go to simulation_models/, the variants 4 to 15 to simulation_models/variants/"""
import json
from build_scenario import *
import webster as W
MODELS = os.path.join(ROOT, "simulation_models"); NS = os.path.join(MODELS, "network_source")
SCEN = {1: ("Base", "current situation, actuated signals", "-"), 2: ("Max-pressure", "max-pressure control at all 9 signal controllers of the network", "TraCI"), 3: ("Gais metering", "ramp metering control (ALINEA) at two entries of the roundabout Gais", "TraCI"),
        4: ("Gais bypass", "right-turn bypass Industriestrasse > Buchserstrasse", "infrastructure"), 5: ("Webster fixed time", "Webster splits, common 80 s cycle, green wave on the main axis", "signal plan"), 6: ("Retimed actuated", "actuated control with Webster-based maximum greens and shorter gaps", "signal plan"),
        7: ("Self-organising", "Gershenson type self-organising signals", "TraCI"), 8: ("Gating", "PI perimeter control of the Aaretalstrasse inflow", "TraCI"), 9: ("30 km/h centre", "speed limit 30 km/h in the centre", "speed"),
        10: ("Route guidance", "30 % of the drivers reroute every 2 min on live travel times", "ITS"), 11: ("Max-pressure + simple metering", "scenario 2 and variant 13 combined", "TraCI"), 12: ("Max-pressure + bypass", "scenario 2 and variant 4 combined", "TraCI + infrastructure"),
        13: ("Gais simple metering", "queue-actuated on/off metering of two roundabout entries", "TraCI"),
        14: ("Max-pressure incl. Gais", "scenario 2 with the roundabout Gais as tenth, coordinated max-pressure controller", "TraCI"), 15: ("Max-pressure + ALINEA", "scenarios 2 and 3 combined", "TraCI")}
MAIN = (1, 2, 3)
HEAD = '''"""Scenario {k}: {d}. Run: python RunSimulation.py --seed 1 [--gui] [--libsumo]"""
import os, sys
SCEN_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(SCEN_DIR, {up}"common"))
from controllers import *

def make(S, net):
    return [{c}]

if __name__ == "__main__": main(SCEN_DIR, make)
'''
MP = 'MaxPressure(S, net, k) for k in ("KP", "FE", "TR", "SD", "PO", "AA", "GI", "ME", "IR")'
ALINEA_LOOPS = (("al_ind", "1288179076_0", -60), ("al_hbs", "-329745833_0", 20), ("al_buc", "-1383642522_1", 20))
OLD, NEW = "1382590069 4732926#6 1383642511 1383642510", "BYP"
def offsets(net, greens, C):
    """green wave Aaretalstrasse > Kreuzplatz > Laurenzenvorstadt/Feerstrasse: offset = travel time at 45 km/h from the AA signal"""
    d = {"AA": 0, "KP": 395, "FE": 660, "TR": 715}; return {k: int(round(v/12.5)) % C for k, v in d.items()}
def fixed(net, m, C=80, me=40):
    g = {}
    for k in signals.STAGES:
        a, c, Y = W.webster(net, m, k); L = c - sum(a); mins = [x for _, x, _ in signals.STAGES[k]]; r = [max(x*(C-L)/sum(a), mn) for x, mn in zip(a, mins)]
        while sum(int(round(x)) for x in r) > C - L: r[max(range(len(r)), key=lambda i: r[i])] -= 1
        r = [int(round(x)) for x in r]; r[max(range(len(r)), key=lambda i: r[i])] += C - L - sum(r); g[k] = r
    o = offsets(net, g, C); o["ME"] = me; return "\n".join(signals.program(net, k, greens=g[k], kind="static", pid="webster", offset=o.get(k, 0)) for k in signals.STAGES)
def retimed(net, m):
    out = []
    for k in signals.STAGES:
        g, c, Y = W.webster(net, m, k); mx = [max(int(1.4*x), mn + 4) for x, (_, mn, _) in zip(g, signals.STAGES[k])]; out.append(signals.program(net, k, greens=mx, kind="actuated", pid="retimed", params={"max-gap": "2.0"}))
    return "\n".join(out)
def meter_tls(net):
    out = []
    for t in ("2215465379", "8440238672"):
        n = len({i for a, b, i in net.getTLS(t).getConnections()}); out.append(f'    <tlLogic id="{t}" type="static" programID="meter_off" offset="0"><phase duration="90" state="{"G"*n}"/></tlLogic>')
    return "\n".join(out)
def loops(net):
    """induction loops of the ALINEA control in scenario 3; positions in metres from the start of the lane, negative from its end"""
    return "\n".join(["    <!-- control detectors: occupancy on Industriestrasse, queue override at both metered entries -->"] + [f'    <inductionLoop id="{i}" lane="{l}" pos="{p}" period="900" file="detectors.xml"/>' for i, l, p in ALINEA_LOOPS])
def main(variants=False):
    m = E.Model(); m.load(os.path.join(E.HERE, "od_final")); p = json.load(open(os.path.join(ROOT, "simulation_analysis/results/calibrated_params.json")))
    for k, (name, d, typ) in SCEN.items():
        if k not in MAIN and not variants: continue
        f = os.path.join(MODELS, "" if k in MAIN else "variants", f"scenario_{k}_model"); nf = {3: "meter", 14: "meter", 15: "meter", 11: "meter", 13: "meter", 4: "bypass", 12: "bypass", 9: "t30"}.get(k); nf = os.path.join(NS, f"Network_{nf}.net.xml") if nf else None
        tls = None
        if k == 5: tls = lambda net: fixed(net, m)
        if k == 6: tls = lambda net: retimed(net, m)
        if k in (3, 11, 13, 14, 15): tls = lambda net: base_tls(net) + "\n" + meter_tls(net)
        scenario(f, m, p, tls=tls, netfile=nf, extra=loops(None) if k in (3, 15) else "", meta=f"scenario {k}: {name}, calibrated parameters")
        if k in (4, 12): q = os.path.join(f, "Demand.xml"); s = open(q).read(); assert OLD in s; open(q, "w").write(s.replace(OLD, NEW))
        if k == 10:
            q = os.path.join(f, "Configuration.sumocfg"); s = open(q).read(); open(q, "w").write(s.replace("    <random_number>", '    <routing><device.rerouting.probability value="0.3"/><device.rerouting.period value="120"/><device.rerouting.adaptation-interval value="30"/><device.rerouting.adaptation-steps value="10"/></routing>\n    <random_number>'))
        c = {2: "*[" + MP + "]", 3: "AlineaMeter(S, net)", 13: "RoundaboutMeter(S, net)", 7: "*[" + MP.replace("MaxPressure", "SOTL") + "]", 8: "Gating(S, net)", 11: "*[" + MP + "], RoundaboutMeter(S, net)", 12: "*[" + MP + "]", 14: "*[" + MP + "], GaisPressure(S, net)", 15: "*[" + MP + "], AlineaMeter(S, net)"}.get(k)
        r = os.path.join(f, "RunSimulation.py")
        if c: open(r, "w").write(HEAD.format(k=k, d=d, c=c, up='"..", ' if k in MAIN else '"..", "..", '))
        elif os.path.exists(r): os.remove(r)
if __name__ == "__main__": main("--variants" in sys.argv)
