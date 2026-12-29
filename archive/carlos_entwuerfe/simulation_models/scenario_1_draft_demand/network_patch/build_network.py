"""Baut Network.net.xml des Entwurfs: Network_cleaned + Quartieranschluesse + Signalplan Kreuzplatz.
Aufruf: python build_network.py    (braucht SUMO: netconvert im PATH)"""
import subprocess, tempfile, xml.etree.ElementTree as ET
from pathlib import Path

P = Path(__file__).resolve().parent
SRC = P.parents[1] / "network_source" / "Network_cleaned.net.xml"
OUT = P.parent / "Network.net.xml"
TL = "Kreuzplatz"

# Haltelinien: Knoten -> Signalgruppe
STOP = {"10287833591": "A",   # Bahnhofstrasse links (Laurenzenvorstadt)
        "10655919792": "B",   # Bahnhofstrasse geradeaus (Rohrerstrasse)
        "10655919793": "C",   # Bahnhofstrasse rechts (Buchserstrasse)
        "10287833599": "D",   # Laurenzenvorstadt
        "3340773967": "E",    # Buchserstrasse links/geradeaus (Laurenzenvorstadt)
        "12809640705": "F",   # Buchserstrasse rechts (Rohrerstrasse)
        "10287833589": "G"}   # Rohrerstrasse
# Zweite Signale innerhalb des Knotens (Fussgaengerquerungen): ohne eigenes Signal
INNER = ["1773338717", "1773338718", "1773338720", "1773338724", "1773338725",
         "1773338727", "1773338729", "1773338730", "1773338733", "304124350"]
# Konfliktfreie Phasen: (Gruppen, Gruenzeit). ANNAHME: Umlauf 90 s, Aufteilung per Simulation gewaehlt (kein realer Plan).
PHASES = [("CEF", 20), ("DG", 33), ("ABC", 19)]
YELLOW, ALLRED = 3, 3


def netconvert(*args):
    r = subprocess.run(["netconvert", *map(str, args), "--offset.disable-normalization", "--no-turnarounds"],
                       check=True, capture_output=True, text=True)
    return [l for l in r.stderr.splitlines() if "Warning" in l]


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    # 1. Hauptstrassen teilen (nur <split>), danach Quartiere anschliessen
    edg = ET.parse(P / "quarters.edg.xml")
    splits, stubs = ET.Element("edges"), ET.Element("edges")
    for e in edg.getroot():
        (splits if e.find("split") is not None else stubs).append(e)
    ET.ElementTree(splits).write(tmp / "split.edg.xml")
    ET.ElementTree(stubs).write(tmp / "stubs.edg.xml")
    netconvert("-s", SRC, "-e", tmp / "split.edg.xml", "-o", tmp / "0.net.xml")
    netconvert("-s", tmp / "0.net.xml", "-n", P / "quarters.nod.xml", "-e", tmp / "stubs.edg.xml", "-x", P / "quarters.con.xml", "-o", tmp / "1.net.xml")
    # 2. ein gemeinsames Lichtsignal; Rechtsabbieger der Bahnhofstrasse nur ueber die Rechtsabbiegespur
    (tmp / "k.nod.xml").write_text("<nodes>" + "".join(f'<node id="{n}" type="traffic_light" tl="{TL}"/>' for n in STOP)
                                   + "".join(f'<node id="{n}" type="priority"/>' for n in INNER) + "</nodes>")
    (tmp / "k.con.xml").write_text('<connections><delete from="332285457#2" to="89178170#0"/></connections>')
    netconvert("-s", tmp / "1.net.xml", "-n", tmp / "k.nod.xml", "-x", tmp / "k.con.xml", "-o", tmp / "2.net.xml")
    # 3. Phasenplan passend zu den Signalindizes
    root = ET.parse(tmp / "2.net.xml").getroot()
    to = {e.get("id"): e.get("to") for e in root.iter("edge")}
    cons = [c for c in root.iter("connection") if c.get("tl") == TL]
    grp = {int(c.get("linkIndex")): STOP[to[c.get("from")]] for c in cons}
    state = lambda f: "".join(f(grp[i]) for i in range(len(grp)))
    x = [f'<tlLogics><tlLogic id="{TL}" type="static" programID="0" offset="0">']
    for i, (g, dur) in enumerate(PHASES):
        nxt = PHASES[(i + 1) % len(PHASES)][0]
        x.append(f'<phase duration="{dur}" state="{state(lambda s: "G" if s in g else "r")}"/>')
        x.append(f'<phase duration="{YELLOW}" state="{state(lambda s: "G" if s in g and s in nxt else "y" if s in g else "r")}"/>')
        x.append(f'<phase duration="{ALLRED}" state="{state(lambda s: "G" if s in g and s in nxt else "r")}"/>')
    x.append("</tlLogic>")
    x += [f'<connection from="{c.get("from")}" to="{c.get("to")}" fromLane="{c.get("fromLane")}" toLane="{c.get("toLane")}" tl="{TL}" linkIndex="{c.get("linkIndex")}"/>' for c in cons]
    x.append("</tlLogics>")
    (tmp / "k.tll.xml").write_text("\n".join(x))
    for w in netconvert("-s", tmp / "2.net.xml", "-i", tmp / "k.tll.xml", "-o", OUT):
        print(w)
print("geschrieben:", OUT)
