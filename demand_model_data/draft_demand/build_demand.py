"""Schaetzt die OD-Matrizen 06-09 Uhr aus den Zaehlungen (counts_2025.csv) und schreibt Demand.xml.

Methode: Entropiemaximierung (Furness/IPF, erweitert auf Streckenzaehlungen). Start ist eine
Prior-Matrix; jede Zaehlung skaliert alle Relationen, deren Route ueber die gezaehlte Kante fuehrt.
Zonen ohne Zaehlung (Bahnhofstrasse West, Quartiere) sind frei und ergeben sich aus der Bilanz.
Aufruf: python build_demand.py    (braucht SUMO: duarouter im PATH)
"""
import csv, math, subprocess, tempfile, xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCEN = HERE.parents[1] / "simulation_models" / "scenario_1_draft_demand"
NET = SCEN / "Network.net.xml"
HOURS = ["h06", "h07", "h08"]                # t = 0 entspricht 06:00
LW_DEFAULT = 0.045                           # ANNAHME fuer Zonen ohne Zaehlung

# Zone: (Quellkante, Zielkante, Prior Quelle, Prior Ziel). Zahl = ANNAHME in Fz/h;
# ("Kante", Anteil) = Zaehlwert dieser Kante mal Anteil (< 1, wenn Quartiere zwischen Zaehlstelle und Netzrand liegen).
# Die Schaetzung passt alles an die Zaehlungen an, der Prior bestimmt nur die Aufteilung ungezaehlter Zonen.
Q = lambda name, src=60, dst=100: (f"Q_{name}_in", f"Q_{name}_out", src, dst)
ZONES = {
    "Aaretalstrasse":     ("83105501", "326801297", ("1383558447", 0.75), ("90774661", 0.75)),
    "Nordring":           ("342552525", "-342552525", ("342552525", 1), ("-342552525", 1)),
    "Telli":              ("-398609302", "398609302", ("-4725807", 0.85), ("4725807", 0.85)),
    "Muehlematt":         ("-24513477", "24513477", ("-24513477", 1), ("24513477", 1)),
    "HintBahnhofstr":     ("-784031103", "784031103", ("-784031103", 1), ("784031103", 1)),
    "Buchserstrasse":     ("-E1", "E1", ("-1167955365", 0.85), ("1167955365", 0.85)),
    "BahnhofstrWest":     ("331268575#0", "-331268575#0", 300, 300),
    "QAltstadt":          ("E2", "-E2", 60, 100),
    "QKasernenstrasse":   Q("Kasernenstrasse"),
    "QRauchenstein":      Q("Rauchensteinstrasse"),
    "QHerzogstrasse":     Q("Herzogstrasse"),
    "QNordallee":         Q("Nordallee"),
    "QAdolfFrey":         Q("AdolfFreyStrasse"),
    "QAlteRohrerstrasse": Q("AlteRohrerstrasse", 100, 100),   # Sammelstrasse, daher mehr Verkehr angenommen
    "QRuechligweg":       Q("Ruechligweg"),
    "QIndustrie":         Q("Industrie"),
}
# Vorgabe aus Ortskenntnis, keine Zaehlung: 500 Fz/h Richtung Herzogstrasse 07-08 Uhr.
# 06-07 und 08-09 im gleichen Verhaeltnis erhoeht wie die Spitzenstunde (vorher 147 / 250 / 182).
FIXED = {"Q_Herzogstrasse_out": {"h06": 294, "h07": 500, "h08": 364}}
# Aus der Interimspraesentation uebernommen: kaum Verkehr auf dieser Relation
LOW = {("Aaretalstrasse", "Nordring"): 0.1, ("Nordring", "Aaretalstrasse"): 0.1}


def routes():
    """Schnellste Route je Relation (duarouter, freie Fahrt)."""
    with tempfile.TemporaryDirectory() as tmp:
        trips, out = Path(tmp) / "t.xml", Path(tmp) / "r.xml"
        trips.write_text("<routes>" + "".join(
            f'<trip id="{o}__{d}" depart="0" from="{ZONES[o][0]}" to="{ZONES[d][1]}"/>'
            for o in ZONES for d in ZONES if o != d) + "</routes>")
        subprocess.run(["duarouter", "-n", str(NET), "-r", str(trips), "-o", str(out)], check=True, capture_output=True)
        return {tuple(v.get("id").split("__")): set(v.find("route").get("edges").split())
                for v in ET.parse(out).getroot().iter("vehicle")}


