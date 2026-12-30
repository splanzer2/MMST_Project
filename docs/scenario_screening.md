# Scenario screening

The three scenarios of the report (1 to 3) and twelve further variants (4 to 15, `simulation_models/variants/`), three seeds each. Variant 13 is the simple on/off metering that scenario 3 replaced. Delay = time loss + waiting time before entry, all trips planned to depart 06:00 to 09:00. Values with 95 % confidence interval (t distribution); p from a paired t-test over common seeds.

## Demand of today

| No. | Scenario | Seeds | Mean delay [s/veh] | vs. base | p (paired t) | Delay 07-08 [s/veh] | 95th percentile 07-08 [s] | Stops/veh | Speed [km/h] | CO2 06-09 [t] | Teleports |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Base | 3 | 55.0 ± 7.3 |  |  | 63.5 ± 15.9 | 148 ± 53 | 1.81 ± 0.23 | 34.6 ± 1.3 | 6.31 ± 0.35 | 0.0 |
| 2 | Max-pressure | 3 | 50.7 ± 7.2 | -7.8 % | 0.002 | 58.1 ± 11.7 | 138 ± 50 | 1.80 ± 0.29 | 35.4 ± 1.4 | 6.22 ± 0.36 | 0.0 |
| 3 | Gais metering | 3 | 54.3 ± 4.1 | -1.3 % | 0.444 | 61.1 ± 5.6 | 138 ± 11 | 1.81 ± 0.18 | 34.7 ± 0.8 | 6.30 ± 0.30 | 0.0 |
| 4 | Gais bypass | 3 | 52.7 ± 2.4 | -4.2 % | 0.230 | 57.8 ± 4.8 | 125 ± 13 | 1.70 ± 0.07 | 35.0 ± 0.6 | 6.26 ± 0.27 | 0.0 |
| 5 | Webster fixed time | 3 | 72.7 ± 22.6 | +32.1 % | 0.054 | 87.0 ± 44.6 | 226 ± 154 | 1.97 ± 0.62 | 32.2 ± 3.2 | 6.62 ± 0.66 | 0.0 |
| 6 | Retimed actuated | 3 | 54.0 ± 5.7 | -1.8 % | 0.250 | 61.0 ± 7.9 | 141 ± 29 | 1.85 ± 0.19 | 34.8 ± 1.1 | 6.30 ± 0.33 | 0.0 |
| 7 | Self-organising | 3 | 59.2 ± 11.1 | +7.6 % | 0.088 | 70.9 ± 24.1 | 175 ± 79 | 2.02 ± 0.32 | 33.9 ± 1.9 | 6.41 ± 0.45 | 0.0 |
| 8 | Gating | 3 | 55.0 ± 6.2 | -0.0 % | 0.962 | 62.6 ± 9.8 | 144 ± 35 | 1.81 ± 0.23 | 34.6 ± 1.2 | 6.30 ± 0.34 | 0.0 |
| 9 | 30 km/h centre | 3 | 94.7 ± 91.4 | +72.2 % | 0.179 | 110.4 ± 93.4 | 383 ± 603 | 2.69 ± 1.99 | 26.4 ± 8.3 | 7.21 ± 1.84 | 0.3 |
| 10 | Route guidance | 3 | 57.8 ± 8.1 | +5.1 % | 0.055 | 66.2 ± 15.4 | 155 ± 53 | 1.90 ± 0.24 | 34.2 ± 1.4 | 6.35 ± 0.40 | 0.0 |
| 11 | Max-pressure + simple metering | 3 | 51.3 ± 9.2 | -6.8 % | 0.030 | 58.9 ± 14.2 | 144 ± 71 | 1.83 ± 0.38 | 35.3 ± 1.8 | 6.23 ± 0.40 | 0.0 |
| 12 | Max-pressure + bypass | 3 | 48.5 ± 3.7 | -11.9 % | 0.018 | 54.6 ± 5.9 | 122 ± 13 | 1.70 ± 0.16 | 35.8 ± 0.8 | 6.17 ± 0.30 | 0.0 |
| 13 | Gais simple metering | 3 | 55.1 ± 7.9 | +0.2 % | 0.824 | 62.1 ± 9.9 | 143 ± 42 | 1.84 ± 0.29 | 34.6 ± 1.5 | 6.32 ± 0.37 | 0.0 |
| 14 | Max-pressure incl. Gais | 3 | 50.7 ± 4.6 | -7.9 % | 0.025 | 58.1 ± 8.8 | 132 ± 18 | 1.82 ± 0.22 | 35.4 ± 0.9 | 6.23 ± 0.32 | 0.0 |
| 15 | Max-pressure + ALINEA | 3 | 51.3 ± 10.3 | -6.7 % | 0.051 | 59.3 ± 17.6 | 143 ± 76 | 1.82 ± 0.43 | 35.3 ± 2.0 | 6.23 ± 0.43 | 0.0 |

