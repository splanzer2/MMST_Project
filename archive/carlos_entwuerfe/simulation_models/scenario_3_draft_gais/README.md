# Szenario 3 (Entwurf): Szenario 2 plus Dosierampel beim Kreisel Gais

Nachfrage und Kreuzplatz-Steuerung wie in `scenario_2_draft_adaptive`. Neu ist ein Lichtsignal am Knoten Hintere Bahnhofstrasse / Herzogstrasse.
Die Spuren sind unverändert, es braucht im Modell keinen Strassenumbau.

## Problem

Die Linksabbiegespur vom Kreisel zur Herzogstrasse ist im Netz rund 37 m lang. Warten dort zu viele Autos auf den Gegenverkehr,
steht die einspurige Kreiselausfahrt und danach der ganze Kreisel. In allen sechs Gridlock-Läufen der Seeds 11 bis 20
(Basis 4, Szenario 2 2) liegen die ersten Teleports rund um Kreisel und Herzogstrasse.

## Logik

- Im Normalfall gilt der normale Vortritt (Ampel ohne Wirkung).
- Halten 3 oder mehr Fahrzeuge auf der Abbiegespur, bekommt der Gegenverkehr Richtung Kreisel 3 s Gelb und dann Rot.
- Rot dauert 8 bis 25 s und endet, sobald die Spur leer ist. Danach mindestens 12 s Pause.
- Pro Lauf 12 bis 23 Eingriffe, im Mittel rund 12 s Rot.

## Ausführen

```bash
python network_patch/build_network.py               # nur nach Netzänderung
python RunSimulation.py --seed 11                   # --gui für die Ansicht
python RunSimulation.py --seed 11 --control fixed   # nur Dosierampel, Kreuzplatz mit festem Plan
```

Auswertung: `simulation_analysis/compare_scenario_3.py`.

## Ergebnis (Seeds 11 bis 20)

| | Kreuzplatz fest | Kreuzplatz verkehrsabhängig |
|---|---|---|
| ohne Dosierampel | Basis: 4 von 10 mit Gridlock | Szenario 2: 2 von 10 |
| mit Dosierampel | 0 von 10 | **Szenario 3: 0 von 10** |

| Zeitverlust pro Fahrt, 06-09 Uhr (Mittel der gemeinsam stabilen Seeds) | vorher | nachher | Differenz (95 %) |
|---|---|---|---|
| Basis -> Szenario 3 (n = 6) | 52.0 s | 46.5 s | -5.6 +/- 4.6 s |
| Szenario 2 -> Szenario 3 (n = 8) | 48.0 s | 47.3 s | -0.7 +/- 3.2 s (nicht gesichert) |
| nur Dosierampel -> Szenario 3 (n = 10) | 50.7 s | 47.0 s | -3.7 +/- 1.5 s |

Die Dosierampel bringt also Stabilität, die Steuerung am Kreuzplatz bringt den Zeitgewinn.
In der Spitze 07-08 Uhr allein ist der Zeitgewinn gegenüber der Basis nicht gesichert (-3.6 +/- 5.9 s).

## Getestete Alternativen (Seeds 4, 5, 7)

- Längere Abbiegespur (Kreiselausfahrt zweispurig, `--pocket`): Seed 5 weiterhin mit 57 Teleports.
- Beides zusammen: stabil, aber nicht besser als die Ampel allein.

## Einschränkungen

- Fussgänger und Velos fehlen im Modell. Ob die Ampel dort baulich möglich ist, wurde nicht geprüft.
- Die Schwellenwerte (3 Fahrzeuge, 8 bis 25 s, 12 s) sind gewählt, nicht optimiert.
- Die Menge zur Herzogstrasse (500 Fahrten, 07-08 Uhr) ist eine Annahme und bestimmt das Problem mit.
