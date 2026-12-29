"""Create a runnable scenario folder: network, demand, signal programs, detectors, configuration."""
import shutil
from simlib import *
import estimate_od as E
BASE_TLS = dict(kind="actuated", pid="base", params={"max-gap": "3.0"})
def clean_copy(a, b):
    """copy without the header comment, which holds local paths and a time stamp"""
    s = open(a, encoding="utf-8").read(); i, j = s.find("<!--"), s.find("-->"); open(b, "w", encoding="utf-8").write(s[:i].rstrip() + "\n" + s[j+3:].lstrip() if 0 <= i < s.find("<net ") else s)
def base_tls(net, **kw): return "\n".join(signals.program(net, k, **{**BASE_TLS, **kw}) for k in signals.STAGES)
def scenario(d, model, params=DEFAULT, scale=1.0, tls=None, extra="", meta="", netfile=None, demand=None):
    os.makedirs(d, exist_ok=True); clean_copy(netfile or E.NETFILE, os.path.join(d, "Network.net.xml"))
    if demand: shutil.copy(demand, os.path.join(d, "Demand.xml"))
    else: model.write(os.path.join(d, "Demand.xml"), vtypes(params), scale=scale, meta=meta)
    net = sumolib.net.readNet(os.path.join(d, "Network.net.xml"), withPrograms=True)
    additional(os.path.join(d, "AdditionalFiles.xml"), tls(net) if callable(tls) else (tls or base_tls(net)), extra); config(d)
