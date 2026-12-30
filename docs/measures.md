# Additional measures

[Back to the overview](../README.md)

Four questions beyond the three scenarios of the report. Mean values with 95 % confidence interval, p from paired t-tests over common seeds.

![Results of the additional measures](img/fig_measures.png)

## A. Can signals at Gais help, coordinated with the Kreuzplatz?

Variant 14 makes the roundabout the tenth max-pressure controller. Normally it runs as a roundabout (FLOW). When the queue on Industriestrasse builds more pressure than the two entries with priority, two signals hold those entries for 6 to 20 s (HOLD), but not while the ramp to the Kreuzplatz is full.

| Mean delay [s/veh] | Seeds | Base | 2 Max-pressure | 14 Max-pressure incl. Gais | against base | against 2 |
|---|---|---|---|---|---|---|
| Today | 10 | 55.8 | 51.6 | 51.8 ± 1.7 | -7.2 % (p < 0.001) | +0.2 % (p = 0.72) |
| Demand +10 % | 10 | 92.6 | 86.1 | 83.7 ± 8.2 | -9.6 % (p = 0.008) | -2.8 % (p = 0.26) |

**Answer: hardly.** The average is best at +10 % demand, but the gain over plain max-pressure is not significant. The tuning on other seeds had promised 12 % (94.7 to 82.9 s). The signals do shift delay: comparable trips through Industriestrasse get faster, see [the race](animations.md), while the entries with priority wait. The bypass lane (variant 4) reaches 65.1 s at +10 %, because it adds capacity instead of dividing it differently. One of the ten runs at +10 % had one collision. The coordination with the ramp brought no measurable benefit in the [tuning](scenario_screening.md).

## B. Better signals or less traffic?

| Demand | Control | Delay per vehicle | Total delay 06 to 09 h | CO2 |
|---|---|---|---|---|
| today | base | 55.8 s | 241 h | 6.32 t |
| today | max-pressure | 51.6 s (-7 %) | 223 h (-7 %) | 6.23 t |
| -10 % | base | 48.9 s (-12 %) | 191 h (-21 %) | 5.59 t |
| -10 % | max-pressure | 45.0 s (-19 %) | 176 h (-27 %) | 5.51 t |
| -20 % | base | 45.6 s (-18 %) | 159 h (-34 %) | 4.96 t |

Changes against the base of today. Five seeds at reduced demand, ten today.

**Answer: less traffic does more, both together do most.** Ten percent fewer car trips with the signals of today save more delay than max-pressure at full demand. The total also falls because fewer vehicles are on the road. The model does not say how to reach this reduction (public transport, cycling, parking, working hours), and it assumes that all relations shrink alike.

## C. What if a car breaks down at 07:15?

A stopped car blocks one of the two lanes of Rohrerstrasse at the Kreuzplatz for 15 minutes, demand of today, ten seeds. The extra delay is the difference to the run with the same seed without the breakdown.

| Control | Extra delay | against base | Mean delay with breakdown |
|---|---|---|---|
| 1 Base | 4.0 ± 3.3 h | | 56.7 s |
| 2 Max-pressure | 9.4 ± 5.6 h | p = 0.006 | 53.9 s |
| 3 ALINEA metering | 5.6 ± 5.1 h | p = 0.54 | 57.0 s |
| 14 Max-pressure incl. Gais | 5.1 ± 3.0 h | p = 0.55 | 52.9 s |

**Answer: max-pressure is hit harder, but stays faster.** A likely reason: it sees the vehicles standing behind the broken-down car as pressure and gives green to a lane that cannot move. Its extra delay also takes longer to disappear. In total it is still faster than the base with the same breakdown. In every run SUMO removed two of the vehicles stuck behind the car after 300 s (teleports), so the real effect would be slightly larger.

## D. What if detectors fail?

Max-pressure decides only on what it detects. Demand of today, five seeds, detection zones chosen at random per run.

| Fault | Mean delay | Runs with more than 100 s |
|---|---|---|
| none | 51.6 s | 0 of 5 |
| every zone misses 10 % of the vehicles | 51.8 s | 0 of 5 |
| every zone misses 30 % of the vehicles | 53.0 s | 0 of 5 |
| 10 % of the zones report nothing | 2898 s | **4 of 5** |
| 25 % of the zones report nothing | 4399 s | **5 of 5** |
| 10 % of the zones send a constant call | 776 s | 1 of 5 |
| 25 % of the zones send a constant call | 1032 s | 3 of 5 |
| 10 % / 25 % silent, green forced after 90 s red | 1367 / 2081 s | 4 / 5 of 5 |
| 10 % / 25 % silent, **fallback to fixed times** | **63.0 / 71.2 s** | **0 of 5** |
| for comparison: base without faults | 55.9 s | 0 of 5 |

**Answer: inaccurate detection does not matter, a dead detector does.** A silent zone looks like an empty road, so its approach gets no green, and the queue locks the network. A forced green every 90 s is not enough. It works when the controller notices the failure and runs only this intersection with fixed times: the delay rises to 63 s, a bit worse than the base, but nothing breaks down. **A real installation of max-pressure needs detector monitoring and a fallback program.**

The base was only simulated without faults, so this test does not show how sensitive today's actuated signals are.

## Reproduce

```
python run_all.py --robustness
```

Scripts: `tools/robustness.py`, `tools/tune_gais.py`, `simulation_analysis/measures.py`. Data: `simulation_analysis/results/robustness_*.csv`.
