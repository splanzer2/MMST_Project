## Parameter tuning (one seed)

| Scenario | Parameter | Tested | Chosen | Result |
|---|---|---|---|---|
| 2 Max-pressure | decision step | 2 s, 5 s | 2 s | 48.7 s against 49.3 s |
| 2 Max-pressure | weight of waiting time | 0, 0.05, 0.15 | 0.05 | 49.9, 49.3, 49.5 s |
| 2 Max-pressure | switching threshold | 1, 3 (and 2 with a 2 s step) | 2 | 49.3, 49.1, 48.7 s |
| 2 Max-pressure | maximum red | 60 s, 90 s | 90 s | 50.6 s against 49.3 s |
| 3 Gais metering, demand +10 % | red, green, entries | 6/8, 10/8, 8/8 only Hintere Bahnhofstrasse, 6/12 | 6 s red, 12 s green, both entries | 94.6, 96.6, 91.0, 87.2 s |
| 5 Fixed time | cycle, offset of the exit signal | 80 s and 90 s, three offsets | 80 s, 40 s | 73.2 to 88.5 s |
| 8 Gating | target number of vehicles | 130, 180 | 130 | 53.2 s both, the centre rarely exceeds the target |
