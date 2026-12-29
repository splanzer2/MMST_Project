"""Vehicle type shares per entrance (input of the demand) and simulated numbers: python make_vehicle_types.py [run folder ...]"""
import csv, os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", ".."); SRC = {"A1R": "station 1392 direction 1", "MUE": "station 1047 direction 2", "HBS": "station 1389 direction 2", "BUC": "station 1624, no measured share, mean 4.3 % of the stations"}
s = open(os.path.join(R, "simulation_models/scenario_1_model/Demand.xml")).read(); kind = {r["zone"]: r["kind"] for r in csv.DictReader(open(os.path.join(R, "demand_model_data/entrance_and_exit_definitions/zones.csv")))}
N = collections.Counter()
for o in sys.argv[1:]:
    for i, t in re.findall(r'<tripinfo id="([^"]+)".*?vType="([^"]+)"', open(o + "/tripinfo.xml").read()): N[i.split("_")[0], t] += 1/len(sys.argv[1:])
with open(os.path.join(H, "vehicle_types.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["entrance", "share_cars_pw", "share_trucks_lw", "source", "simulated_cars_0545_0900", "simulated_trucks_0545_0900"])
    for z, a, b in re.findall(r'id="mix_(\w+)" vTypes="pw lw" probabilities="([\d.]+) ([\d.]+)"', s): w.writerow([z, a, b, SRC.get(z, "assumption 4 % for uncounted gates" if kind[z] == "gate" else "assumption 2 % for neighbourhood accesses"), round(N[z, "pw"]), round(N[z, "lw"])])
p, l = (sum(v for (z, t), v in N.items() if t == k) for k in ("pw", "lw")); print("cars", round(p), "trucks", round(l), "share", round(l/max(p+l, 1), 4))
