"""Data for the interactive page docs/index.html: recorded trajectories, key figures and OD flows as small JavaScript files (they also load without a server).
python build_web.py -> docs/web/{map.jpg,meta.js,run_<scenario>_<demand>.js}"""
import base64, struct, csv, json
from make_videos import *
from record import record
import pandas as pd
from scipy import stats
WEB = os.path.join(ROOT, "docs/web"); KS = {1: "Base", 2: "Max-pressure", 3: "ALINEA metering", 14: "Max-pressure incl. Gais"}; XS = (1.0, 1.1); BOX = (8.0445, 47.3885, 8.0790, 47.4040); STEP, WPX = 2, 4000
FILMS = [("drone_flight", "Flight over the area", "Motorway link, Kreuzplatz, Gais and Industriestrasse, demand +10 %, four times real time."), ("race", "One car, four controls", "The same car takes the same route through Gais. It was chosen because its times lie closest to the medians of 14 such trips."), ("shockwave", "The queue on Industriestrasse", "Each thin line is a vehicle on its way to the Kreuzplatz. Red is standing traffic that grows backwards."),
    ("max_pressure_explained", "How max-pressure decides", "Waiting vehicles build pressure, the stage with the highest pressure gets green."), ("gais_explained", "The roundabout as a tenth controller", "Two signals hold the circle for a few seconds when Industriestrasse waits too long."),
    ("tipping_point", "The tipping point", "Six runs at the same time. At +20 % the queue from Gais locks the east of the network, whatever the control."), ("incident", "A breakdown at 07:15", "A stopped car blocks one of two lanes for 15 minutes, demand of today."),
    ("delay_towers", "Where time is lost", "Column height is time spent standing in the last two minutes."), ("light_trails", "Long exposure", "Each vehicle draws a line in the colour of the road it came from.")]
PLACES = {"Whole area": (8.0612, 47.3955, .1), "Gais": (8.0573, 47.3919, 2.6), "Kreuzplatz": (8.0553, 47.3932, 2.6), "Industriestrasse": (8.0605, 47.3926, 1.5)}
def image(w):
    s = WPX/w.bg.shape[1]; cv2.imwrite(os.path.join(WEB, "map.jpg"), cv2.resize(w.bg, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [1, 72]); return s
def tracks(k, x, w, s, unit):
    """per vehicle: first frame, number of frames, truck, first position, then steps as signed bytes in map units"""
    z = np.load(f"{RUNS}/{'rec'}_{k}_{x:.2f}/fcd.npz")["data"]; z = z[z[:, 0] < 28800]; z = z[np.abs(z[:, 0]/STEP - np.round(z[:, 0]/STEP)) < 1e-3]; f = np.round((z[:, 0]-25200)/STEP).astype(int); P = w.w2p(z[:, 2:4])*s/unit; o = np.lexsort((f, z[:, 1])); z, f, P = z[o], f[o], P[o]; cut = np.where((np.diff(z[:, 1]) != 0) | (np.diff(f) != 1))[0]+1; out = bytearray(); n = 0
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(z)]):
        p = P[a:b]
        if b-a < 3 or p[0].min() < 0 or p[0].max() > 65535: continue
        q = np.round(p[0]).astype(int); out += struct.pack("<HHBHH", f[a], b-a, int(z[a, 6]), *q); D = np.empty((b-a-1, 2), np.int8)
        for i in range(1, b-a): d = np.clip(np.round(p[i]).astype(int)-q, -127, 127); q = q+d; D[i-1] = d
        out += D.tobytes(); n += 1
    js = f'RUN("{k}_{x:.1f}","{base64.b64encode(bytes(out)).decode()}");'; open(os.path.join(WEB, f"run_{k}_{x:.1f}.js"), "w").write(js); print(k, x, n, "tracks", round(len(js)/1e6, 2), "MB", flush=True)
def main():
    os.makedirs(WEB, exist_ok=True); [record(k, x, 1, 25200, 28800) for k in KS for x in XS]; w = World(1, 18, BOX, dark=.9); s = image(w); mpp = w.mpp/s; unit = .4/mpp      # one unit = 0.4 m, so a byte covers 50 m in two seconds
    for k in KS:
        for x in XS: tracks(k, x, World(k, 18, BOX), s, unit)
    r = pd.read_csv(os.path.join(ROOT, "simulation_analysis/results/runs.csv")); r = r[r.scenario.isin([f"scenario_{k}" for k in (*KS, 4, 12)])]; K = {}
    for (sc, x), g in r.groupby(["scenario", "scale"]): K.setdefault(sc[9:], {})[f"{x:.1f}"] = {"n": len(g), **{c: [round(g[c].mean(), 2), round(float(stats.t.ppf(.975, len(g)-1)*g[c].sem()), 2) if len(g) > 1 else 0] for c in ("delay", "p95_peak", "stops", "co2")}}
    Z = []
    for z in csv.DictReader(open(os.path.join(ROOT, "demand_model_data/entrance_and_exit_definitions/zones.csv"))):
        a = w.net.getEdge(z["entry_edge"] or z["exit_edge"]).getShape(); p = w.w2p([a[0 if z["entry_edge"] else -1][:2]])[0]*s
        Z.append([z["name"].replace("ue", "ü").replace("Muehl", "Mühl") if z["zone"] == "MUE" else z["name"], z["kind"], round(p[0]), round(p[1]), z["zone"]])
    od = list(csv.reader(open(os.path.join(ROOT, "demand_model_data/od_matrix_estimation/od_matrix_07.csv")))); hd = od[0][1:]; M = {q[0]: {h: round(float(v), 1) for h, v in zip(hd, q[1:]) if float(v) > 0} for q in od[1:]}
    json.dump(dict(names=KS, w=WPX, h=round(w.bg.shape[0]*s), mpp=mpp, unit=unit, step=STEP, frames=3600//STEP, places={n: [*map(float, np.round(w.w2p([w.net.convertLonLat2XY(a, b)])[0]*s)), round(z*3000/WPX, 3)] for n, (a, b, z) in PLACES.items()}, films=FILMS, kpi=K, zones=Z, od=M), open(os.path.join(WEB, "meta.json"), "w"), ensure_ascii=False)
    t = open(os.path.join(WEB, "meta.json")).read(); os.remove(os.path.join(WEB, "meta.json")); open(os.path.join(WEB, "meta.js"), "w").write("const META=" + t + ";"); print("map", WPX, "px,", round(mpp, 3), "m per px")
if __name__ == "__main__": main()
