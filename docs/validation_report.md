# Validation report

State of 29 December 2026. An independent reviewer (a separate AI agent that had not taken part in the work) first checked an earlier version of the project, in which the bypass was the recommended solution. All defects found then were corrected (list below). After the change to the present three scenarios, the checks in the first two sections were repeated by script, but not by an independent reviewer.

## Acceptance criteria

| Criterion | Target | Result (scenarios 1 to 3) | Status |
|---|---|---|---|
| Teleports, ten seeds, demand of today | 0 | 0 in all 30 runs | met |
| Collisions, ten seeds, demand of today | 0 | 0 in all 30 runs | met |
| Teleports and collisions at +10 % | 0 | one teleport (scenario 3), one collision each in scenarios 2 and 3, 30 runs | **not met, reported** |
| Emergency braking | 0 | 1 to 13 events per run up to +10 % demand | **not met, reported** |
| Unserved vehicles | < 1 % | 0 up to +10 % demand. At +20 % the network breaks down in all scenarios | met up to +10 % |
| GEH < 5 | at least 85 % of the hourly counts | 100 % of 39 values in every seed of the base | met |
| Travel times against TomTom | plausible | 7.5 % mean error on six relations, largest -18.7 % | met |
| Number of seeds | at least 10 | 10 (today and +10 %), 5 (-20 and -10 %), 3 (+20 %) | met for the main results |
| At least one TraCI scenario | 1 | 2 | met |
| Report format | A4, 12 pt Arial, at most 15 pages | see `report/report.pdf` | met |

## Reproducibility

* A copy of the repository without any generated model was built and run with `python run_all.py --quick` in a new Python environment (macOS). All 14 model files of the three scenarios were identical to the delivered files, and the mean delays of seed 1 were identical to `runs.csv`.
* The 66 runs of scenarios 1 and 2 were repeated on macOS and compared with the earlier runs on Linux. 65 are identical, one differs by 1.3 s in the mean delay (scenario 2, seed 6, demand of today). `runs.csv` holds the new values.
* The variants 4 to 13 were built again, with the same network and demand as before. Their runs were not repeated.
* Not repeated: OD estimation, calibration, videos. The installation was not tested on Windows.

## Additions of 30 December 2026

* Variants 14 and 15, the breakdown and the detector tests were added. The controllers of scenarios 2 and 3 give the same results as before: scenario 1 is identical in ten seeds, scenarios 2 and 3 in nine of ten seeds each. The remaining seed differs by 1.3 s and 0.7 s, because these rows of `runs.csv` were computed on macOS and the check ran on Linux.
* Variant 14 at +10 % demand: one collision and no teleports in ten runs.
* These additions were checked by script and by eye, not by an independent reviewer.

## Defects found and corrected in the earlier review

| Defect | Correction |
|---|---|
| `run_all.py --quick` overwrote `runs.csv` with only two rows | New runs are merged into the table |
| `RunSimulation.py` wrote into `simulation_output/`, `--gui` did not load the background | Output goes to `runs/manual/`, GUI settings are loaded |
| OpenCV missing, analysis packages not pinned | `requirements.txt` completed |
| 1694 routes stated, but only 1005 have enough demand to be simulated | Route table, `routes.csv`, `zones.csv` and texts corrected |
| Factor 1.25 for uncounted gates was described as the ratio of counts to NPVM. The real ratio is 1.64 | Now declared as an assumption, station table added, the factor 1.64 tested as well |
| "SUMO defaults" included own values for truck length and impatience | Renamed to initial values |
| Travel times in text and figure from different numbers of seeds | Ten seeds in both |
| Statement on +20 % demand imprecise, missing significance in the screening table | Values and p-values added |
| Three collisions at +10 % demand not reported | Reported in the report and in the decision log |
| Finding of the canton on the Kreuzplatz not discussed | Added in section 3.1 of the report |
| Truck shares of stations 1624 and 3050 are imputed | Marked in `counts_2025_dwv.csv` |
| Local paths in network headers and sample output | Removed |

## Open points

* Street View was not used for the network check, see `network_verification.md`.
* The value of 860 veh/h for the metered inflow from Rohrerstrasse (cantonal report, p. 72) was not checked a second time.
