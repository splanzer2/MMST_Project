# <Project title>

Group project in the course *Microscopic Modelling and Simulation of Traffic Operations* (101-0492-00L, HS2026, ETH Zürich).

Authors: Severin Planzer, Carlos Hunziker

## 1. Case study

_Short introduction (3 to 6 sentences): site, problem, goal, scenarios._

| Scenario | Folder | Description | TraCI |
|---|---|---|---|
| 1 (base) | `simulation_models/scenario_1_model` | Situation without changes | no |
| 2 | `simulation_models/scenario_2_model` | _TODO_ | _TODO_ |
| 3 | `simulation_models/scenario_3_model` | _TODO_ | _TODO_ |

## 2. Repository structure

```
README.md
report/                    LaTeX source of the written report
demand_model_data/
  researched_data/
    vehicle_type_distribution/   (optional)
    demand_data/                 data used for demand, with source links
simulation_models/
  scenario_1_model/        base scenario (no changes)
  scenario_2_model/
  scenario_3_model/        each: Configuration.sumocfg, Network.net.xml, Demand.xml,
                           RunSimulation.py (TraCI), AdditionalFiles.xml (if any)
simulation_output/         one subfolder per scenario (short samples only)
simulation_analysis/       parsing and evaluation code, indicators
```

## 3. Requirements

- SUMO (version _TODO_), `SUMO_HOME` set
- Python 3.x with `traci`, `sumolib`, `pandas`, `matplotlib`

```
pip install traci sumolib pandas matplotlib
```

## 4. How to run the simulations

GUI (any scenario):

```
sumo-gui -c simulation_models/scenario_1_model/Configuration.sumocfg
```

Without GUI, with a random seed:

```
sumo -c simulation_models/scenario_1_model/Configuration.sumocfg --seed 1
```

TraCI scenarios:

```
python simulation_models/scenario_2_model/RunSimulation.py --seed 1
```

Outputs are written to `simulation_output/scenario_X/`.

## 5. How the outputs are parsed

```
python simulation_analysis/parse_outputs.py
```

_Describe which output files are read, which indicators are computed (delay, travel time, queue length, ...), how the warm-up period is excluded and how seeds are averaged._

## 6. Data sources

_List all sources with links (see also `demand_model_data/`)._
