"""Counts 2025 against the national model NPVM at the seven stations, 07:00 to 08:00: writes npvm_station_ratio.csv.
NPVM volumes are two-way per link, separated carriageways are added. Links were matched by distance and road direction."""
import csv, os
H = os.path.dirname(os.path.abspath(__file__)); LINK = {"1004": ["1059022"], "1047": ["1113166"], "1389": ["899658"], "1392": ["1281462", "1228722"], "1624": ["1021258"], "3011": ["67676"], "3050": ["1067150"]}
N = {r["nr"]: float(r["msp_fzg"]) for r in csv.DictReader(open(os.path.join(H, "npvm_links.csv")))}; C, S = {}, {}
for r in csv.DictReader(open(os.path.join(H, "../demand_data/counts_2025_dwv.csv"))): C[r["station"]] = C.get(r["station"], 0) + float(r["h07"]); S[r["station"]] = r["street"]
with open(os.path.join(H, "npvm_station_ratio.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["station", "street", "npvm_links", "counted_07_08", "npvm_07_08", "ratio"]); a = b = 0
    for s, l in LINK.items(): n = sum(N[x] for x in l); a += C[s]; b += n; w.writerow([s, S[s], " ".join(l), round(C[s]), round(n), round(C[s]/n, 2)])
    w.writerow(["all", "", "", round(a), round(b), round(a/b, 2)]); print(round(a/b, 2))
