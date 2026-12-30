"""Explaining animations from recorded trajectories: animations.py [race] [pressure] [gais] [shockwave] [tipping] [incident] [trails] [towers] [--still 0.3,0.7]
Recordings are made on demand (record.py, trace_control.py). Output: docs/media/*.mp4, a poster picture each, and with --gif short GIFs for the README."""
import sys, subprocess, json
from make_videos import *
import make_videos as MV, robustness as RB
from record import record
from batch import path
from trace_control import trace
MV.NAME = NAME = {1: "Base", 2: "Max-pressure", 3: "ALINEA metering", 14: "Max-pressure incl. Gais"}
MAIN = (1, 2, 3, 14); COL = {1: (150, 150, 150), 2: (0, 114, 178), 3: (230, 159, 0), 14: (0, 158, 115)}; BG = (22, 20, 18)     # COL in RGB, BG in BGR
WHITE, GREY, ORANGE, GREEN, RED = (255, 255, 255), (170, 175, 180), (255, 150, 90), (110, 225, 140), (255, 95, 85)
bgr = lambda c: tuple(int(v) for v in c[::-1])
def rec(k, scale=1.1, scen=None): return record(k, scale, 1, 25200, 28800, scen)
def canvas(): im = np.zeros((H, W, 3), np.uint8); im[:] = BG; return im
def footer(im, s, speed=True):
    im[H-44:] = BG; put(im, s, 20, H-36, 23, False, GREY)
    if speed: legend(im, 900, H-34)
    put(im, "Eclipse SUMO  |  Image: swisstopo", W-16, H-35, 19, False, GREY, "r")
def bar(im, x, y, w, h, frac, col, back=(52, 50, 48)): cv2.rectangle(im, (x, y), (x+w, y+h), back, -1); f = int(w*min(max(frac, 0), 1)); f > 0 and cv2.rectangle(im, (x, y), (x+f, y+h), bgr(col), -1)
def chart(im, x, y, w, h, X, S, tmax, ymax, t, title, unit=""):
    """growing line chart; S = [(values, colour, name)]"""
    put(im, title, x, y-34, 23, True); cv2.line(im, (x, y+h), (x+w, y+h), (110, 110, 110), 1)
    for v in np.linspace(0, ymax, 3)[1:]: yy = int(y+h-h*v/ymax); cv2.line(im, (x, yy), (x+w, yy), (58, 56, 54), 1); put(im, f"{v:.0f}{unit}", x+w+8, yy-12, 19, False, GREY)
    k = int(np.searchsorted(X, t, "right"))
    for v, c, n in S:
        if k > 1: q = np.c_[x + w*(X[:k]-X[0])/(tmax-X[0]), y+h - h*np.minimum(v[:k], ymax*1.05)/ymax]; cv2.polylines(im, [np.int32(q*16)], False, bgr(c), 3, cv2.LINE_AA, 4); cv2.circle(im, tuple(np.int32(q[-1]*16)), 6*16, bgr(c), -1, cv2.LINE_AA, 4)
def lonlat(s, lo, la): return s.w.w2p([s.w.net.convertLonLat2XY(lo, la)])[0]
def lanes_of(k, edges, scale=1.1): return np.array([i for i, l in enumerate(np.load(f"{RUNS}/rec_{k}_{scale:.2f}/fcd.npz")["lid"]) if str(l).rsplit("_", 1)[0] in edges])
def queue(s, ids, smoothing=31): D = s.tr.D; m = np.isin(D[:, 7], ids) & (D[:, 5] < 1.4); q = np.histogram(D[m, 0], np.append(s.tr.t, 1e9))[0].astype(float); return np.convolve(q, np.ones(smoothing)/smoothing, "same")
IND_EDGES = ("1288179076", "377115015", "342552525")

