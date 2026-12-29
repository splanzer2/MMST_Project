"""Step 1: cut the raw OSM extract to the study perimeter.

* motorway ... tertiary roads inside PERIMETER are kept completely (cut at the polygon border)
* side streets are reduced to stubs of at most STUB m at their real junction with a main road.
  Every stub end is a source/sink for neighbourhood traffic (stubs.csv).
"""
import csv, math, os
import xml.etree.ElementTree as ET
from shapely.geometry import Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__))
STUB = 70.0
PERIMETER = [(8.0465,47.3962),(8.0465,47.3949),(8.0495,47.3949),(8.0493,47.3937),(8.0461,47.3930),(8.0461,47.3903),(8.0475,47.3906),
 (8.0487,47.38985),(8.0550,47.3908),(8.0615,47.3898),(8.0620,47.3905),(8.0700,47.3915),(8.0730,47.3938),(8.0735,47.3960),(8.0775,47.3965),
 (8.0775,47.3980),(8.0745,47.4005),(8.0690,47.4032),(8.0660,47.4032),(8.0550,47.3990),(8.0500,47.3975)]
MAIN = {c + s for c in ("motorway","trunk","primary","secondary","tertiary") for s in ("", "_link")}
DROP = {"Rössligutstrasse"}   # ends inside the Kreuzplatz signal area, its traffic is assigned to neighbouring stubs
SIDE = {"residential","unclassified","living_street"}

# Bahnhofstrasse approach of the Kreuzplatz: OSM draws the three turning lanes as three separate ways over the last 40 m.
# They are merged into one three-lane approach, the turning lanes are set in patch.con.xml.
MERGE = {"30240192": "332285457"}; REMOVE = {"26187720", "332285457", "27692966", "327335621", "89178170", "337468638"}

def dist(a, b):
    k = math.cos(math.radians(47.39)) * 111320
    return math.hypot((a[0]-b[0])*k, (a[1]-b[1])*111200)

