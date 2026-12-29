# Relieving the Kreuzplatz and Gais bottleneck in Aarau

Group project in *Microscopic Modelling and Simulation of Traffic Operations* (101-0492-00L, HS2026, ETH Zürich). Group K: Severin Planzer, Carlos Hunziker.

## Case study

In the morning peak, traffic from the motorway link A1R, Buchs, Suhr and the western suburbs meets at the signalised Kreuzplatz and the roundabout Gais in Aarau. We model the network around seven cantonal count stations from 06:00 to 09:00 in SUMO, including neighbourhood traffic, and calibrate it with counts and TomTom travel times. Then we compare the current situation with two traffic control solutions.

**Result:** we recommend scenario 2, max-pressure control. It reduces the mean delay by about 7 % at both demand levels, as long as the network is not saturated (see `docs/sensitivity.md`). The metering of scenario 3 has no effect today. At +10 % demand it reduces the delay by 6 %, but this is not significant (p = 0.055). The bottleneck is the entry of Industriestrasse at the roundabout Gais, and neither control removes its queue.

| Mean delay [s/veh] | 1 Base | 2 Max-pressure | 3 Metering at Gais |
|---|---|---|---|
| Today | 55.8 ± 1.5 | **51.6 ± 1.4** (-7.4 %) | 55.7 ± 1.8 (-0.2 %) |
| Demand +10 % | 92.6 ± 11.8 | **86.1 ± 9.9** (-7.0 %) | 86.9 ± 10.6 (-6.1 %) |

Ten seeds, 95 % confidence interval.

Full report: [`report/report.pdf`](report/report.pdf).

## Scenarios

| No. | Folder | Description | Control |
|---|---|---|---|
| 1 | `simulation_models/scenario_1_model` | Base: current situation, no measure | actuated signals, no TraCI |
| 2 | `simulation_models/scenario_2_model` | Max-pressure control at all nine signal controllers | TraCI, class `MaxPressure` |
| 3 | `simulation_models/scenario_3_model` | Ramp metering control (ALINEA) at two entries of the roundabout Gais | TraCI, class `AlineaMeter` |

Both TraCI controllers are in [`simulation_models/common/controllers.py`](simulation_models/common/controllers.py). Demand, routes and road layout are the same in all three scenarios.

Ten further variants were screened with three seeds. They are not part of the report and lie in `simulation_models/variants/`: Gais bypass (4), Webster fixed time (5), retimed signals (6), self-organising signals (7), gating (8), 30 km/h (9), route guidance (10), max-pressure with simple metering (11), max-pressure with bypass (12) and simple metering (13). Results: [`docs/scenario_screening.md`](docs/scenario_screening.md).

## Installation

Python 3.12 or newer (tested with 3.13). SUMO is installed as a Python package, no separate installation is needed.

```
python -m venv .venv
.venv\Scripts\activate            (Windows)      source .venv/bin/activate   (Linux, macOS)
pip install -r requirements.txt
```

## Run the simulations

| Command | Effect |
|---|---|
| `python run_all.py --quick` | builds network, demand and scenario folders from the raw data, runs the three scenarios with one seed, checks quality (about 5 min) |
| `python run_all.py` | all runs, tables and report figures (about 160 runs of one to two minutes, finished runs are skipped) |
| `python run_all.py --variants` | also builds and runs the variants 4 to 13 |
| `python run_all.py --estimate --calibrate --compare --videos` | also repeats OD estimation, calibration, the comparison of approaches and the videos (`--videos` needs ffmpeg) |

The environment variable `MMST_WORKERS` sets the number of parallel runs (default 2).

A single scenario:

```
sumo-gui -c simulation_models/scenario_1_model/Configuration.sumocfg
python simulation_models/scenario_2_model/RunSimulation.py --seed 1 --gui
python simulation_models/scenario_3_model/RunSimulation.py --seed 1 --gui
python tools/batch.py scenario_1_model scenario_3_model --seeds 1-3 --scale 1.1
```

Scenario 1 runs directly in SUMO. Scenarios 2 and 3 need `RunSimulation.py` because the signals are controlled through TraCI. Opened directly in sumo-gui, they run without this control. `--gui` opens sumo-gui with an aerial image as background. For scenario 1, add `-g simulation_models/common/gui_settings.xml` to the `sumo-gui` command. Seeds are fixed (1 to 10) and shared by all scenarios. Output goes to `runs/` or to the folder in the environment variable `MMST_RUNS`, single TraCI runs to the subfolder `manual/`. Downloaded map tiles are stored in `.cache/tiles/` or in `MMST_TILES`.

## Repository structure

