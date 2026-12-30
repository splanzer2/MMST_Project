# How to run the model

[Back to the overview](../README.md)

## Installation

Python 3.12 or newer (tested with 3.13). SUMO is installed as a Python package, no separate installation is needed.

```
git clone https://github.com/splanzer2/MMST_Project
cd MMST_Project
python -m venv .venv
.venv\Scripts\activate            (Windows)      source .venv/bin/activate   (Linux, macOS)
pip install -r requirements.txt
```

## Everything with one command

| Command | Effect |
|---|---|
| `python run_all.py --quick` | builds network, demand and scenario folders from the raw data, runs the three scenarios with one seed, checks quality (about 5 min) |
| `python run_all.py` | all runs, tables and report figures (about 160 runs of one to two minutes, finished runs are skipped) |
| `python run_all.py --variants` | also builds and runs the variants 4 to 15 |
| `python run_all.py --robustness` | also runs the breakdown and the detector tests |
| `python run_all.py --videos` | also renders the films and writes the data of the interactive page (needs ffmpeg) |
| `python run_all.py --estimate --calibrate` | also repeats the OD estimation and the calibration |
| `python run_all.py --compare` | also compares the demand approaches. Needs the [course tools](https://github.com/DerKevinRiehl/eth_microsimulation_traffic) cloned next to this repository, or their path in `MMST_COURSE` |

| Environment variable | Meaning | Default |
|---|---|---|
| `MMST_WORKERS` | number of parallel runs | 2 |
| `MMST_RUNS` | folder for raw output | `runs/` |
| `MMST_TILES` | folder for downloaded map tiles | `.cache/tiles/` |

## A single scenario

```
sumo-gui -c simulation_models/scenario_1_model/Configuration.sumocfg -g simulation_models/common/gui_settings.xml
python simulation_models/scenario_2_model/RunSimulation.py --seed 1 --gui
python simulation_models/scenario_3_model/RunSimulation.py --seed 1 --gui
python simulation_models/variants/scenario_14_model/RunSimulation.py --seed 1 --gui
python tools/batch.py scenario_1_model scenario_3_model --seeds 1-3 --scale 1.1
```

Scenario 1 runs directly in SUMO. All others need `RunSimulation.py`, because TraCI controls the signals. Opened directly in sumo-gui they run without this control. Seeds 1 to 10 are fixed and shared by all scenarios.

## Output of a run

| File | Content | Read by |
|---|---|---|
| `tripinfo.xml` | one entry per vehicle: times, delay, stops, HBEFA4 emissions | `metrics.trips`, `metrics.kpis` |
| `edgedata.xml` | speed, density and waiting time per edge and 15 min | `figures.mfd` |
| `detectors.xml` | induction loops at the count stations (`st_*`) and of the metering (`al_*`), 15 min | `metrics.detector_counts` |
| `summary.xml` | vehicles running and waiting over time | inspection |
| `stats.xml`, `log.txt` | teleports, collisions, emergency braking, warnings | `metrics.safety`, `tools/check_run.py` |
| `control.csv` | scenario 3 only: occupancy, metering rate and green times per cycle | `figures.fig_control` |
| `kpi.json` | all indicators of the run | collected in `simulation_analysis/results/runs.csv` |

`simulation_output/` holds the compressed output of seed 1 for each scenario. `simulation_analysis/tables.py` computes means, confidence intervals and paired t-tests, `compare.py` the delay over time and per entry, `figures.py` the report figures, `measures.py` the additional measures. `report_figures.ipynb` runs the report figures step by step.

Delay is the time loss plus the waiting time before entering the network, for all trips planned to depart between 06:00 and 09:00.
