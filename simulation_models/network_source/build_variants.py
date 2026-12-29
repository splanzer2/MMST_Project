"""Network variants for the solution scenarios, derived from Network.net.xml with patch files (reproducible, no manual editing)."""
import os, subprocess, sys
import sumolib, sumo
os.environ["SUMO_HOME"] = sumo.SUMO_HOME
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, "Network.net.xml")
P = {}
P["bypass"] = dict(edg="""<edges>
    <!-- new right-turn bypass Industriestrasse > Buchserstrasse at the Gais roundabout, about 75 m, joins as second lane -->
    <edge id="BYP" from="cluster_12800567659_12800567664" to="276129376" numLanes="1" speed="11.11" priority="11" name="Bypass Gais" shape="888.6,211.0 876.0,219.5 862.0,226.5 846.0,228.5 830.0,226.5 818.0,228.0 808.0,231.0" spreadType="center"/>
    <edge id="783834332" numLanes="2"/>
</edges>""", con="""<connections>
    <delete from="1383642510" to="783834332" fromLane="0" toLane="0"/>
    <delete from="783834332" to="1383642509" fromLane="0" toLane="1"/>
    <connection from="1288179076" to="BYP" fromLane="0" toLane="0"/>
    <connection from="1288179076" to="1382590069" fromLane="0" toLane="0"/>
    <connection from="BYP" to="783834332" fromLane="0" toLane="0"/>
    <connection from="1383642510" to="783834332" fromLane="0" toLane="1"/>
    <connection from="783834332" to="1383642509" fromLane="0" toLane="0"/>
    <connection from="783834332" to="1383642509" fromLane="1" toLane="1"/>
</connections>""")
P["meter"] = dict(nod="""<nodes>
    <!-- metering signals at the existing pedestrian crossings of two roundabout entries -->
    <node id="2215465379" type="traffic_light"/>
    <node id="8440238672" type="traffic_light"/>
</nodes>""")
P["both"] = dict(nod=P["meter"]["nod"], edg=P["bypass"]["edg"], con=P["bypass"]["con"])
CENTRE = (300, 100, 1060, 700)        # x0, y0, x1, y1 in network coordinates: Bahnhof, Kreuzplatz, Laurenzenvorstadt
def centre_edges():
    n = sumolib.net.readNet(BASE); out = []
    for e in n.getEdges():
        x, y = [sum(p[i] for p in e.getShape())/len(e.getShape()) for i in (0, 1)]; lo, la = n.convertXY2LonLat(x, y)
        if 8.0460 < lo < 8.0590 and 47.3905 < la < 47.3947 and 8.4 < e.getSpeed() < 14: out.append(e.getID())
    return out
def build(name, out):
    a = [sumolib.checkBinary("netconvert"), "-s", BASE, "-o", out, "--no-turnarounds.except-deadend", "--junctions.corner-detail", "5", "--output.street-names", "--no-warnings"]
    if name == "t30": p = dict(edg="<edges>\n" + "\n".join(f'    <edge id="{e}" speed="8.33"/>' for e in centre_edges()) + "\n</edges>")
    else: p = P[name]
    for k, s in p.items():
        f = os.path.join(HERE, f"variant_{name}.{k}.xml"); open(f, "w").write(s + "\n"); a += [{"edg": "-e", "nod": "-n", "con": "-x"}[k], f]
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
if __name__ == "__main__":
    for v in ("bypass", "meter", "both", "t30"): build(v, os.path.join(HERE, f"Network_{v}.net.xml"))
