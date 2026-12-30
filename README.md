<div align="center">

# Relieving the Kreuzplatz and Gais bottleneck in Aarau

**A calibrated SUMO model of the morning peak, three signal controls, and what happens when they are pushed to their limits**

[![Light trails of all simulated vehicles in one morning peak](docs/media/light_trails.gif)](https://splanzer2.github.io/MMST_Project/)

### [Open the interactive map](https://splanzer2.github.io/MMST_Project/)

Watch every vehicle of the morning peak and compare two signal controls side by side, right in the browser.

[![Interactive map](https://img.shields.io/badge/Interactive_map-262b30?style=for-the-badge)](https://splanzer2.github.io/MMST_Project/)
[![Report](https://img.shields.io/badge/Report_(PDF)-2c5f7c?style=for-the-badge)](report/report.pdf)
[![Films](https://img.shields.io/badge/Films-2c5f7c?style=for-the-badge)](docs/animations.md)
[![How to run](https://img.shields.io/badge/How_to_run-2c5f7c?style=for-the-badge)](docs/how_to_run.md)
[![Documentation](https://img.shields.io/badge/Documentation-2c5f7c?style=for-the-badge)](docs/README.md)

</div>

Every line in the picture is one simulated vehicle between 07:00 and 08:00, coloured by the road it came from. In the morning, traffic from the motorway link A1R, Buchs, Suhr and the western suburbs meets at two points: the signalised **Kreuzplatz** and the roundabout **Gais**, only 200 m apart. We ask how much a better control can achieve there, and where it stops helping.

Student project for *Microscopic Modelling and Simulation of Traffic Operations* (101-0492-00L), ETH Zurich, autumn 2026: Severin Planzer, Carlos Hunziker.

## Results

| Mean delay [s/veh] | 1 Base | 2 Max-pressure | 3 ALINEA metering at Gais |
|---|---|---|---|
| Today | 55.8 ± 1.5 | **51.6 ± 1.4** (-7.4 %) | 55.7 ± 1.8 (-0.2 %) |
| Demand +10 % | 92.6 ± 11.8 | **86.1 ± 9.9** (-7.0 %) | 86.9 ± 10.6 (-6.1 %, not significant) |

Ten runs with common seeds, 95 % confidence interval, all trips from 06:00 to 09:00.

1. **Max-pressure helps, without building anything.** It saves about 7 % of the delay at both demand levels. We recommend it.
2. **The real bottleneck is a single yield line.** At Gais, Industriestrasse has to wait for 855 circulating vehicles per hour. No signal control removes this queue, a short bypass lane does (-30 % at +10 % demand).
3. **The network is close to its limit.** At +20 % demand it breaks down under every signal control.
4. **Less traffic beats better signals.** With 10 % fewer vehicles and today's signals, the delay per vehicle falls by 12 %.
5. **Max-pressure needs a safety net.** It tolerates inaccurate detectors, but a dead one can lock the whole network. A fallback to fixed times prevents this ([details](docs/measures.md)).

## See it

| The same car in four controls | The queue on Industriestrasse |
|---|---|
| ![Race](docs/media/race.gif) | ![Shockwave](docs/media/shockwave.gif) |
| **How max-pressure decides** | **The tipping point: today, +10 %, +20 %** |
| ![Max-pressure explained](docs/media/max_pressure_explained.gif) | ![Tipping point](docs/media/tipping_point.gif) |

All nine films in full quality with explanations: [docs/animations.md](docs/animations.md). On the [interactive map](https://splanzer2.github.io/MMST_Project/) you can compare the controls side by side yourself.

## Scenarios

| No. | Folder | What changes | Control |
|---|---|---|---|
| 1 | [`scenario_1_model`](simulation_models/scenario_1_model) | base, current situation | actuated signals |
| 2 | [`scenario_2_model`](simulation_models/scenario_2_model) | max-pressure at all nine signal controllers | TraCI, `MaxPressure` |
| 3 | [`scenario_3_model`](simulation_models/scenario_3_model) | ramp metering (ALINEA) at two entries of the roundabout Gais | TraCI, `AlineaMeter` |

Demand, routes and road layout are the same in all three. The controllers are in [`controllers.py`](simulation_models/common/controllers.py). Twelve further variants, from a bypass to 30 km/h, were screened: [docs/scenario_screening.md](docs/scenario_screening.md).

Beyond the report we tested four more questions, see [docs/measures.md](docs/measures.md): signals at Gais coordinated with the Kreuzplatz, less traffic, a breakdown in the peak hour, and faulty detectors.

## Quick start

```
git clone https://github.com/splanzer2/MMST_Project
cd MMST_Project
pip install -r requirements.txt
python run_all.py --quick
```

This builds the network, the demand and the scenarios from the raw data, runs each scenario once and checks the quality, in about five minutes. SUMO comes with the Python packages. To watch a scenario:

```
python simulation_models/scenario_2_model/RunSimulation.py --seed 1 --gui
```

Everything else is in [docs/how_to_run.md](docs/how_to_run.md).

## How the model is built

```mermaid
flowchart LR
  A[OpenStreetMap<br>aerial images] --> N[Network<br>9 signals, 1 roundabout]
  B[7 count stations<br>national model NPVM<br>population, jobs] --> D[OD matrix<br>least squares and<br>route equilibrium]
  N --> D
  D --> C[Calibration<br>counts, TomTom<br>travel times]
  C --> S[Scenarios 1 to 3<br>variants 4 to 15]
  S --> R[10 seeds<br>paired t-tests] --> P[Report, films,<br>interactive map]
```

The base reproduces all 39 hourly counts with GEH below 5 and the TomTom travel times with a mean error of 7.5 %.

<details>
<summary><b>Repository structure</b></summary>

```
run_all.py, requirements.txt      one command for everything, pinned SUMO version
demand_model_data/
  researched_data/                counts, population, jobs, NPVM volumes, vehicle type shares
  entrance_and_exit_definitions/  zones.csv: 10 gates and 25 neighbourhood accesses
  route_definitions/              routes.csv: all 1005 simulated routes
  od_matrix_estimation/           estimation, route equilibrium, comparison of approaches, OD matrices
simulation_models/
  network_source/                 OSM extract, patch files, network build, signal plans
  common/                         TraCI controllers, GUI settings
  scenario_1_model/ to scenario_3_model/
  variants/                       further variants 4 to 15
simulation_output/                compressed output and log of seed 1 for each scenario
simulation_analysis/              indicators, tables, figures, notebook, results as CSV
tools/                            scenario builder, calibration, batch runs, quality check, films, web data
report/                           LaTeX source and report.pdf
docs/                             documentation, films and the interactive page
```
</details>

<details>
<summary><b>Limitations</b></summary>

* Signal plans are assumed, the real ones are not public.
* Pedestrians, cyclists, buses and the railway crossing are not modelled.
* Six gates and the neighbourhood traffic rest on the national model and on assumed trip rates.
* Routes stay fixed at today's equilibrium.
* The signals at Gais do not exist today.

Tests of these assumptions: [docs/sensitivity.md](docs/sensitivity.md) and [docs/decision_log.md](docs/decision_log.md).
</details>

## Sources and credits

| Data | Source |
|---|---|
| Traffic counts 2025 | [Kanton Aargau, Verkehrserhebungen](https://www.ag.ch/de/themen/mobilitaet-verkehr/verkehrsdaten/verkehrserhebungen) |
| National passenger transport model NPVM | [Bundesamt für Raumentwicklung](https://www.are.admin.ch/npvm) |
| Population 2025, jobs 2023 per hectare | Bundesamt für Statistik via [api3.geo.admin.ch](https://api3.geo.admin.ch) |
| Road network | [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL |
| Aerial image, map | [swisstopo](https://www.swisstopo.admin.ch) |
| Typical travel times | TomTom Routing API, 28 December 2026 |

The course material, SUMO tutorials and analysis tools by Kevin Riehl are not copied here. They live in his repository [eth_microsimulation_traffic](https://github.com/DerKevinRiehl/eth_microsimulation_traffic). Literature: [docs/literature.md](docs/literature.md).
