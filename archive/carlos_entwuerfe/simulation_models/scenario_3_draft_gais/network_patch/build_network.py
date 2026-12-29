"""Baut Network.net.xml fuer Szenario 3 aus dem Netz von Szenario 2.
Aufruf: python build_network.py [--pocket] [--no-signal] [--out DATEI]    (braucht netconvert im PATH)
  pocket (getestet, nicht verwendet): Kreiselausfahrt Gais -> Hintere Bahnhofstrasse zweispurig, Linksabbiegespur Herzogstrasse dadurch laenger
  signal: Dosierampel am Knoten Herzogstrasse (geschaltet von RunSimulation.py)"""
import argparse
import subprocess
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--pocket", action="store_true")
ap.add_argument("--no-signal", action="store_true")
ap.add_argument("--out", default=str(P.parent / "Network.net.xml"))
a = ap.parse_args()
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    args = ["netconvert", "-s", str(P.parents[1] / "scenario_2_draft_adaptive" / "Network.net.xml"), "--offset.disable-normalization", "--no-turnarounds", "-o", a.out]
    if a.pocket:
        (t / "p.edg.xml").write_text('<edges><edge id="165547081" numLanes="2"/><edge id="614114044" numLanes="2"/></edges>')
        (t / "p.con.xml").write_text("""<connections>
    <connection from="4732926#0" to="165547081" fromLane="0" toLane="0"/>
    <connection from="4732926#0" to="165547081" fromLane="0" toLane="1"/>
    <connection from="4732926#0" to="4732926#1" fromLane="0" toLane="0"/>
    <connection from="165547081" to="614114044" fromLane="0" toLane="0"/>
    <connection from="165547081" to="614114044" fromLane="1" toLane="1"/>
    <connection from="1382590073" to="614114044" fromLane="0" toLane="0"/>
    <connection from="1382590073" to="614114044" fromLane="0" toLane="1"/>
    <delete from="614114044" to="294875374"/>
    <connection from="614114044" to="294875374" fromLane="0" toLane="0"/>
    <connection from="614114044" to="294875374" fromLane="1" toLane="1"/>
    <connection from="614114044" to="329745830" fromLane="1" toLane="0"/>
</connections>""")
        args += ["-e", str(t / "p.edg.xml"), "-x", str(t / "p.con.xml")]
    if not a.no_signal:
        (t / "s.nod.xml").write_text('<nodes><node id="1770849307" type="traffic_light" tl="Herzogstrasse"/></nodes>')
        args += ["-n", str(t / "s.nod.xml")]
    r = subprocess.run(args, capture_output=True, text=True)
    print(r.stderr[-1500:])
    r.check_returncode()
