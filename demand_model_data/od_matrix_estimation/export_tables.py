"""Writes the demand definition tables requested by the deliverables: zones, routes, OD matrices, routes per entry and exit."""
import collections, itertools
from estimate_od import *
m = Model(); m.load(os.path.join(HERE, "od_final")); Z = m.Z; net = m.net
name = lambda r: " > ".join(k for k, _ in itertools.groupby(net.getEdge(e).getName() for e in r) if k)
dep = lambda z, h, i: sum(T for T, o in zip(m.T[h], m.od) if o[i] == z); nr_in, nr_out = collections.Counter(), collections.Counter()
with open(os.path.join(D, "route_definitions/routes.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["from", "to", "alternative", "share", "length_m", "veh_07_08", "streets", "edges"])
    for T, o in zip(m.T["07"], m.od):
        if max(m.T[h][m.od.index(o)] for h in HOURS) < .3: continue      # same thresholds as in Model.write: only simulated routes
        for i, (p, s) in enumerate(zip(m.paths[o], m.share[o])):
            if s < .03: continue
            nr_in[o[0]] += 1; nr_out[o[1]] += 1; w.writerow([*o, i+1, round(s, 3), round(sum(net.getEdge(e).getLength() for e in p)), round(T*s, 2), name(p), " ".join(p)])
with open(os.path.join(D, "entrance_and_exit_definitions/zones.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["zone", "kind", "name", "entry_edge", "exit_edge", "population_2025", "jobs_fte_2023", "npvm_two_way_07", "entries_06", "entries_07", "entries_08", "exits_06", "exits_07", "exits_08", "routes_starting", "routes_ending"])
    for k, z in Z.items(): w.writerow([k, z["kind"], z["name"], z["inn"], z["out"], round(z["pop"]), round(z["jobs"]), z["prior"] or ""] + [round(dep(k, h, i)) for i in (0, 1) for h in HOURS] + [nr_in[k], nr_out[k]])
for h in HOURS:
    with open(os.path.join(HERE, f"od_matrix_{h}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["from\\to"] + list(Z)); T = {o: t for o, t in zip(m.od, m.T[h])}
        for a in Z: w.writerow([a] + [round(T.get((a, b), 0), 1) for b in Z])
print({h: round(m.T[h].sum()) for h in HOURS}, "gates > gates", round(sum(T for T, o in zip(m.T["07"], m.od) if Z[o[0]]["kind"] == Z[o[1]]["kind"] == "gate")), "into zones", round(sum(T for T, o in zip(m.T["07"], m.od) if Z[o[1]]["kind"] == "stub" and Z[o[0]]["kind"] == "gate")), "out of zones", round(sum(T for T, o in zip(m.T["07"], m.od) if Z[o[0]]["kind"] == "stub" and Z[o[1]]["kind"] == "gate")), "inside", round(sum(T for T, o in zip(m.T["07"], m.od) if Z[o[0]]["kind"] == Z[o[1]]["kind"] == "stub")), "routes", sum(nr_in.values()))
fit = m.station_fit(); print("max GEH of the estimate", round(max(geh(v, c) for *_, c, v in fit), 2))