## Demand +10 %

| No. | Scenario | Seeds | Mean delay [s/veh] | vs. base | p (paired t) | Delay 07-08 [s/veh] | 95th percentile 07-08 [s] | Stops/veh | Speed [km/h] | CO2 06-09 [t] | Teleports |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Base | 3 | 84.6 ± 34.5 |  |  | 93.0 ± 50.2 | 288 ± 343 | 2.50 ± 0.73 | 30.1 ± 4.8 | 7.54 ± 0.89 | 0.0 |
| 2 | Max-pressure | 3 | 78.7 ± 22.7 | -7.0 % | 0.230 | 89.2 ± 37.8 | 267 ± 190 | 2.54 ± 0.52 | 31.0 ± 3.4 | 7.41 ± 0.66 | 0.0 |
| 3 | Gais metering | 3 | 80.1 ± 26.7 | -5.4 % | 0.573 | 89.9 ± 38.7 | 241 ± 149 | 2.49 ± 0.69 | 30.7 ± 3.9 | 7.46 ± 0.80 | 0.0 |
| 4 | Gais bypass | 3 | 63.1 ± 5.2 | -25.4 % | 0.107 | 77.7 ± 12.6 | 190 ± 48 | 2.02 ± 0.16 | 33.3 ± 0.9 | 7.11 ± 0.34 | 0.0 |
| 5 | Webster fixed time | 3 | 179.0 ± 100.2 | +111.5 % | 0.026 | 231.2 ± 110.1 | 997 ± 1045 | 2.88 ± 0.38 | 27.3 ± 1.6 | 8.10 ± 0.53 | 0.0 |
| 6 | Retimed actuated | 3 | 99.2 ± 57.7 | +17.2 % | 0.245 | 124.6 ± 99.2 | 505 ± 676 | 2.75 ± 0.82 | 29.4 ± 4.9 | 7.69 ± 0.94 | 0.0 |
| 7 | Self-organising | 3 | 120.2 ± 76.8 | +42.0 % | 0.201 | 160.2 ± 124.5 | 622 ± 813 | 3.19 ± 0.48 | 27.9 ± 2.0 | 7.95 ± 0.53 | 0.0 |
| 8 | Gating | 3 | 86.0 ± 34.8 | +1.6 % | 0.834 | 99.1 ± 52.4 | 308 ± 274 | 2.53 ± 0.73 | 30.0 ± 4.7 | 7.56 ± 0.92 | 0.0 |
| 9 | 30 km/h centre | 3 | 609.8 ± 1065.0 | +620.4 % | 0.163 | 472.3 ± 674.9 | 3566 ± 6335 | 4.99 ± 1.32 | 14.7 ± 13.8 | 12.33 ± 7.77 | 328.0 |
| 10 | Route guidance | 3 | 69.0 ± 1.9 | -18.5 % | 0.190 | 86.1 ± 2.5 | 214 ± 24 | 2.21 ± 0.05 | 32.4 ± 0.4 | 7.24 ± 0.27 | 0.0 |
| 11 | Max-pressure + simple metering | 3 | 84.6 ± 19.2 | -0.0 % | 0.996 | 94.2 ± 38.2 | 310 ± 255 | 2.71 ± 0.54 | 30.1 ± 2.7 | 7.54 ± 0.63 | 0.0 |
| 12 | Max-pressure + bypass | 3 | 58.7 ± 6.7 | -30.7 % | 0.077 | 72.5 ± 15.3 | 168 ± 67 | 2.10 ± 0.23 | 34.1 ± 1.2 | 7.02 ± 0.34 | 0.0 |
| 13 | Gais simple metering | 3 | 82.7 ± 27.2 | -2.3 % | 0.636 | 93.8 ± 45.2 | 286 ± 261 | 2.52 ± 0.59 | 30.4 ± 3.9 | 7.51 ± 0.79 | 0.0 |
| 14 | Max-pressure incl. Gais | 3 | 79.6 ± 28.8 | -6.0 % | 0.509 | 89.8 ± 39.4 | 232 ± 146 | 2.69 ± 0.77 | 30.9 ± 4.1 | 7.46 ± 0.82 | 0.0 |
| 15 | Max-pressure + ALINEA | 3 | 81.5 ± 31.2 | -3.8 % | 0.568 | 93.3 ± 40.0 | 292 ± 238 | 2.68 ± 0.69 | 30.6 ± 4.5 | 7.49 ± 0.86 | 0.0 |

