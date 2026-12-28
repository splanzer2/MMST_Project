# Kalibrierung / Sensitivität des Fahrverhaltens (Entwurf)

Basis `scenario_1_draft_demand` mit je einem geänderten Parameter, Seeds 11 bis 20. Die Basis selbst ist nicht verändert.
Ablauf: `calibrate.py satflow`, `run`, `eval`, danach `plot_calibration.py`.

| Satz | Sättigungsfluss (PW/h Grün, eine Spur) | Läufe mit Teleports | GEH < 5 (stabile Läufe) | Zeitverlust gegen Basis (gemeinsam stabile Seeds) |
|---|---|---|---|---|
| Basis (tau 1.0, sigma 0.5, minGap 2.5) | 2067 | 4 von 10 | 56.8 von 57 | |
| tau0.8 | 2333 | 4 von 10 | 57.0 von 57 | -6.9 s (n = 5) |
| tau1.1 | 1964 | 3 von 10 | 56.9 von 57 | +5.6 s (n = 5) |
| tau1.2 | 1865 | 6 von 10 | 56.2 von 57 | +5.0 s (n = 2) |
| sigma0.2 | 2148 | 1 von 10 | 56.9 von 57 | -12.2 s (n = 6) |
| sigma0.8 | 1956 | 7 von 10 | 56.7 von 57 | +35.0 s (n = 2) |
| minGap2.0 | 2124 | 0 von 10 | 56.8 von 57 | -3.7 s (n = 6) |
| minGap3.0 | 2022 | 4 von 10 | 57.0 von 57 | +4.4 s (n = 4) |

Richtwerte: 1900 (HCM, Grundwert) und 2000 (HBS, nur PW, aus einer Websuche, Originalquelle vor dem Zitieren prüfen). Ein Schweizer Wert (VSS) fehlt.

## Folgerungen

- Die Zählungen unterscheiden die Parametersätze nicht: Der GEH ist in stabilen Läufen überall gut. Kalibrieren lässt sich damit nur über den Sättigungsfluss.
- Die Basis liegt 3 bis 9 % über den Richtwerten, tau 1.1 liegt dazwischen. Beide sind vertretbar.
- Der Gridlock hängt stark vom Fahrverhalten ab (0 bis 7 von 10 Läufen). Mit 10 Läufen sind kleine Unterschiede nicht gesichert.
- Szenarien 2 und 3 wurden nur mit den Werten der Basis gerechnet.
- Gemessene Fahrzeiten oder Rückstaulängen fehlen.
