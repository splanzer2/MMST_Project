# Szenario 2 (Entwurf): verkehrsabhängige Steuerung am Kreuzplatz

Netz und Nachfrage sind Kopien von `scenario_1_draft_demand` (Basis). Neu ist nur die Signalsteuerung per TraCI.
Ändert sich die Basis, `Network.net.xml` und `Demand.xml` neu kopieren und alles neu rechnen.

## Ausführen

```bash
python RunSimulation.py --seed 11                   # verkehrsabhängig (--gui für die Ansicht)
python RunSimulation.py --seed 11 --control fixed   # fester Plan der Basis, gleiche Messung
```

Auswertung in `simulation_analysis/`: zuerst `compare_scenario_2.py`, dann `plot_scenario_2.py`.

## Logik

- Feste Phasenfolge: Buchserstrasse, Rohrerstrasse + Laurenzenvorstadt, Bahnhofstrasse.
- Das Grünziel richtet sich nach den Fahrzeugen auf der längsten Spur (2 s + 1.8 s pro Fahrzeug).
- Danach wird verlängert, solange ein Fahrzeug in den letzten 15 m vor der Haltelinie ist.
- Mindestgrün 8 s, Höchstgrün 21 / 34 / 19 s. Wartet sonst niemand, bleibt Grün stehen.
- Phasen ohne Nachfrage oder mit voller Ausfahrt werden übersprungen oder beendet.
- Gelb 3 s und Allrot 3 s wie in der Basis.

## Ergebnis (Seeds 11 bis 20)

| | Basis | Szenario 2 |
|---|---|---|
| Läufe mit Gridlock (mindestens ein Teleport) | 4 von 10 | 2 von 10 |
| Zeitverlust pro Fahrt, 06-09 Uhr | 50.4 s | 45.1 s |
| Zeitverlust pro Fahrt, 07-08 Uhr | 62.4 s | 57.9 s |
| Haltende Fahrzeuge am Kreuzplatz, 07-08 Uhr | 28.5 | 23.8 |

Die Mittelwerte gelten nur für die 5 Seeds, in denen beide Varianten stabil sind (11, 13, 16, 17, 18).
Differenz Zeitverlust 06-09 Uhr: -5.4 s (95 %: +/- 2.0 s).

## Einschränkungen

- Der Unterschied beim Gridlock (4 gegen 2) ist mit 10 Läufen nicht gesichert. In Seed 19 kippt nur Szenario 2.
- Die Höchstgrünzeiten wurden auf den Seeds 1, 3 und 4 gewählt, Seed 4 kippte dabei mit der gewählten Einstellung (182 Teleports). Längere Höchstgrünzeiten (35 / 45 / 35 s) brachten kaum Nutzen.
- Der Kreisel Gais ist unverändert, siehe README der Basis.
