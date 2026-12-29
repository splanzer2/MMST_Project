"""Step 2: perimeter.osm -> Network.net.xml with netconvert.

Large intersections that OSM splits into many nodes are joined explicitly (JOIN), each gets exactly one signal controller.
Lane-to-lane connections of the central intersection are written to patch.con.xml, all other turn restrictions come from OSM.
Signal programs: see signals.py.  Usage: python build_network.py [output.net.xml]
"""
import os, subprocess, sys
import sumolib, sumo
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("SUMO_HOME", sumo.SUMO_HOME)
JOIN = {  # signalised intersections: OSM nodes that belong to one physical intersection
 "KP": ("Kreuzplatz", "30173215 304124363 304124369 1034470857 1034470862 10287833583 12810567414 1773338745"),
 "TR": ("Tellirain / Poststrasse", "30173181 1773352379"),
 "FE": ("Laurenzenvorstadt / Feerstrasse", "1773338818 30173247"),
 "IN": ("Anschluss Rohr north", "12800509129 29863691 29864146 12800509133"),
 "IS": ("Anschluss Rohr south", "12800509127 1916917755 29864147 12800509128"),
 "AA": ("Aaretalstrasse / Rohrerstrasse", "1789977301 29973030")}
SINGLE = {"SD": ("Schwanennest", "1773338881"), "PO": ("Bahnhofstrasse / Poststrasse", "484265466"), "GI": ("Tellistrasse / Girixweg", "1788501083"), "ME": ("Aaretalstrasse exit / Hauptstrasse Rohr", "29863687")}

def nc(*a):
    r = subprocess.run([sumolib.checkBinary("netconvert"), *a], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-3000:])
    return r.stderr

def main(out):
    T = os.path.join(os.environ["SUMO_HOME"], "data", "typemap")
    p = lambda f: os.path.join(HERE, f)
    allj = [n for _, s in JOIN.values() for n in s.split()] + [s for _, s in SINGLE.values()]
    with open(p("patch.nod.xml"), "w") as f:
        f.write("<nodes>\n")
        for k, (name, s) in JOIN.items(): f.write(f'    <!-- {name} -->\n    <join id="{k}" nodes="{s}" type="traffic_light"/>\n')
        f.write("</nodes>\n")
    base = ["--type-files", f"{T}/osmNetconvert.typ.xml,{T}/osmNetconvertUrbanDe.typ.xml", "--geometry.remove", "--roundabouts.guess", "--junctions.join", "--junctions.join-dist", "15",
        "--osm.turn-lanes", "--osm.lane-access", "--keep-edges.by-vclass", "passenger", "--remove-edges.isolated", "--no-turnarounds.except-deadend",
        "--junctions.corner-detail", "5", "--output.street-names", "--proj.utm", "--tls.default-type", "static", "--tls.guess-signals", "false"]
    w = nc("--osm-files", p("perimeter.osm"), "--node-files", p("patch.nod.xml"), "--tls.set", ",".join(s for _, s in SINGLE.values()), "--junctions.join-exclude", ",".join(allj), *base, "-o", p("stage1.net.xml"))
    open(p("netconvert.log"), "w").write(w)
    with open(p("patch.con.xml"), "w") as f:
        f.write('<connections>\n    <!-- Kreuzplatz, Bahnhofstrasse: right lane to Buchserstrasse, middle to Rohrerstrasse, left to Laurenzenvorstadt -->\n')
        for l, t, tl in ((0, "-48922761", 0), (1, "90774661", 0), (2, "30240290", 1)): f.write(f'    <connection from="30240192" to="{t}" fromLane="{l}" toLane="{tl}"/>\n')
        f.write('    <connection from="89178171" to="-48922761" fromLane="0" toLane="0"/>\n')
        # Anschluss Rohr north: the ramp turns left into the two western southbound lanes, the outer one continues to Neubuchsstrasse
        f.write('    <delete from="181255294" to="1382581757" fromLane="0" toLane="1"/>\n    <delete from="181255294" to="1382581757" fromLane="1" toLane="2"/>\n    <connection from="181255294" to="1382581757" fromLane="0" toLane="0"/>\n    <connection from="181255294" to="1382581757" fromLane="1" toLane="1"/>\n    <connection from="181255294" to="181255334" fromLane="0" toLane="0"/>\n')
        f.write('    <delete from="89178171" to="90774661"/>\n    <delete from="33116838" to="1382590069"/>\n    <delete from="30240192" to="90774661" fromLane="0" toLane="0"/>\n')   # not allowed on site
        f.write("</connections>\n")
    with open(p("patch2.nod.xml"), "w") as f:      # both halves of the Rohr interchange share one controller (32 m storage in between)
        f.write('<nodes>\n    <node id="IN" type="traffic_light" tl="IR"/>\n    <node id="IS" type="traffic_light" tl="IR"/>\n</nodes>\n')
    args = ["-s", p("stage1.net.xml"), "-n", p("patch2.nod.xml"), "-o", out, "--no-turnarounds.except-deadend", "--junctions.corner-detail", "5","--output.street-names", "-x", p("patch.con.xml")]
    open(p("netconvert.log"), "a").write(nc(*args))
    s = open(out, encoding="utf-8").read(); open(out, "w", encoding="utf-8").write(s[:s.index("<!--")].rstrip() + "\n" + s[s.index("-->")+3:].lstrip())      # header with local paths
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Network.net.xml"))