Scenarios 1 to 3 and the variants 4, 12 and 14 were simulated with ten seeds, see `sensitivity.md`.

## Parameter tuning (one seed)

| Scenario | Parameter | Tested | Chosen | Result |
|---|---|---|---|---|
| 2 Max-pressure | decision step | 2 s, 5 s | 2 s | 48.7 s against 49.3 s |
| 2 Max-pressure | weight of waiting time | 0, 0.05, 0.15 | 0.05 | 49.9, 49.3, 49.5 s |
| 2 Max-pressure | switching threshold | 1, 3 (and 2 with a 2 s step) | 2 | 49.3, 49.1, 48.7 s |
| 2 Max-pressure | maximum red | 60 s, 90 s | 90 s | 50.6 s against 49.3 s |
| 13 Simple metering, demand +10 % | red, green, entries | 6/8, 10/8, 8/8 only Hintere Bahnhofstrasse, 6/12 | 6 s red, 12 s green, both entries | 94.6, 96.6, 91.0, 87.2 s |
| 5 Fixed time | cycle, offset of the exit signal | 80 s and 90 s, three offsets | 80 s, 40 s | 73.2 to 88.5 s |
| 8 Gating | target number of vehicles | 130, 180 | 130 | 53.2 s both, the centre rarely exceeds the target |

## Tuning of scenario 3 (ALINEA)

Demand +10 %. These seeds are not used for the results. Mean delay of all trips 06:00 to 09:00 [s/veh]. Target = occupancy of detector 1, gain in veh/h per percent, r min = smallest metered flow per lane.

| Set | Target | Gain | Cycle | Detector 1 | r min | Seeds 21-26 | Seeds 27-32 | All 12 |
|---|---|---|---|---|---|---|---|---|
| Base without metering | | | | | | 99.1 | 92.3 | 95.7 |
| a1 | 20 % | 20 | 30 s | 60 m | 600 | 91.9 | 91.7 | 91.8 |
| **chosen** | 20 % | 20 | 30 s | 60 m | 900 | 88.1 | 92.4 | **90.2** |
| higher target | 30 % | 20 | 30 s | 60 m | 600 | 92.8 | 99.0 | 95.9 |
| higher target | 30 % | 20 | 30 s | 60 m | 900 | | 97.1 | |
| lower target | 10 % | 20 | 30 s | 60 m | 600 | 97.9 | | |
| higher gain | 20 % | 40 | 30 s | 60 m | 600 | 92.9 | | |
| longer cycle | 20 % | 20 | 40 s | 60 m | 500 | 98.0 | | |
| detector further away | 20 % | 20 | 30 s | 150 m | 600 | 93.7 | | |
| only Hintere Bahnhofstrasse | 20 % | 20 | 30 s | 60 m | 600 | 99.3 | | |
| simple on/off metering (variant 13) | | | | | | 98.2 | | |

The advantage of the chosen set over the base is 5.5 s and not significant (paired t-test, p = 0.17). In the first round it was 11 s, in the second round with new seeds it disappeared. This shows how easily a few seeds mislead near capacity. At the demand of today (seeds 21 to 24) all sets lie within 0.3 s of the base.

## Tuning of variant 14 (roundabout Gais as tenth max-pressure controller)

Demand +10 %, same tuning seeds 21 to 32 as above, not used for the results. FLOW = normal roundabout, HOLD = the two metering signals are red so that Industriestrasse can enter. Mean delay of all trips 06:00 to 09:00 [s/veh].

| Set | Mean of 12 seeds |
|---|---|
| Base | 95.7 |
| Max-pressure without Gais (scenario 2) | 94.7 |
| Max-pressure and ALINEA (variant 15) | 96.0 |
| ALINEA alone (scenario 3) | 90.2 |
| gain 1, FLOW at least 12 s | 86.0 |
| same without coordination with the ramp to the Kreuzplatz | 85.7 |
| **chosen: FLOW at least 24 s** | **82.9** |
| FLOW at least 36 s | 84.2 |
| FLOW at least 24 s, detection 120 m instead of 250 m | 88.3 |

Six seeds only (21 to 26): detection 120 m 85.5, shorter HOLD 90.1, gain 0.5 91.3, gain 2 93.7. The coordination, which stops a HOLD while the ramp to the Kreuzplatz is full, brings no measurable benefit. Raw values: `simulation_analysis/results/tuning_gais.csv`, script `tools/tune_gais.py`.
