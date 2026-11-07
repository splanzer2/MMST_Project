"""Parse SUMO tripinfo outputs of all scenarios and compute simple indicators."""
import glob
import os
import xml.etree.ElementTree as ET

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
WARMUP = 0  # seconds, vehicles departing before this time are ignored (TODO)


def read_tripinfo(path):
    rows = [dict(t.attrib) for t in ET.parse(path).getroot().iter("tripinfo")]
    df = pd.DataFrame(rows)
    for c in ("depart", "duration", "timeLoss", "waitingTime"):
        df[c] = pd.to_numeric(df[c])
    return df[df["depart"] >= WARMUP]


def main():
    results = []
    for scen in (1, 2, 3):
        for f in glob.glob(os.path.join(ROOT, "simulation_output", f"scenario_{scen}", "tripinfo*.xml")):
            df = read_tripinfo(f)
            results.append({"scenario": scen, "file": os.path.basename(f),
                            "vehicles": len(df), "mean_travel_time": df["duration"].mean(),
                            "mean_time_loss": df["timeLoss"].mean(),
                            "mean_waiting_time": df["waitingTime"].mean()})
    out = pd.DataFrame(results)
    print(out.to_string(index=False))
    out.to_csv(os.path.join(os.path.dirname(__file__), "indicators.csv"), index=False)


if __name__ == "__main__":
    main()
