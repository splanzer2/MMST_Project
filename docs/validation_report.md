# Validation report

An independent reviewer (a separate AI agent that had not taken part in the work) checked the repository and the report on 29 December 2026 against `CourseDeliverables.md`, the feedback on the interim presentation, the acceptance criteria of the project and reproducibility. All defects were then corrected.

## Acceptance criteria

| Criterion | Target | Result | Status |
|---|---|---|---|
| Teleports, ten seeds, base | 0 | 0 | met |
| Collisions, ten seeds, base | 0 | 0 | met |
| Emergency braking | 0 | 2 to 8 events per run (about 16 250 vehicles) | **not met, reported** |
| Unserved vehicles | < 1 % | 0 | met |
| GEH < 5 | at least 85 % of the hourly counts | 100 % of 39 values in every seed | met |
| Travel times against TomTom | plausible | 7.5 % mean error on six relations, largest -18.7 % | met |
| Seeds for the finalists | at least 10 | 10 (today and +10 %), 5 (-20 and -10 %), 3 (+20 %) | met for the main results |
| At least one TraCI scenario | 1 | 6 | met |
| Feedback points 1 to 4 | visible in the report | sections 1, 2.3, 2.4 and 3.2 | met |
| Report format | A4, 12 pt, 5 to 10 pages | A4, 12 pt, 9 pages including references, plus appendix. Compiled with Arial. LaTeX uses Liberation Sans (same metrics) where Arial is not installed. | met |

## Reproducibility

The reviewer emptied a copy of the repository of all generated models, installed `requirements.txt` in a new environment and ran `python run_all.py --quick`. Demand, signal programs and networks were identical to the delivered files. All indicators of scenarios 1 and 12 (seed 1) were identical to `runs.csv` (mean delay 52.666 s and 47.595 s). All twelve configurations load without warnings. The quick run was repeated after the corrections below with the same result. The complete production, the OD estimation, the calibration and the videos were not repeated in the empty copy.

## Defects found and corrected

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
| Three collisions at +10 % demand not reported | Reported in section 3.4 and in the decision log |
| Finding of the canton on the Kreuzplatz not discussed | Added in section 3.1 |
| Truck shares of stations 1624 and 3050 are imputed | Marked in `counts_2025_dwv.csv` |
| Local paths in network headers and sample output | Removed |

## Open points

* Street View was not used for the network check, see `network_verification.md`.
* The repository address and QR code in the report have to match the final repository (`\repo` in `report/main.tex`).
* The self-reflection has to be written by the group.