def race():
    """the same car drives the same route in all four scenarios"""
    import metrics as M; [rec(k) for k in MAIN]; S = [Scene(k) for k in MAIN]; T = {k: M.trips(f"{RUNS}/rec_{k}_1.10").set_index("id") for k in MAIN}; ids = lanes_of(1, ("1288179076",)); D = S[0].tr.D; via = {S[0].tr.vid[int(i)] for i in np.unique(D[np.isin(D[:, 7], ids), 1])}
    x = T[1]; c = x[(x.origin.isin(["NEU", "IND", "TEN"])) & (x.arrEdge == "337468647") & (x.depart > 26000) & (x.depart < 27900) & (x.arrival > 0) & (x.vtype == "pw") & x.index.isin(via)]; c = [i for i in c.index if all(i in T[k].index and 0 < T[k].loc[i].arrival < 28780 for k in MAIN)]
    m = {k: T[k].loc[c].duration.median() for k in MAIN}; i = min(c, key=lambda i: sum(abs(T[k].loc[i].duration - m[k])/m[k] for k in MAIN)); R = [T[k].loc[i] for k in MAIN]; print("race: trips", len(c), "medians", m, "chosen", i, [r.duration for r in R], flush=True); json.dump(dict(vehicle=i, n=len(c), medians=m, chosen={k: float(r.duration) for k, r in zip(MAIN, R)}), open(os.path.join(OUT, "race.json"), "w"))
    sp = 10; dur = max(r.duration for r in R); n = int((dur/sp + 4)*FPS); w, h = W//2 - 3, (H-44)//2 - 3; tr = []
    for s in S: v = s.tr.vid.index(i); q = s.tr.D[s.tr.D[:, 1] == v]; tr.append((v, q[:, 0], s.w.w2p(q[:, 2:4])))
    def f(j):
        im = canvas(); e = max(0.0, j/FPS*sp - 5)
        for c, (s, r, (v, t, p)) in enumerate(zip(S, R, tr)):
            T_ = min(r.depart + e, t[-1]); g = np.exp(-.5*((t-T_)/7)**2); g /= g.sum(); xy = g @ p; a = s.frame(T_, camera(xy[0], xy[1], 1.15, 0, .3, w, h), w, h, mark=v); done = r.depart + e >= t[-1]; k = int(T_ - r.depart); a[:64] = (a[:64]*.28).astype(np.uint8); cv2.rectangle(a, (0, 0), (10, 64), bgr(COL[s.k]), -1); put(a, NAME[s.k], 26, 12, 34)
            put(a, f"{k//60}:{k%60:02d}" + ("  arrived" if done else ""), w-20, 8, 42, True, GREEN if done else WHITE, "r"); x0, y0 = (c % 2)*(w+6), (c//2)*(h+6); im[y0:y0+h, x0:x0+w] = a
        footer(im, f"Same car, same route through Gais, demand +10 %, {sp}x real time"); return im
    emit("race", n, f)

def zones(s, k, key, reach=120):
    """approach lanes of each stage as pixel polylines"""
    sys.path.insert(0, os.path.join(ROOT, "simulation_models/common")); import controllers as C, signals; st = signals.states(s.w.net, key); t, _ = signals.controlled(s.w.net, key); L = {i: a for a, b, i in t.getConnections()}; Z = []
    for q in st: up = {x for i, c in enumerate(q) if c in "Gg" for x in C.Approach(s.w.net, L[i].getID(), reach, True).lanes}; Z.append([s.w.w2p([p[:2] for p in s.w.net.getLane(x).getShape()]) for x in up])
    return Z
def pressure():
    """how max-pressure decides at the Kreuzplatz"""
    rec(2); f0 = f"{RUNS}/rec_2_1.10/control.json"; os.path.exists(f0) or trace(2); K = json.load(open(f0))["kreuzplatz"]; X = np.array([k[0] for k in K]); P = np.array([k[1] for k in K]); cur = np.array([k[2] for k in K]); pend = np.array([k[3] for k in K]); s = Scene(2); Z = zones(s, 2, "KP")
    A = ((86, 180, 233), (255, 170, 60), (214, 130, 220)); N = (("Stage 1", "Rohrerstrasse and Bahnhofstrasse"), ("Stage 2", "Buchserstrasse and Laurenzenvorstadt"), ("Stage 3", "Bahnhofstrasse right, Buchserstrasse left")); w = 1180; t0 = 27120; sp = 3; n = 36*FPS; c0 = lonlat(s, 8.0549, 47.3931); Hm = camera(*c0, 1.35, 0, 0, w, H-44); mx = 45.0
    def f(j):
        t = t0 + j/FPS*sp; k = min(int(np.searchsorted(X, t, "right"))-1, len(X)-1); im = canvas(); v = s.frame(t, Hm, w, H-44); o = v.copy(); c = cur[k]; q = pend[k]
        for z in Z[c]: cv2.polylines(o, [np.int32(proj(Hm, z)*16)], False, bgr(A[c]), 26, cv2.LINE_AA, 4)
        cv2.addWeighted(o, .38, v, .62, 0, v); im[:H-44, :w] = v; x = w + 40; put(im, "Max-pressure at the Kreuzplatz", x, 26, 40); put(im, "The stage with the highest pressure gets green", x, 80, 26, False, GREY); a = min(max(0, t-X[k]), 1); pk = P[k]*(1-a) + P[min(k+1, len(P)-1)]*a; best = int(np.argmax(pk + 2*(np.arange(3) == c)))
        for i in range(3):
            y = 160 + i*190; on = i == c and q < 0; put(im, N[i][0], x, y, 34, True, A[i]); put(im, N[i][1], x, y+42, 23, False, GREY); put(im, "GREEN" if on else ("clearing" if i == c else ("next" if i == q else "")), W-40, y+4, 28, True, GREEN if on else (250, 210, 90), "r"); bar(im, x, y+82, W-x-40, 40, pk[i]/mx, A[i]); put(im, f"{max(pk[i], 0):.0f}", x+12, y+84, 30, True)
        put(im, "Pressure = vehicles waiting before the signal", x, 756, 25, False); put(im, "plus their waiting time, minus vehicles behind it", x, 790, 25, False); g = max(k-90, 0); y0 = 860; put(im, "Last 90 s", x, y0-10, 21, False, GREY)
        for i in range(g, k+1): cv2.rectangle(im, (x + int((i-g)*(W-x-40)/91), y0+24), (x + int((i-g+1)*(W-x-40)/91), y0+66), bgr(A[cur[i]]) if pend[i] < 0 else (70, 70, 70), -1)
        put(im, "green stage", x, y0+76, 21, False, GREY); footer(im, f"{clock(t)}   demand +10 %, {sp}x real time", False); return im
    emit("max_pressure_explained", n, f)
def gais():
    """how the roundabout becomes the tenth controller"""
    rec(14); f0 = f"{RUNS}/rec_14_1.10/control.json"; os.path.exists(f0) or trace(14); K = np.array(json.load(open(f0))["gais"]); s = Scene(14); w = 1180; sp = 5; n = 36*FPS; A, B = (255, 170, 60), (86, 180, 233); X = K[:, 0]; ho = np.convolve(K[:, 3], np.ones(150), "valid"); t0 = float(X[int(np.argmax(ho[600:2800]))+600]); c0 = lonlat(s, 8.05715, 47.39165); Hm = camera(*c0, 1.5, 0, 0, w, H-44)
    ln = lambda es: [s.w.w2p([p[:2] for p in s.w.net.getEdge(e).getShape()]) for e in es]; ZI, ZR = ln(["1288179076"]), ln(["-294875374", "-1167955369#0"])
    def f(j):
        t = t0 + j/FPS*sp; k = min(int(np.searchsorted(X, t, "right"))-1, len(X)-1); im = canvas(); v = s.frame(t, Hm, w, H-44); o = v.copy(); on = K[k, 3] > 0
        for z, c in ((ZI, A), (ZR, B)):
            for p in z: cv2.polylines(o, [np.int32(proj(Hm, p)*16)], False, bgr(c), 30, cv2.LINE_AA, 4)
        cv2.addWeighted(o, .32, v, .68, 0, v); im[:H-44, :w] = v; x = w+40; put(im, "The roundabout as tenth controller", x, 26, 38); put(im, "Two signals open a gap when it pays off", x, 80, 26, False, GREY); a = min(max(t-X[k], 0), 1); I, R = (K[k, q]*(1-a) + K[min(k+1, len(K)-1), q]*a for q in (1, 2))
        for i, (nm, sub, val, c) in enumerate((("Industriestrasse", "has to give way", I, A), ("Hintere Bahnhof- and Buchserstrasse", "have priority in the circle", R, B))): y = 160 + i*170; put(im, nm, x, y, 32, True, c); put(im, sub, x, y+40, 23, False, GREY); bar(im, x, y+76, W-x-40, 40, val/60, c); put(im, f"{val:.0f}", x+12, y+78, 30)
        y = 520; cv2.rectangle(im, (x, y), (W-40, y+92), bgr((150, 60, 50)) if on else bgr((40, 110, 70)), -1); put(im, "HOLD: Industriestrasse drives" if on else "FLOW: normal roundabout", x+22, y+26, 34); put(im, "Vehicles waiting, weighted (last 5 minutes)", x, 680, 23, False, GREY); g = max(k-300, 0); q = K[g:k+1]
        for i in np.where(q[:, 3] > 0)[0]: cv2.rectangle(im, (x + int(i*(W-x-40)/301), 720), (x + int((i+1)*(W-x-40)/301), 990), (50, 46, 74), -1)
        for c, d in ((1, A), (2, B)): cv2.polylines(im, [np.int32(np.c_[x + np.arange(len(q))*(W-x-40)/301, 990 - 270*np.minimum(q[:, c], 50)/50]*16)], False, bgr(d), 3, cv2.LINE_AA, 4)
        footer(im, f"{clock(t)}   demand +10 %, {sp}x real time", False); return im
    emit("gais_explained", n, f)

def shockwave():
    """the queue on Industriestrasse on the map and as space-time diagram"""
    KS = (1, 14); [rec(k) for k in KS]; S = [Scene(k) for k in KS]; sys.path.insert(0, os.path.join(ROOT, "simulation_analysis")); import figures as F; w = W//2 - 3; hm, y1, hd = 500, 560, 420; n = 40*FPS; T0, T1 = 25200, 28780; X = []
    for s in S:
        E = F.corridor(s.w.net); off, L = {}, 0.0
        for e in E: off[e] = L; L += s.w.net.getEdge(e).getLength()
        lid = [str(l).rsplit("_", 1)[0] for l in np.load(f"{RUNS}/rec_{s.k}_1.10/fcd.npz")["lid"]]; o = np.array([off.get(l, np.nan) for l in lid]); D = s.tr.D; d = o[D[:, 7].astype(int)] + D[:, 8]; m = ~np.isnan(d); X.append((D[m, 0], d[m], D[m, 5], L, off))
    img = []
    for t, d, v, L, _ in X:
        c = np.zeros((hd, w-90, 3), np.uint8); c[:] = (34, 31, 28); x = np.clip(((t-T0)/(T1-T0)*(w-90)).astype(int), 0, w-91); y = np.clip((hd-1 - d/L*(hd-1)).astype(int), 0, hd-1); q = np.argsort(-v); pal = np.array([speedcol(z) for z in np.linspace(0, 14, 57)], np.uint8); cc = pal[np.clip((v[q]*4).astype(int), 0, 56)]
        for a in (0, 1, 2): c[np.clip(y[q]+a, 0, hd-1), x[q]] = cc
        img.append(c)
    Q = [queue(s, lanes_of(s.k, IND_EDGES)) for s in S]; c0 = lonlat(S[0], 8.0606, 47.3922); Hm = camera(*c0, .29, 0, 0, w, hm)
    def f(j):
        t = T0 + (T1-T0)*min(j/(n-60), 1); im = canvas()
        for c, s in enumerate(S):
            x0 = c*(w+6); v = s.frame(t, Hm, w, hm, minpx=11, lights=False); v[:64] = (v[:64]*.28).astype(np.uint8); cv2.rectangle(v, (0, 0), (10, 64), bgr(COL[s.k]), -1); put(v, NAME[s.k], 26, 12, 34); i = min(int(np.searchsorted(s.tr.t, t)), len(Q[c])-1); put(v, f"{Q[c][i]:.0f}", w-265, 6, 46, True, ORANGE, "r"); put(v, "vehicles standing", w-20, 20, 27, False, anchor="r"); im[:hm, x0:x0+w] = v
            u = int((t-T0)/(T1-T0)*(w-90)); d = np.full_like(img[c], 26); d[:, :u] = img[c][:, :u]; cv2.line(d, (u, 0), (u, hd), (255, 255, 255), 2); im[y1:y1+hd, x0+84:x0+84+w-90] = d; L, off = X[c][3], X[c][4]
            for nm, e in (("Kreuzplatz", None), ("Gais", "1288179076")): dd = L if e is None else off[e] + s.w.net.getEdge(e).getLength(); yy = int(y1 + hd - dd/L*hd); cv2.line(im, (x0+84, yy), (x0+w-6, yy), (200, 200, 200), 1); put(im, nm, x0+78, max(yy-12, y1-6), 19, False, GREY, "r") if nm == "Gais" else put(im, nm, x0+84, yy-28, 19, False, GREY)
            put(im, "Position along the road over time, colour = speed", x0+w-6, y1-30, 21, False, GREY, "r")
            for z in range(0, 61, 15): xx = x0+84+int(z/60*(w-90)); put(im, f"{7+z//60:02d}:{z%60:02d}", min(xx, x0+w-34), y1+hd+6, 19, False, GREY, "c")
        footer(im, f"{clock(t)[:5]}   Industriestrasse to Kreuzplatz, demand +10 %"); return im
    emit("shockwave", n, f)

def tipping():
    """six runs at the same time: two controls, three demand levels"""
    KS, XS = (1, 14), (1.0, 1.1, 1.2); [rec(k, x) for k in KS for x in XS]; w0 = World(1, 17, (8.0445, 47.3885, 8.0790, 47.4040), .42); S = {(k, x): Scene(k, x, world=w0) for k in KS for x in XS}; w, h = W//3 - 4, (H-44-56)//2 - 3; Hm = camera(*w0.w2p([w0.net.convertLonLat2XY(8.0612, 47.3950)])[0], .245*w/640*1.02, 0, 0, w, h); n = 40*FPS; T0, T1 = 25200, 28780
    V = {q: np.convolve(np.bincount(np.searchsorted(s.tr.t, s.tr.D[:, 0]), s.tr.D[:, 5], len(s.tr.t))/np.maximum(np.diff(s.tr.ix), 1), np.ones(61)/61, "same")*3.6 for q, s in S.items()}
    def f(j):
        t = T0 + (T1-T0)*min(j/(n-45), 1); im = canvas()
        for c, x in enumerate(XS): put(im, ("Demand today", "Demand +10 %", "Demand +20 %")[c], c*(w+6)+w//2, 10, 32, True, anchor="c")
        for r, k in enumerate(KS):
            for c, x in enumerate(XS):
                s = S[k, x]; v = s.frame(t, Hm, w, h, minpx=5.5, lights=False); i = min(max(int(np.searchsorted(s.tr.t, t)), 40), len(s.tr.t)-40); m = V[k, x][i]; v[:50] = (v[:50]*.3).astype(np.uint8); cv2.rectangle(v, (0, 0), (8, 50), bgr(COL[k]), -1); put(v, NAME[k], 20, 11, 24); put(v, f"{m:.0f} km/h", w-14, 8, 30, True, RED if m < 20 else (250, 210, 90) if m < 28 else GREEN, "r"); put(v, f"{len(s.tr.at(t))} vehicles", w-14, h-34, 22, False, anchor="r"); y0 = 56 + r*(h+6); im[y0:y0+h, c*(w+6):c*(w+6)+w] = v
        footer(im, f"{clock(t)[:5]}   mean speed in the whole network, one seed"); return im
    emit("tipping_point", n, f)

def incident():
    """a broken-down car blocks one lane before the Kreuzplatz from 07:15 to 07:30"""
    KS = (1, 2); scen = {k: RB.copy(k, os.path.join(RUNS, "models", f"incident_{k}"), demand=RB.block) for k in KS}; [rec(f"incident_{k}", 1.0, scen[k]) for k in KS]; S = []
    for k in KS: s = Scene.__new__(Scene); s.k, s.w, s.tr = k, World(k), Traffic(f"incident_{k}", 1.0); s.lights = s.build(); S.append(s)
    w = W//2 - 3; h = 700; n = 36*FPS; T0, T1 = 25800, 28600; c0 = lonlat(S[0], 8.0557, 47.3932); Hm = camera(*c0, .95, 0, 0, w, h); Q = [queue(s, lanes_of(f"incident_{s.k}", ("41529240", "1383558447", "-326801298", "326801297", "-326801297", "83105501"), 1.0), 61) for s in S]; mx = max(q.max() for q in Q)*1.1; CAR = [(lambda D, v: D[(D[:, 1] == v) & (D[:, 5] < .1)][0, 2:4])(s.tr.D, s.tr.vid.index("INCIDENT")) for s in S]
    def f(j):
        t = T0 + (T1-T0)*j/(n-1); im = canvas(); on = RB.T0 <= t < RB.T1 + 20
        for c, s in enumerate(S):
            v = s.frame(t, Hm, w, h, minpx=9)
            if on: q = proj(Hm, s.w.w2p([CAR[c]]))[0]; r = 30 + 8*math.sin(j/4); cv2.circle(v, tuple(np.int32(q*16)), int(r*16), (70, 70, 255), 4, cv2.LINE_AA, 4); x_, y_ = int(q[0])-60, int(q[1])+52; cv2.rectangle(v, (x_-8, y_), (x_+190, y_+42), (20, 18, 18), -1); put(v, "lane blocked", x_, y_+3, 28, True, RED)
            v[:64] = (v[:64]*.28).astype(np.uint8); cv2.rectangle(v, (0, 0), (10, 64), bgr(COL[s.k]), -1); put(v, NAME[s.k], 26, 12, 34); put(v, f"{Q[c][min(int(np.searchsorted(s.tr.t, t)), len(Q[c])-1)]:.0f}", w-265, 6, 46, True, ORANGE, "r"); put(v, "vehicles standing", w-20, 20, 27, False, anchor="r"); im[:h, c*(w+6):c*(w+6)+w] = v
        x, y, ww, hh = 60, h+76, W-160, 210; a, b = (x + int(ww*(z-T0)/(T1-T0)) for z in (RB.T0, RB.T1)); cv2.rectangle(im, (a, y), (b, y+hh), (48, 40, 78), -1); put(im, "blocked 07:15 to 07:30", (a+b)//2, y+6, 21, False, RED, "c"); i0 = int(np.searchsorted(S[0].tr.t, T0)); X = S[0].tr.t[i0:]; chart(im, x, y, ww, hh, X, [(q[i0:i0+len(X)], COL[k] if k != 1 else (200, 200, 200), NAME[k]) for q, k in zip(Q, KS)], T1, mx, t, "Standing vehicles on Rohrerstrasse:   grey = base, blue = max-pressure"); footer(im, f"{clock(t)[:5]}   demand of today"); return im
    emit("incident", n, f)

def trails():
    """long exposure: every vehicle draws a line of light, colour = where it comes from"""
    rec(14); s = Scene(14, world=World(14, 17, (8.0445, 47.3885, 8.0790, 47.4045), .30)); G = {"A1R": (255, 190, 70), "MUE": (90, 200, 255), "HBS": (255, 110, 150), "BUC": (150, 240, 130), "BAH": (190, 150, 255), "TEN": (255, 255, 160)}; col = np.array([bgr(G.get(v.split("_")[0], (235, 235, 235) if not v.startswith("S") else (120, 170, 190))) for v in s.tr.vid], np.float32)
    c0 = lonlat(s, 8.0612, 47.3955); n = 30*FPS; glow = np.zeros((H, W, 3), np.float32); base = {}; Hm = camera(*c0, .735, 0, 0); bg = cv2.warpPerspective(s.w.bg, Hm, (W, H), flags=cv2.INTER_AREA).astype(np.float32); last = {}; sub = 6
    def draw(t):
        nonlocal glow
        glow *= .90; V = s.tr.at(t); P = proj(Hm, s.w.w2p(V[:, 1:3])); lay = np.zeros((H, W, 3), np.uint8)
        for v, p in zip(V[:, 0].astype(int), P):
            q = last.get(v)
            if q is not None and abs(q-p).max() < 60: cv2.line(lay, tuple(np.int32(q*16)), tuple(np.int32(p*16)), tuple(map(float, col[v])), 2, cv2.LINE_AA, 4)
            last[v] = p
        cv2.max(glow, lay.astype(np.float32), glow)
    [draw(25200 + i*2.0) for i in range(200)]; st = {"i": -1}
    def f(j):
        while st["i"] < j: st["i"] += 1; draw(25600 + st["i"]*2.4)
        t = 25600 + j*2.4; g = cv2.GaussianBlur(glow, (0, 0), 7); im = np.clip(bg + glow*.85 + g*.55, 0, 255).astype(np.uint8)
        for v, p in zip(*[(lambda V: (V[:, 0].astype(int), proj(Hm, s.w.w2p(V[:, 1:3]))))(s.tr.at(t))][0]): cv2.circle(im, tuple(np.int32(p*16)), 26, (255, 255, 255), -1, cv2.LINE_AA, 4)
        im[H-136:] = (im[H-136:]*.35).astype(np.uint8); put(im, "Aarau, one morning peak", 40, 30, 54); put(im, clock(t)[:5], 40, 96, 40, False, GREY); put(im, "Every line is one vehicle. Colour = entry road", 40, H-120, 26, False)
        for i, (k, c) in enumerate(G.items()): x = 40 + i*250; cv2.line(im, (x, H-66), (x+30, H-66), bgr(c), 6, cv2.LINE_AA); put(im, {"A1R": "Motorway link", "MUE": "Mühlemattstrasse", "HBS": "Hint. Bahnhofstr.", "BUC": "Buchserstrasse", "BAH": "Bahnhofstrasse", "TEN": "Tellistrasse"}[k], x+40, H-80, 22, False)
        put(im, "Eclipse SUMO  |  Image: swisstopo", W-16, H-32, 18, False, GREY, "r"); return im
    emit("light_trails", n, f)

def towers():
    """delay as columns: standing vehicles of the last two minutes per 15 m of road"""
    KS = (1, 14); [rec(k) for k in KS]; w = W//2 - 3; h = H-44; n = 36*FPS; T0, T1 = 25200, 28700; S = [Scene(k, world=World(k, 18, (8.0445, 47.3885, 8.0790, 47.4045), .5)) for k in KS]; Y = []
    for s in S:
        D = s.tr.D; m = D[:, 5] < 1.4; q = np.round(D[m, 2:4]/15).astype(int); cells, ix = np.unique(q, axis=0, return_inverse=True); b = np.zeros((int((T1-T0)//10)+13, len(cells)), np.float32); np.add.at(b, (np.minimum(((D[m, 0]-T0)//10).astype(int), len(b)-1), ix.ravel()), 1); dt = float(np.median(np.diff(s.tr.t))); c = np.cumsum(b*dt/60, 0); r = c.copy(); r[12:] -= c[:-12]; Y.append((s.w.w2p(cells*15.0), r))
    def f(j):
        u = j/(n-1); t = T0 + 300 + (T1-T0-300)*u; im = canvas()
        for c, s in enumerate(S):
            x0 = c*(w+6); a = lonlat(s, 8.0590, 47.3938); Hm = camera(*a, .62, -35 + 24*u, .78, w, h); v = s.frame(t, Hm, w, h, minpx=0, lights=False); P, R = Y[c]; i = (t-T0)/10; k = int(i); z = R[k]*(1-(i-k)) + R[min(k+1, len(R)-1)]*(i-k); on = np.where(z > .35)[0]; p = proj(Hm, P[on]); e = proj(Hm, P[on] + [20, 0]); sc = np.linalg.norm(e-p, axis=1)/20; o = np.argsort(p[:, 1])
            for q in o:
                if not (0 < p[q, 0] < w and 0 < p[q, 1] < h+200): continue
                hh = 34*z[on[q]]*sc[q]; b = max(3, int(9*sc[q])); x, y = p[q]; col = speedcol(max(0, 11 - 2.6*z[on[q]])); y2 = int(y-hh); cv2.rectangle(v, (int(x-b), y2), (int(x), int(y)), tuple(int(.68*q_) for q_ in col), -1); cv2.rectangle(v, (int(x), y2), (int(x+b), int(y)), col, -1); cv2.fillConvexPoly(v, np.int32([(x-b, y2), (x, y2-b*.45), (x+b, y2), (x, y2+b*.45)]), tuple(min(255, int(q_*1.25)) for q_ in col), cv2.LINE_AA)
            v[:64] = (v[:64]*.28).astype(np.uint8); cv2.rectangle(v, (0, 0), (10, 64), bgr(COL[s.k]), -1); put(v, NAME[s.k], 26, 12, 34); put(v, f"{z.sum()/2:.0f}", w-265, 6, 46, True, ORANGE, "r"); put(v, "vehicles standing", w-20, 20, 27, False, anchor="r"); im[:h, x0:x0+w] = v
        footer(im, f"{clock(t)[:5]}   height = time lost standing in the last two minutes, demand +10 %", False); return im
    emit("delay_towers", n, f)

GIFS = {"race": ("race", 14, 9, 800), "pressure": ("max_pressure_explained", 6, 10, 800), "gais": ("gais_explained", 8, 10, 800), "shockwave": ("shockwave", 12, 14, 800), "tipping": ("tipping_point", 14, 12, 800), "incident": ("incident", 6, 14, 800), "trails": ("light_trails", 4, 7, 800), "towers": ("delay_towers", 14, 6, 800), "drone": ("drone_flight", 17, 7, 720)}      # name, start [s], length [s], width [px]
def gif(name, t, d, w, fps=8, colors=96, limit=9.0):
    src, dst = os.path.join(OUT, name + ".mp4"), os.path.join(OUT, name + ".gif")
    while True:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-t", str(d), "-i", src, "-vf", f"fps={fps},scale={w}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", dst], check=True); m = os.path.getsize(dst)/1e6
        if m < limit or w < 500: print(dst, round(m, 1), "MB", w, "px", flush=True); return
        w = int(w*.88)
if __name__ == "__main__":
    A = [x for x in sys.argv[1:] if x in GIFS] or list(GIFS); drone = MV.drone
    if "--gifonly" not in sys.argv: [globals()[a]() for a in A]
    if "--gif" in sys.argv or "--gifonly" in sys.argv: [gif(*GIFS[a]) for a in A]