def estimate(rts, counts, h, iters=3000, damp=0.3):
    val = {c["edge"]: float(c[h]) for c in counts}
    val.update({e: float(v[h]) for e, v in FIXED.items()})
    def tot(z, k):
        p = ZONES[z][2 + k]
        return val[p[0]] * p[1] if isinstance(p, tuple) else p
    T = {od: tot(od[0], 0) * tot(od[1], 1) / 4000 * LOW.get(od, 1.0) for od in rts}
    use = {e: [od for od in rts if e in rts[od]] for e in val}
    for _ in range(iters):
        for e, ods in use.items():
            f = (val[e] / sum(T[od] for od in ods)) ** damp
            for od in ods:
                T[od] *= f
    return T, {e: sum(T[od] for od in ods) for e, ods in use.items()}


def geh(m, c):
    return math.sqrt(2 * (m - c) ** 2 / (m + c)) if m + c else 0.0


VTYPES = """    <!-- Zwei Fahrzeugtypen: Motorraeder (0.8 %) und Lieferwagen sind im PW enthalten. SUMO-Standardwerte. -->
    <vType id="pw" vClass="passenger" length="5.0" minGap="2.5" accel="2.6" decel="4.5" sigma="0.5" tau="1.0" speedFactor="normc(1.0,0.1,0.8,1.2)" color="1,1,0"/>
    <vType id="lastwagen" vClass="truck" length="12.0" minGap="2.5" accel="1.3" decel="4.0" sigma="0.5" tau="1.0" speedFactor="normc(1.0,0.05,0.8,1.2)" color="1,0,0"/>
"""


def main():
    counts = list(csv.DictReader(open(HERE / "counts_2025.csv", encoding="utf-8")))
    rts = routes()
    lw = {c["edge"]: float(c["lw_anteil"]) for c in counts if c["lw_anteil"]}
    x = ['<?xml version="1.0" encoding="UTF-8"?>\n<!-- Erzeugt von demand_model_data/draft_demand/build_demand.py. Nicht von Hand aendern. -->\n<routes>\n', VTYPES]
    for z, v in ZONES.items():
        p = lw[v[2][0]] if isinstance(v[2], tuple) else LW_DEFAULT
        x.append(f'    <vTypeDistribution id="mix_{z}" vTypes="pw lastwagen" probabilities="{1-p:.3f} {p:.3f}"/>\n')
    od_rows, chk = [], []
    for i, h in enumerate(HOURS):
        T, model = estimate(rts, counts, h)
        x.append(f"    <!-- {h[1:]}-{int(h[1:])+1:02d} Uhr, Poisson-Ankuenfte -->\n")
        for (o, d), v in T.items():
            od_rows.append([h, o, d, round(v, 1)])
            if v >= 0.05:
                x.append(f'    <flow id="{o}__{d}_{h}" type="mix_{o}" begin="{i*3600}" end="{(i+1)*3600}" from="{ZONES[o][0]}" to="{ZONES[d][1]}" '
                         f'period="exp({v/3600:.6f})" departLane="best" departSpeed="max"/>\n')
        for c in counts:
            m = model[c["edge"]]
            chk.append([h, c["station"], c["strasse"], c["richtung"], c["edge"], int(c[h]), round(m), round(geh(m, float(c[h])), 1)])
        print(h, "Fahrten", round(sum(T.values())), "max GEH", max(r[-1] for r in chk if r[0] == h))
        for z in ZONES:
            print(f"   {z:16s} Quelle {sum(v for (o, _), v in T.items() if o == z):5.0f}  Ziel {sum(v for (_, d), v in T.items() if d == z):5.0f}")
    x.append("</routes>\n")
    (SCEN / "Demand.xml").write_text("".join(x), encoding="utf-8")
    for name, head, rows in (("od_matrix.csv", ["stunde", "von", "nach", "fz_h"], od_rows),
                             ("check_od_vs_counts.csv", ["stunde", "station", "strasse", "richtung", "edge", "gezaehlt", "od_modell", "geh"], chk)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([head] + rows)


if __name__ == "__main__":
    main()
