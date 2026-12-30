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