```
run_all.py, requirements.txt      one command for everything, pinned SUMO version
demand_model_data/
  researched_data/                counts, population, jobs, NPVM volumes, vehicle type shares
  entrance_and_exit_definitions/  zones.csv: 10 gates and 25 neighbourhood accesses, volumes, number of routes
  route_definitions/              routes.csv: all 1005 simulated routes with share, length and streets
  od_matrix_estimation/           estimation, route equilibrium, comparison of approaches, OD matrices per hour
simulation_models/
  network_source/                 OSM extract, patch files, network build, signal plans
  common/                         TraCI controllers, GUI settings
  scenario_1_model/               base
  scenario_2_model/               max-pressure control
  scenario_3_model/               metering at the roundabout Gais
  variants/                       further variants 4 to 13 (screening)
simulation_output/                compressed output and log file of seed 1 for each scenario
simulation_analysis/              parsers, indicators, tables, figures, notebook, results as CSV
tools/                            scenario builder, calibration, batch runs, quality check, videos
report/                           LaTeX source and report.pdf
docs/                             decision log, network verification, calibration, screening, sensitivity, literature, validation
media/                            videos and GIFs
archive/                          earlier versions of the project, not needed
```

## Output and parsing

Each run folder holds:

| File | Content | Parsed by |
|---|---|---|
| `tripinfo.xml` | one entry per vehicle: times, delay, stops, HBEFA4 emissions (seed-dependent) | `metrics.trips`, `metrics.kpis` |
| `edgedata.xml` | speed, density and waiting time per edge and 15 min | `figures.mfd`, heat map video |
| `detectors.xml` | induction loops at the count stations (`st_*`) and of the metering control (`al_*`), 15 min | `metrics.detector_counts` (GEH) |
| `summary.xml` | vehicles running and waiting over time | inspection |
| `stats.xml`, `log.txt` | teleports, collisions, emergency braking, warnings | `metrics.safety`, `tools/check_run.py` |
| `control.csv` | scenario 3 only: measured occupancy, metering rate and green times per cycle | `figures.fig_control` |
| `kpi.json` | all indicators of the run | `tools/batch.py` collects them in `simulation_analysis/results/runs.csv` |

`simulation_analysis/tables.py` computes means, 95 % confidence intervals and paired t-tests over common seeds. `compare.py` extracts the delay over time, per entry and the queue at Gais from the raw runs. `figures.py` draws all report figures, and `report_figures.ipynb` runs both step by step. Delay is the time loss plus the waiting time before entering the network, for all trips planned to depart between 06:00 and 09:00. Space-time diagrams and videos use trajectories recorded by `tools/record.py`, which are not stored here because of their size.

## Videos

The videos compare the base with **variant 12** (max-pressure and bypass, demand +10 %), not with scenario 2 or 3. The drone flight shows the base.

| | |
|---|---|
| ![Speed map](media/heatmap_speed.gif) | ![Kreuzplatz](media/kreuzplatz_signals.gif) |
| Mean speed 06 to 09 h, base and solution ([mp4](media/heatmap_speed.mp4)) | Kreuzplatz with signals and queues ([mp4](media/kreuzplatz_signals.mp4)) |
| ![Time-lapse](media/timelapse_network.gif) | ![Drone](media/drone_flight.gif) |
| Time-lapse of the peak hour ([mp4](media/timelapse_network.mp4)) | Drone flight ([mp4](media/drone_flight.mp4)) |

Split-screen drive of the same trip: [follow_cam_split.mp4](media/follow_cam_split.mp4).

## Limitations

Signal plans are assumed. Pedestrians, cyclists, buses and the railway crossing are not modelled. Six gates and the neighbourhood traffic rest on the national model and on assumed trip rates. Routes stay fixed at today's equilibrium. The metering signals of scenario 3 do not exist today. See the report and `docs/decision_log.md`.

## Sources

| Data | Source |
|---|---|
| Traffic counts 2025 | [Kanton Aargau, Verkehrserhebungen](https://www.ag.ch/de/themen/mobilitaet-verkehr/verkehrsdaten/verkehrserhebungen) |
| National passenger transport model NPVM | [Bundesamt für Raumentwicklung](https://www.are.admin.ch/npvm) |
| Population 2025, jobs 2023 per hectare | Bundesamt für Statistik via [api3.geo.admin.ch](https://api3.geo.admin.ch) |
| Road network | [OpenStreetMap contributors](https://www.openstreetmap.org), ODbL |
| Aerial image, map | [swisstopo](https://www.swisstopo.admin.ch) |
| Typical travel times | TomTom Routing API, 28 December 2026 |
| Course tools | [Kevin Riehl, eth_microsimulation_traffic](https://github.com/DerKevinRiehl/eth_microsimulation_traffic) |

Literature: [`docs/literature.md`](docs/literature.md).
