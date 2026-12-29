"""Signal programs. Real plans of Aarau are not public, so the stage plans below are assumptions based on conflict-free stages,
3 s yellow and 2 s all-red (usual Swiss values at 50 km/h) and minimum greens that cover the pedestrian crossings.
STAGES[tls] = list of (max green, min green, [(from, to), ...]); '*' matches all targets, a trailing 'g' marks a permissive (yielding) movement.
"""
import os, sys
import sumolib
YELLOW, ALLRED = 3, 2
KP_NE, KP_SE, KP_SW, KP_NW = "41529240", "165784446", "30240192", "89178171"
STAGES = {
 "KP": [(34, 12, [(KP_NE, "*"), (KP_SW, "90774661"), (KP_SW, "-48922761")]),
        (26, 12, [(KP_SE, "*"), (KP_NW, "*")]),
        (12, 8,  [(KP_SW, "30240290"), (KP_SW, "-48922761"), (KP_SE, "90774661")])],
 "FE": [(45, 12, [("1383642504", "*")]), (20, 8, [("277031053", "*"), ("1383642504", "336744937")])],
 "TR": [(35, 10, [("1383642506", "*")]), (18, 8, [("-1495374582#0", "*")]), (15, 7, [("910000002", "*")])],
 "SD": [(40, 10, [("165805764", "*")]), (35, 10, [("165805768", "*")])],
 "PO": [(45, 15, [("-283215962", "*"), ("331268575#1", "*")]), (20, 8, [("37721792", "*")])],
 "AA": [(60, 15, [("396925742", "*"), ("326801296", "*")]), (12, 6, [("274133841", "*")])],
 "GI": [(45, 15, [("167455307", "*g"), ("277031059", "*")]), (15, 8, [("-910000006", "*")])],
 "ME": [(40, 12, [("26190269", "*")]), (15, 8, [("90122980", "*")])],
 "IR": [(25, 8, [("1382581751", "*"), ("1382581754", "*"), ("181255298", "*")]),
        (34, 10, [("181255294", "*"), ("181255298", "*")]),
        (14, 7, [("1382581751", "*"), ("1382581754", "*"), ("4725869", "*"), ("181255298", "346387117")]),
        (12, 7, [("1382581751", "*"), ("1382581754", "*"), ("1383582993", "*")])]}
TLSID = {"SD": "1773338881", "PO": "484265466", "GI": "1788501083", "ME": "29863687"}

def controlled(net, key):
    tls = net.getTLS(TLSID.get(key, key)); out = {}
    for a, b, i in tls.getConnections(): out[i] = (a.getEdge().getID(), b.getEdge().getID())
    return tls, out

def states(net, key):
    """list of green state strings, one per stage"""
    tls, c = controlled(net, key); res = []
    for _, _, mv in STAGES[key]:
        s = []
        for i in range(max(c) + 1):
            f, t = c[i]; ch = "r"
            for a, b in mv:
                perm = b.endswith("g"); bb = b[:-1] if perm else b
                if a == f and bb in ("*", t): ch = "g" if perm else "G"
            s.append(ch)
        res.append("".join(s))
    return res

def program(net, key, greens=None, kind="static", pid="0", offset=0, min_greens=None, params=None):
    st = states(net, key); n = len(st); L = [f'    <tlLogic id="{TLSID.get(key, key)}" type="{kind}" programID="{pid}" offset="{offset}">']
    for k, v in (params or {}).items(): L.append(f'        <param key="{k}" value="{v}"/>')
    for i in range(n):
        mx, mn, _ = STAGES[key][i]; g = greens[i] if greens else mx; nx = st[(i + 1) % n]
        mn = min_greens[i] if min_greens else mn
        ext = f' minDur="{min(mn, g)}" maxDur="{g}"' if kind != "static" else ""
        L.append(f'        <phase duration="{g if kind == "static" else min(mn, g)}"{ext} state="{st[i]}"/>')
        keep = lambda a, b: a in "Gg" and b in "Gg"
        L.append(f'        <phase duration="{YELLOW}" state="{"".join(a if keep(a, b) or a == "r" else "y" for a, b in zip(st[i], nx))}"/>')
        L.append(f'        <phase duration="{ALLRED}" state="{"".join(a if keep(a, b) else "r" for a, b in zip(st[i], nx))}"/>')
    return "\n".join(L + ["    </tlLogic>"])

def write(netfile, out, **kw):
    net = sumolib.net.readNet(netfile, withPrograms=True)
    with open(out, "w") as f: f.write("<additional>\n" + "\n".join(program(net, k, **{a: (b.get(k) if isinstance(b, dict) and a in ("greens", "offset", "min_greens") else b) for a, b in kw.items()}) for k in STAGES) + "\n</additional>\n")
if __name__ == "__main__": write(sys.argv[1], sys.argv[2], kind="actuated", pid="base", params={"max-gap": "3.0", "detector-gap": "2.0"})
