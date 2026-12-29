"""Flow based signal timing: Webster green split and cycle per intersection from the assigned 07-08 link flows, offsets for the main axis."""
from simlib import *
SAT = {"straight": 1800, "turn": 1650, "gradient": 1600}       # veh/h/lane; 1600 on the ramp Gais > Kreuzplatz (canton, VM Region Aarau 2019, p. 20)
def movement_flows(m, h="07"):
    F = {}
    for T, od in zip(m.T[h], m.od):
        for p, s in zip(m.paths[od], m.share[od]):
            for a, b in zip(p, p[1:]): F[a, b] = F.get((a, b), 0) + T*s
    return F
def webster(net, m, key, cmin=50, cmax=100, growth=1.0):
    F = movement_flows(m); _, c = signals.controlled(net, key); st = signals.states(net, key); lanes = {}
    for i, mv in c.items(): lanes.setdefault(mv, []).append(i)
    y = {mv: growth*F.get(mv, 0)/(len(v)*(1600 if mv[0] == "165784446" else 1750)) for mv, v in lanes.items()}; n = len(st); L = n*(signals.YELLOW + signals.ALLRED); mins = [a for _, a, _ in signals.STAGES[key]]
    act = {mv: [j for j in range(n) if st[j][v[0]] in "Gg"] for mv, v in lanes.items()}
    import numpy as np; from scipy.optimize import linprog
    # smallest total green ratio so that every movement gets y_i <= 0.9 * (sum of its stage ratios)
    A = [[-1.0 if j in act[mv] else 0 for j in range(n)] for mv in lanes]; b = [-y[mv]/.9 for mv in lanes]; r = linprog([1]*n, A_ub=A, b_ub=b, bounds=[(.03, 1)]*n); Y = r.x.sum()
    C = min(cmax, max(cmin, (1.5*L + 5)/max(1 - Y, .1))); g = r.x/Y*(C - L); g = np.maximum(np.round(g), mins); return [int(x) for x in g], int(sum(g) + L), float(Y)
