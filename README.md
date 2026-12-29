# Relieving the Kreuzplatz and Gais bottleneck in Aarau

Group project in *Microscopic Modelling and Simulation of Traffic Operations* (101-0492-00L, HS2026, ETH Zürich). Group K: Severin Planzer, Carlos Hunziker.

![Follow cam, base against solution](media/follow_cam_split.gif)

*The same trip at demand +10 %: base (left) and max-pressure with bypass (right).*

## Case study

In the morning peak, traffic from the motorway link A1R, Buchs, Suhr and the western suburbs meets at the signalised Kreuzplatz and the roundabout Gais in Aarau. We model the network around seven cantonal count stations from 06:00 to 09:00 in SUMO, including neighbourhood traffic, calibrate it with counts and TomTom travel times, and test eleven solutions.

**Result:** the bottleneck is the entry of Industriestrasse at the roundabout Gais. We recommend max-pressure signal control together with a short right-turn bypass at Gais (scenario 12). The mean delay falls by 12 % today and by 34 % at +10 % demand. Full report: [`report/report.pdf`](report/report.pdf).

| Demand | Base | Max-pressure (2) | Gais bypass (4) | Both (12) |
|---|---|---|---|---|
| Today, mean delay [s/veh] | 55.8 ± 1.5 | 51.8 ± 1.4 | 52.8 ± 0.6 | **48.9 ± 0.8** |
| +10 %, mean delay [s/veh] | 92.6 ± 11.8 | 86.1 ± 9.9 | 65.1 ± 3.7 | **60.9 ± 3.0** |

Ten seeds, 95 % confidence interval.

## Scenarios

| No. | Folder `simulation_models/` | Description | Type |
|---|---|---|---|
| 1 | `scenario_1_model` | Current situation, actuated signals | base |
| 2 | `scenario_2_model` | Max-pressure control at all nine controllers | TraCI |
| 3 | `scenario_3_model` | Metering of two entries of the roundabout Gais | TraCI |
| 4 | `scenario_4_model` | Right-turn bypass at the roundabout Gais | infrastructure |
| 5 | `scenario_5_model` | Webster fixed-time plans, 80 s cycle, green wave | signal plan |
| 6 | `scenario_6_model` | Retimed actuated signals | signal plan |
| 7 | `scenario_7_model` | Self-organising signals | TraCI |
| 8 | `scenario_8_model` | Gating of the motorway link inflow | TraCI |
| 9 | `scenario_9_model` | 30 km/h in the centre | speed limit |
| 10 | `scenario_10_model` | Route guidance for 30 % of the drivers (tested and rejected) | information |
| 11 | `scenario_11_model` | Scenarios 2 and 3 combined | TraCI |
| 12 | `scenario_12_model` | Scenarios 2 and 4 combined (recommended) | TraCI, infrastructure |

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
| `python run_all.py --quick` | builds network, demand and scenario folders from the raw data, runs scenarios 1 and 12 with one seed, checks quality (about 5 min) |
| `python run_all.py` | all runs, tables and report figures (about 5 h on two cores, finished runs are skipped) |
| `python run_all.py --estimate --calibrate --compare --videos` | also repeats OD estimation, calibration, the comparison of approaches and the videos (`--videos` needs ffmpeg) |

A single scenario:

```
sumo-gui -c simulation_models/scenario_1_model/Configuration.sumocfg
python simulation_models/scenario_2_model/RunSimulation.py --seed 1 --gui
python tools/batch.py scenario_1_model scenario_12_model --seeds 1-3 --scale 1.1
```

Scenarios 1, 4, 5, 6, 9 and 10 run directly in SUMO. The others need `RunSimulation.py` because the signals are controlled through TraCI. `--gui` opens sumo-gui with an aerial image as background. For the scenarios without TraCI, add `-g simulation_models/common/gui_settings.xml` to the `sumo-gui` command. Seeds are fixed (1 to 10) and shared by all scenarios. Output goes to `runs/` or to the folder in the environment variable `MMST_RUNS`, single TraCI runs to the subfolder `manual/`. Downloaded map tiles are stored in `.cache/tiles/` or in `MMST_TILES`.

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
  scenario_1_model ... scenario_12_model
simulation_output/                compressed output of seed 1 for each scenario
simulation_analysis/              parsers, indicators, tables, figures, notebook, results as CSV
tools/                            scenario builder, calibration, batch runs, quality check, videos
report/                           LaTeX source and report.pdf
docs/                             decision log, network verification, calibration, screening, sensitivity, literature, validation
media/                            videos and GIFs
```

## Output and parsing

Each run folder holds:

| File | Content | Parsed by |
|---|---|---|
| `tripinfo.xml` | one entry per vehicle: times, delay, stops, HBEFA4 emissions (seed-dependent) | `metrics.trips`, `metrics.kpis` |
| `edgedata.xml` | speed, density and waiting time per edge and 15 min | `figures.mfd`, heat map video |
| `detectors.xml` | induction loops at the count stations, 15 min | `metrics.detector_counts` (GEH) |
| `summary.xml` | vehicles running and waiting over time | inspection |
| `stats.xml`, `log.txt` | teleports, collisions, emergency braking, warnings | `metrics.safety`, `tools/check_run.py` |
| `kpi.json` | all indicators of the run | `tools/batch.py` collects them in `simulation_analysis/results/runs.csv` |

`simulation_analysis/tables.py` computes means, 95 % confidence intervals and paired t-tests over common seeds. `figures.py` draws all report figures, and `report_figures.ipynb` runs both step by step. Delay is the time loss plus the waiting time before entering the network, for all trips planned to depart between 06:00 and 09:00. Space-time diagrams and videos use trajectories recorded by `tools/record.py`, which are not stored here because of their size.

## Videos

| | |
|---|---|
| ![Speed map](media/heatmap_speed.gif) | ![Kreuzplatz](media/kreuzplatz_signals.gif) |
| Mean speed 06 to 09 h, base and solution ([mp4](media/heatmap_speed.mp4)) | Kreuzplatz with signals and queues ([mp4](media/kreuzplatz_signals.mp4)) |
| ![Time-lapse](media/timelapse_network.gif) | ![Drone](media/drone_flight.gif) |
| Time-lapse of the peak hour ([mp4](media/timelapse_network.mp4)) | Drone flight ([mp4](media/drone_flight.mp4)) |

Split-screen drive in full: [follow_cam_split.mp4](media/follow_cam_split.mp4).

## Limitations

Signal plans are assumed. Pedestrians, cyclists, buses and the railway crossing are not modelled. Six gates and the neighbourhood traffic rest on the national model and on assumed trip rates. Routes stay fixed at today's equilibrium in all scenarios except 10. See the report and `docs/decision_log.md`.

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
