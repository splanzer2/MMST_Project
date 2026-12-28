# Entwurf: Basisszenario mit korrigiertem Demand

Entwurf zur Diskussion. `scenario_1_model` ist unverändert.

    sumo-gui -c simulation_models/scenario_1_draft_demand/Configuration.sumocfg

Demand neu erzeugen: `python demand_model_data/draft_demand/build_demand.py`
(Zählwerte: `counts_2025.csv`, Ergebnis: `od_matrix.csv`, Kontrolle: `check_od_vs_counts.csv`).

## Änderungen gegenüber scenario_1_model

- **Netz:** `Network_cleaned.net.xml` plus acht Quartieranschlüsse (`network_patch/`, neu bauen mit `python network_patch/build_network.py`). Der vorhandene Anschluss Altstadt (`E2`/`-E2`) wird neu genutzt.
- **Rohrerstrasse:** Nr. 898 am Kreuzplatz statt Nr. 1392, die rund 650 m ausserhalb des Netzes liegt.
- **Innere Zählungen:** Nr. 898, 1004 und 1624 gelten als innere Zählungen, weil dahinter Quartierstrassen einmünden.
- **Hintere Bahnhofstrasse:** Richtungen getauscht («nach Gais» führt ins Netz).
- **Poststrasse (Nr. 3050):** innere Zählung statt Randzählung. Der Westrand ist die Bahnhofstrasse und hat keine Zählung.
- **OD-Matrix:** pro Stunde geschätzt, mit Rand- und inneren Zählungen. Kein `PEAK_SCALE`, keine Halbierung.
- **Fahrzeugtypen:** PW und Lastwagen, SUMO-Standardwerte.
- **Ankünfte:** Poisson-verteilt, daher vom Seed abhängig.
- **Routen:** schnellster Weg bei der Abfahrt nach aktueller Verkehrslage (SUMO-Standard).
- **Kreuzplatz:** ein gemeinsames Lichtsignal statt 17 gleichzeitig schaltender Ampeln (siehe unten). Rechtsabbieger Bahnhofstrasse -> Buchserstrasse fahren nur noch über die Rechtsabbiegespur.

## Quartieranschlüsse

Lage und Form aus dem OpenStreetMap-Export `map.osm` vom 29.10.2026 (Stummel gekürzt): Kasernenstrasse, Rauchensteinstrasse,
Herzogstrasse, Nordallee, Adolf-Frey-Strasse, alte Rohrerstrasse (getrennte Ein- und Ausfahrt) und Rüchligweg (an den 9 m entfernten Netzknoten gelegt).
Kleinere Strassen in der Nähe sind darin zusammengefasst, Parkplatz- und Hauszufahrten fehlen.
`Q_Industrie` ist weiterhin schematisch: Zwischen Nr. 3011 und Nr. 1626 enden 07-08 Uhr netto rund 110 Fz/h.

## Signalplan Kreuzplatz

Umlauf 90 s, je 3 s Gelb und 3 s Allrot. Die Ströme einer Phase kreuzen sich nicht.

| Phase | Grün | Ströme |
|---|---|---|
| 1 | 20 s | Buchserstrasse alle Richtungen, Bahnhofstrasse rechts |
| 2 | 33 s | Rohrerstrasse, Laurenzenvorstadt |
| 3 | 19 s | Bahnhofstrasse links, geradeaus, rechts |

Bahnhofstrasse rechts bleibt von Phase 3 zu Phase 1 grün. Die zehn inneren Signale (Fussgängerquerungen) haben kein eigenes Signal mehr.
Der Plan ist eine ANNAHME: Die Grünzeiten wurden per Simulation aus mehreren Varianten gewählt, nicht vom realen Plan übernommen.

## Ergebnis (Zeitschritt 0.5 s)

- **Nicht in jedem Lauf stabil:** 6 von 8 Seeds laufen ohne Teleports, Seeds 5 und 7 enden im Gridlock (268 und 423 Teleports).
- In den stabilen Läufen: 11 001 bis 11 429 Fahrzeuge, alle eingefügt, mittlerer Zeitverlust 50 bis 58 s, 56 bis 57 von 57 Vergleichen (19 Zählrichtungen x 3 Stunden) mit GEH < 5.
- Mittelwerte im Notebook (Seeds 1 bis 5) enthalten den Gridlock von Seed 5.

Gridlock nach Vorgabe für die Herzogstrasse (Ziel, 07-08 Uhr):

| Fahrten | Läufe mit Gridlock |
|---|---|
| 250 | 1 von 8 |
| 400 | 1 von 7 |
| 500 (aktuell) | 2 von 8 |

- Die Zählungen wurden auch zur Schätzung verwendet. Das ist also eine Kalibrierung, keine unabhängige Validierung.

## Offen

0. **Kreisel Gais (zuerst lösen):** In Seed 5 beginnt der Gridlock kurz vor 08 Uhr am Kreisel. Linksabbieger in die Herzogstrasse warten auf den Gegenverkehr, der Rückstau reicht nach rund 50 m in den Kreisel und blockiert ihn.

1. **Zeitschritt:** Mit 1 s staute es im letzten Test (Seed 1, vor dem Einbau der echten Quartierstrassen: 149 Teleports, 1891 Fahrzeuge nicht eingefügt). Das Netz läuft nahe an der Kapazität und reagiert empfindlich. Im Bericht erwähnen.
2. **Realer Signalplan:** beim Kanton anfragen oder vor Ort Umlauf und Grünzeiten messen.
3. **Annahmen prüfen:** Verkehrsmengen der einzelnen Quartiere und der Bahnhofstrasse West (Prior-Werte in `build_demand.py`, `ZONES`). Dafür gibt es keine Zählungen.
   Die Herzogstrasse ist aus Ortskenntnis auf 500 Fahrten als Ziel gesetzt (07-08 Uhr, `FIXED`). Die Zählungen legen dort netto rund 230 fest, daher ergeben sich 266 Fahrten als Quelle.
4. **Kalibrierung Fahrverhalten:** bisher nur Empfindlichkeit getestet. Reisezeiten oder Rückstaulängen als Vergleich fehlen.
5. **Warnungen:** 1 bis 9 Notbremsungen pro Lauf, vor allem am Knoten Gais.

## Auswertung

`simulation_analysis/analysis_draft_demand.ipynb` (mit `draft_utils.py`) simuliert die Seeds 1 bis 5 und erstellt Kennzahlen, Zählvergleich, Zeitverlauf und Karte. `analysis_base_scenario.ipynb` gilt weiterhin für `scenario_1_model`.