def main():
    root = ET.parse(os.path.join(HERE, "aarau.osm")).getroot()
    ways = {w.get("id"): w for w in root.iter("way")}
    for a, b in MERGE.items():
        for x in list(ways[b].iter("nd"))[1:]: ET.SubElement(ways[a], "nd", ref=x.get("ref"))
    for r in REMOVE: root.remove(ways[r])
    xy = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
    node_el = {n.get("id"): n for n in root.iter("node")}
    poly = Polygon(PERIMETER)
    inside = {i: poly.contains(Point(p)) for i, p in xy.items()}
    out_ways, main_nodes, deg = [], set(), {}
    side = []
    new_nodes, nid = {}, 900000000001
    for w in root.iter("way"):
        t = {x.get("k"): x.get("v") for x in w.iter("tag")}
        refs = [x.get("ref") for x in w.iter("nd")]
        h = t.get("highway")
        if h in MAIN and "lanes" not in t:      # untagged: one lane per direction (checked on SWISSIMAGE), Feerstrasse has two marked lanes
            t["lanes"] = "2" if t.get("oneway") != "yes" and t.get("junction") != "roundabout" else "1"
            if t.get("name") == "Feerstrasse": t["lanes"] = "2"
        if t.get("oneway") != "yes" and t.get("bus:lanes") == "designated|yes|yes":   # two-way road: the bus lane belongs to the backward direction
            for k in ("bus:lanes", "bicycle:lanes", "vehicle:lanes"): t.pop(k, None)
            t["bus:lanes:backward"] = "yes|designated"; t["vehicle:lanes:backward"] = "yes|no"
        if h in MAIN:
            seg = []           # longest inside run, plus one node outside so the road reaches the border
            runs = []
            for i, r in enumerate(refs):
                if inside[r]: seg.append(i)
                elif seg: runs.append(seg); seg = []
            if seg: runs.append(seg)
            for k, s in enumerate(runs):
                if len(s) < 2: continue
                out_ways.append((w.get("id") if k == 0 else w.get("id") + f"{k}", [refs[i] for i in s], t)); main_nodes.update(refs[i] for i in s)
        elif h in SIDE and t.get("access") not in ("no","private") and t.get("motor_vehicle") not in ("no","private","destination;no") and t.get("vehicle") != "no":
            side.append((w.get("id"), refs, t))
    adj = {}
    for wid, refs, t in side:
        for i, r in enumerate(refs): adj.setdefault(r, []).append((wid, refs, t, i))
    stubs = []
    for r in sorted(main_nodes):
        for wid0 in dict.fromkeys(q[0] for q in adj.get(r, [])):
            for step in (1, -1):
                wid, refs, t, i = [q for q in adj[r] if q[0] == wid0][0]; step0 = step
                path, L, j = [r], 0.0, i
                while 0 <= j + step < len(refs) and L < STUB:
                    a, b = refs[j], refs[j+step]; d = dist(xy[a], xy[b])
                    if b in main_nodes:             # link between two main roads: keep less than half
                        d *= .4; mid = tuple(xy[a][q] + .4*(xy[b][q]-xy[a][q]) for q in (0,1)); L += d
                        i_ = str(nid); nid += 1; new_nodes[i_] = mid; path.append(i_); break
                    if L + d > STUB:
                        f = (STUB - L)/d; mid = tuple(xy[a][q] + f*(xy[b][q]-xy[a][q]) for q in (0,1))
                        i_ = str(nid); nid += 1; new_nodes[i_] = mid; path.append(i_); L = STUB; break
                    L += d; path.append(b); j += step
                    if (j == 0 or j == len(refs)-1) and 18 <= L < STUB:      # way ends early: continue on the next way with the same name
                        nx = [q for q in adj.get(b, []) if q[0] != wid and q[2].get("name") == t.get("name") and t.get("name") and q[2].get("oneway") == t.get("oneway") and q[3] in (0, len(q[1])-1)
                              and (q[2].get("oneway") != "yes" or (q[3] == 0) == (step == 1))]
                        if len(nx) == 1:
                            wid, refs, _, j = nx[0]; step_ = 1 if j == 0 else -1
                            if t.get("oneway") == "yes": step_ = step
                            step = step_
                if len(path) < 2 or L < 18 or t.get("name") in DROP: continue
                ow = t.get("oneway") == "yes" or t.get("junction") == "roundabout"
                p = path if step0 == 1 else path[::-1]
                sid = str(910000000 + len(stubs))
                tt = {k: v for k, v in t.items() if k in ("highway","name","oneway","maxspeed","lanes")}
                out_ways.append((sid, p, tt))
                e = new_nodes.get(path[-1]) or xy[path[-1]]
                stubs.append(dict(way=sid, osm_way=wid0, name=t.get("name",""), highway=t["highway"], main_node=r, end_node=path[-1], lon=round(e[0],6), lat=round(e[1],6),
                    length=round(L), source=int((not ow) or step0 == -1), sink=int((not ow) or step0 == 1)))
    used = {n for _, r, _ in out_ways for n in r}
    new = ET.Element("osm", version="0.6", generator="prepare_osm.py")
    for n in root.iter("node"):
        if n.get("id") in used:
            for x in [x for x in n.iter("tag") if x.get("v") == "traffic_signals"]: n.remove(x)   # signals are defined explicitly in build_network.py
            new.append(n)
    for i, p in new_nodes.items():
        if i in used: ET.SubElement(new, "node", id=i, lon=f"{p[0]:.7f}", lat=f"{p[1]:.7f}", version="1")
    ids = set()
    for i, refs, t in out_ways:
        e = ET.SubElement(new, "way", id=i, version="1"); ids.add(i)
        for x in refs: ET.SubElement(e, "nd", ref=x)
        for k, v in t.items(): ET.SubElement(e, "tag", k=k, v=v)
    for r in root.iter("relation"):
        if any(x.get("v") == "restriction" for x in r.iter("tag")) and all((m.get("ref") in ids) if m.get("type") == "way" else (m.get("ref") in used) for m in r.iter("member")): new.append(r)
    ET.ElementTree(new).write(os.path.join(HERE, "perimeter.osm"), encoding="utf-8", xml_declaration=True)
    with open(os.path.join(HERE, "stubs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, stubs[0].keys()); w.writeheader(); w.writerows(stubs)
    print(len(out_ways), "ways,", len(stubs), "stubs")
if __name__ == "__main__": main()
