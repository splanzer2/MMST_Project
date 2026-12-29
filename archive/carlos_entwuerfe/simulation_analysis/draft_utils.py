"""Ergaenzt sumo_utils fuer den Entwurf scenario_1_draft_demand (Poisson-Demand, mehrere Seeds, Zaehlvergleich)."""
import math
import os
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

import sumo_utils as su

SCENARIO = "1_draft_demand"
MODEL = su.ROOT / "simulation_models" / "scenario_1_draft_demand"
COUNTS = su.ROOT / "demand_model_data" / "draft_demand" / "counts_2025.csv"
HOURS = ["h06", "h07", "h08"]
QUARTERS = ["QAltstadt", "QKasernenstrasse", "QRauchenstein", "QHerzogstrasse", "QNordallee", "QAdolfFrey",
            "QAlteRohrerstrasse", "QRuechligweg", "QIndustrie"]

_scenario_dir = su.scenario_dir
su.scenario_dir = lambda s: MODEL if s == SCENARIO else _scenario_dir(s)


def run_seeds(seeds, rerun=False):
    """Simuliert alle Seeds parallel; vorhandene Outputs werden nur bei neuerem Modell neu gerechnet."""
    newest = max((MODEL / f).stat().st_mtime for f in ("Network.net.xml", "Demand.xml", "Configuration.sumocfg"))

    def one(seed):
        out = su.ROOT / "simulation_output" / f"scenario_{SCENARIO}" / f"seed{seed}"
        log = out / "sumo.log"
        if not rerun and log.exists() and log.stat().st_mtime > newest and "Simulation ended" in log.read_text(errors="ignore"):
            return out
        return su.run_scenario(SCENARIO, seed=seed, tag=f"seed{seed}")

    with ThreadPoolExecutor(max(1, min(len(seeds), (os.cpu_count() or 2) - 2))) as ex:
        return dict(zip(seeds, ex.map(one, seeds)))


def stats(out):
    s, tele = su.parse_log(out)
    s["loaded"] = s["loaded"] or s["inserted"]       # SUMO nennt "Loaded" nur, wenn Fahrzeuge fehlen
    s["share_inserted"] = s["inserted"] / s["loaded"]
    s["emergency_braking"] = len(re.findall("performs emergency braking", (out / "sumo.log").read_text(errors="ignore")))
    return s, tele


def trips(out):
    """Tripinfo mit Herkunft, Ziel und Stunde (Fahrzeug-ID: Herkunft__Ziel_h07.12)."""
    df = su.read_tripinfo(out)
    df["hour"] = df["dest"].str[-3:]
    df["dest"] = df["dest"].str[:-4]
    return df


def demand():
    """Erwartete Fahrzeuge je Relation und Stunde aus Demand.xml (period="exp(rate)")."""
    rows = []
    for f in ET.parse(MODEL / "Demand.xml").getroot().iter("flow"):
        rate = float(re.fullmatch(r"exp\(([\d.eE+-]+)\)", f.get("period")).group(1))
        od, h = f.get("id").rsplit("_", 1)
        o, d = od.split("__")
        rows.append({"origin": o, "dest": d, "hour": h, "veh_expected": rate * (float(f.get("end")) - float(f.get("begin")))})
    return pd.DataFrame(rows)


def geh(m, c):
    return math.sqrt(2 * (m - c) ** 2 / (m + c)) if m + c else 0.0


def compare_counts(out):
    """Simulierte Fahrzeuge an den Zaehlstellen je Stunde, mit GEH."""
    e = su.read_edgedata(out)
    e["hour"] = e["begin"].floordiv(3600).astype(int).map(dict(enumerate(HOURS)))
    e["veh"] = e["left"].fillna(0) + e["arrived"].fillna(0)
    sim = e.groupby(["id", "hour"])["veh"].sum()
    c = pd.read_csv(COUNTS).melt(id_vars=["station", "strasse", "richtung", "edge"], value_vars=HOURS, var_name="hour", value_name="gezaehlt")
    c["simuliert"] = [sim.get((a, b), 0) for a, b in zip(c["edge"], c["hour"])]
    c["geh"] = [geh(m, k) for m, k in zip(c["simuliert"], c["gezaehlt"])]
    return c
