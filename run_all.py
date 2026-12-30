#!/usr/bin/env python3
"""Rebuilds everything from the raw data.

python run_all.py --quick                 network, demand, scenario folders, the three scenarios with one seed, quality gate (about 5 min)
python run_all.py                         all of the above plus every production run, tables and report figures (about 160 runs, set MMST_WORKERS to the number of parallel runs)
python run_all.py --estimate --calibrate  also repeats the OD estimation with route equilibrium and the calibration (about 1 h more)
python run_all.py --variants              also builds and runs the further variants 4 to 15 (screening)
python run_all.py --robustness            also runs the breakdown and the detector tests (about 115 runs)
python run_all.py --videos                also records trajectories, renders all films and writes the data of the interactive page (needs ffmpeg, about 1.5 h)
"""
import argparse, os, subprocess, sys
R = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("MMST_RUNS", os.path.join(R, "runs"))
def py(*a): print(">>", *a, flush=True); subprocess.run([sys.executable, *a], cwd=R, check=True)
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for o in ("quick", "estimate", "calibrate", "compare", "variants", "robustness", "videos"): a.add_argument("--" + o, action="store_true")
a = a.parse_args(); N = "simulation_models/network_source/"; D = "demand_model_data/od_matrix_estimation/"
py(N + "prepare_osm.py"); py(N + "build_network.py"); py(N + "build_variants.py")
if a.estimate: py(D + "equilibrium.py")
py(D + "export_tables.py")
if a.compare: py(D + "compare_approaches.py")
if a.calibrate: py("tools/calibrate.py")
py("tools/build_all.py", *(["--variants"] if a.variants or a.videos or a.robustness else []))
if a.quick: py("tools/batch.py", *[f"scenario_{k}_model" for k in (1, 2, 3)], "--seeds", "1"); py("tools/check_run.py", *[os.path.join(os.environ["MMST_RUNS"], f"scenario_{k}", "seed1") for k in (1, 2, 3)]); sys.exit()
py("tools/production.py")
if a.variants: py("tools/production.py", "--variants")
py("tools/assumptions.py"); py("tools/check_run.py", *[os.path.join(os.environ["MMST_RUNS"], "scenario_1", f"seed{s}") for s in range(1, 11)]); py("simulation_analysis/tables.py")
for k in ("1", "2", "3"): py("tools/record.py", k, "1.1", "1", "25200", "28800")
py("simulation_analysis/compare.py"); py("simulation_analysis/figures.py")
if a.robustness: py("tools/robustness.py")
if a.robustness: py("simulation_analysis/measures.py")
if a.videos: py("tools/animations.py", "--gif"); py("tools/build_web.py")
