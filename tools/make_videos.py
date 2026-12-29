"""Videos from recorded trajectories on SWISSIMAGE: make_videos.py [follow] [drone] [timelapse] [kreuzplatz] [heatmap] [--still t]"""
import os, sys, json, math, subprocess, functools
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path[:0] = [HERE, os.path.join(ROOT, "simulation_models/network_source"), os.path.join(ROOT, "simulation_analysis"), os.path.join(ROOT, "demand_model_data/od_matrix_estimation")]
import cv2, numpy as np, sumolib
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from swisstopo import get, merc
cv2.setNumThreads(2)
RUNS = os.environ.get("MMST_RUNS", os.path.join(ROOT, "runs")); OUT = os.path.join(ROOT, "media"); FPS = 30; W, H = 1920, 1080
SCALE, BEST = 1.1, 12      # the videos compare the base with variant 12, needs build_all.py --variants
NAME = {1: "Base", 12: "Max-pressure + bypass", 4: "Gais bypass", 2: "Max-pressure"}
FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
if not os.path.exists(FB): FB, FR = "arialbd.ttf", "arial.ttf"

@functools.lru_cache(4096)
def text(s, size, bold=True, col=(255, 255, 255)):
    f = ImageFont.truetype(FB if bold else FR, size); l, t, r, b = f.getbbox(s); im = Image.new("L", (r+4, int(size*1.25))); ImageDraw.Draw(im).text((2, 0), s, font=f, fill=255); a = np.asarray(im, np.float32)[..., None]/255; return a, np.array(col[::-1], np.float32)
def put(img, s, x, y, size=30, bold=True, col=(255, 255, 255), anchor="l"):
    a, c = text(s, size, bold, col); h, w = a.shape[:2]; x = int(x - (w if anchor == "r" else w//2 if anchor == "c" else 0)); y = int(y); x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x+w, img.shape[1]), min(y+h, img.shape[0])
    if x1 <= x0 or y1 <= y0: return
    a = a[y0-y:y1-y, x0-x:x1-x]; r = img[y0:y1, x0:x1]; r[:] = (r*(1-a) + c*a).astype(np.uint8)
def box(img, x0, y0, x1, y1, alpha=.62): r = img[y0:y1, x0:x1]; cv2.convertScaleAbs(r, r, 1-alpha, 0)
clock = lambda t: f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d}"
def speedcol(v):
    p = np.array([[0, 215, 25, 28], [3, 230, 97, 1], [7, 253, 200, 70], [11, 120, 200, 240], [14, 30, 144, 255]], float); return tuple(int(np.interp(v, p[:, 0], p[:, i])) for i in (3, 2, 1))

class World:
    """aerial image and network in one pixel frame"""
    def __init__(self, k, z=19, box_=(8.0445, 47.3885, 8.0790, 47.4045), dark=.82):
        self.net = sumolib.net.readNet(os.path.join(ROOT, "simulation_models", "" if k < 4 else "variants", f"scenario_{k}_model/Network.net.xml"), withPrograms=True); im, ext = get(*box_, z); self.bg = cv2.convertScaleAbs(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), alpha=dark); self.px = (ext[1]-ext[0])/self.bg.shape[1]
        P = [n.getCoord()[:2] for n in self.net.getNodes()]; M = [merc(*self.net.convertXY2LonLat(*p)) for p in P]; A = np.c_[np.array(P), np.ones(len(P))]; Q = np.c_[(np.array(M)[:, 0]-ext[0])/self.px, (ext[3]-np.array(M)[:, 1])/self.px]; self.A = np.linalg.lstsq(A, Q, rcond=None)[0].T; self.mpp = self.px*math.cos(math.radians(47.396))
    def w2p(self, xy): return np.asarray(xy, float) @ self.A[:, :2].T + self.A[:, 2]
class Traffic:
    def __init__(self, k, scale):
        o = f"{RUNS}/rec_{k}_{scale:.2f}"; z = np.load(o + "/fcd.npz"); D = z["data"]; self.vid = [str(v) for v in z["vid"]]; self.t, self.ix = np.unique(D[:, 0], return_index=True); self.D = D; self.ix = np.append(self.ix, len(D)); self.tls = json.load(open(o + "/tls.json"))
    def at(self, t):
        """interpolated vehicles at time t: id, x, y, angle, speed, truck"""
        i = min(max(int(np.searchsorted(self.t, t, "right")) - 1, 0), len(self.t)-2); a = self.D[self.ix[i]:self.ix[i+1]]; b = self.D[self.ix[i+1]:self.ix[i+2]]; w = float((t - self.t[i])/(self.t[i+1]-self.t[i])); w = min(max(w, 0), 1); m = {int(r): j for j, r in enumerate(b[:, 1])}; j = np.array([m.get(int(r), -1) for r in a[:, 1]]); r = a[:, 1:7].copy(); ok = j >= 0; q = b[j[ok], 1:7]; dA = (q[:, 3]-r[ok, 3]+180) % 360 - 180; s = r[ok]; s[:, 1:3] += w*(q[:, 1:3]-s[:, 1:3]); s[:, 3] += w*dA; s[:, 4] += w*(q[:, 4]-s[:, 4]); r[ok] = s; return r
    def state(self, tl, t):
        s = self.tls.get(tl, []); r = None
        for a, b in s:
            if a > t: break
            r = b
        return r
def camera(cx, cy, zoom, rot=0.0, tilt=0.0, w=W, h=H):
    """homography background pixel -> screen; zoom = screen px per background px, rot in degrees, tilt 0..0.6"""
    c, s = math.cos(math.radians(rot))*zoom, math.sin(math.radians(rot))*zoom; A = np.array([[c, -s, -c*cx+s*cy], [s, c, -s*cx-c*cy], [0, 0, 1.0]]); f = h*1.35; T = np.array([[1, 0, 0], [0, math.cos(tilt), 0], [0, -math.sin(tilt)/f, 1.0]]); return np.array([[1, 0, w/2], [0, 1, h*(.5 + .12*tilt)], [0, 0, 1.0]]) @ T @ A
def proj(Hm, p): q = np.c_[p, np.ones(len(p))] @ Hm.T; w = q[:, 2:3]; r = np.clip(q[:, :2]/np.maximum(w, 1e-6), -1e4, 1e4); return np.where(w > .15, r, -5000.0)      # points behind the camera are moved out of the picture
class Scene:
    def __init__(self, k, scale=SCALE, world=None): self.k, self.w, self.tr = k, world or World(k), Traffic(k, scale); self.lights = self.build()
    def build(self):
        L = []
        for tl in self.w.net.getTrafficLights():
            for a, b, i in tl.getConnections():
                s = a.getShape(); (x0, y0), (x1, y1) = s[-2][:2], s[-1][:2]; d = math.hypot(x1-x0, y1-y0) or 1; n = (-(y1-y0)/d*1.5, (x1-x0)/d*1.5); L.append((tl.getID(), i, a.getID(), self.w.w2p([(x1+n[0], y1+n[1]), (x1-n[0], y1-n[1])])))
        return L
    def frame(self, t, Hm, w=W, h=H, mark=None, minpx=0, lights=True, bg=None):
        img = cv2.warpPerspective(self.w.bg if bg is None else bg, Hm, (w, h), flags=cv2.INTER_AREA if np.linalg.norm(Hm[:2, 0]) < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if lights:
            st = {tl: self.tr.state(tl, t) for tl in self.tr.tls}; best = {}
            for tl, i, lane, p in self.lights:
                if not st.get(tl): continue
                c = st[tl][i]; r = {"G": 3, "g": 3, "y": 2}.get(c, 1)
                if best.get(lane, (0,))[0] < r: best[lane] = (r, p)
            for r, p in best.values(): q = proj(Hm, p); cv2.line(img, tuple(np.int32(q[0]*16)), tuple(np.int32(q[1]*16)), {3: (90, 220, 60), 2: (0, 200, 255), 1: (50, 40, 235)}[r], min(12, max(2, int(3*np.linalg.norm(q[0]-q[1])/12))), cv2.LINE_AA, 4)
        V = self.tr.at(t); s = 1/self.w.mpp; P = self.w.w2p(V[:, 1:3]); a = np.radians(V[:, 3]); d = np.c_[np.sin(a), -np.cos(a)]; n = np.c_[-d[:, 1], d[:, 0]]; L = np.where(V[:, 5] > 0, 12.0, 4.6)*s; B = np.where(V[:, 5] > 0, 2.5, 1.9)*s; z = np.linalg.norm(Hm[:2, 0])
        if minpx: g = max(1, minpx/(4.6*s*z)); L = L*g; B = B*g*1.25
        C = P - d*(L/2)[:, None]; pol = np.stack([C + d*(L/2)[:, None]*i + n*(B/2)[:, None]*j for i, j in ((1, .72), (.82, 1), (-1, 1), (-1, -1), (.82, -1), (1, -.72))], 1); q = proj(Hm, pol.reshape(-1, 2)).reshape(-1, 6, 2); c = q.mean(1); vis = (c[:, 0] > -40) & (c[:, 0] < w+40) & (c[:, 1] > -40) & (c[:, 1] < h+40)
        for u in np.where(vis)[0]:
            Q = np.int32(q[u]*16)
            if not minpx: cv2.fillConvexPoly(img, Q + 28, (25, 25, 25), cv2.LINE_AA, 4)
            cv2.fillConvexPoly(img, Q, speedcol(V[u, 4]), cv2.LINE_AA, 4)
            if not minpx and z > 1.2: cv2.polylines(img, [Q], True, (20, 20, 20), 1, cv2.LINE_AA, 4)
        if mark is not None:
            m = np.where(V[:, 0] == mark)[0]
            if len(m): cv2.circle(img, tuple(np.int32(c[m[0]]*16)), int(34*16), (255, 255, 255), 3, cv2.LINE_AA, 4)
        return img
def legend(img, x, y):
    put(img, "Speed", x, y-2, 20, False)
    for i, (v, l) in enumerate(((0, "0"), (4, "15"), (8, "30"), (14, "50 km/h"))): cv2.rectangle(img, (x+72+i*78, y+3), (x+94+i*78, y+19), speedcol(v), -1); put(img, l, x+99+i*78, y-1, 19, False)
def credit(img): put(img, "Eclipse SUMO  |  Aerial image: swisstopo", W-14, H-28, 18, False, (225, 225, 225), "r")
class Video:
    def __init__(self, name): self.p = os.path.join(OUT, name + ".mp4"); os.makedirs(OUT, exist_ok=True); self.f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", self.p], stdin=subprocess.PIPE)
    def add(self, im): self.f.stdin.write(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).tobytes())
    def close(self): self.f.stdin.close(); self.f.wait(); print(self.p, round(os.path.getsize(self.p)/1e6, 1), "MB", flush=True)
def emit(name, n, fn):
    """render all frames, or with --still only the given fractions as JPEG"""
    if "--still" in sys.argv:
        for q in sys.argv[sys.argv.index("--still")+1].split(","): cv2.imwrite(f"/tmp/still_{name}_{q}.jpg", fn(int(float(q)*(n-1))), [1, 88])
        return
    v = Video(name)
    for i in range(n): v.add(fn(i))
    v.close()

def pick(A, B):
    """typical trip Nordring / Industriestrasse > Gais > west: same vehicle in both runs, duration closest to the median of each run (07:15-07:45)"""
    import metrics as M; T = {k: M.trips(f"{RUNS}/rec_{k}_{SCALE:.2f}").set_index("id") for k in (1, BEST)}; D = A.tr.D; L = np.load(f"{RUNS}/rec_1_{SCALE:.2f}/fcd.npz")["lid"]; via = {A.tr.vid[int(i)] for i in np.unique(D[D[:, 7] == list(L).index("1288179076_0"), 1])}
    x = T[1]; c = x[(x.origin.isin(["NEU", "IND", "TEN", "A1R"])) & (x.arrEdge == "337468647") & (x.depart > 26100) & (x.depart < 27900) & (x.arrival > 0) & (x.arrival < 28750) & x.index.isin(via) & (x.vtype == "pw")]; c = c[c.index.isin(T[BEST].index)]; y = T[BEST].loc[c.index]
    m1, m2 = c.duration.median(), y.duration.median(); q = (c.duration-m1).abs()/m1 + (y.duration-m2).abs()/m2; i = q.idxmin(); print("follow: n", len(c), "medians", m1, m2, "chosen", i, c.loc[i].duration, y.loc[i].duration, flush=True); return i, c.loc[i], y.loc[i]
def follow():
    A, B = Scene(1), Scene(BEST); vid, a, b = pick(A, B); S = ((A, a), (B, b)); sp = 5; dur = max(a.duration, b.duration); n = int((dur/sp + 4)*FPS); w = W//2 - 3; cam = [None, None]
    tr = []
    for s, r in S:
        i = s.tr.vid.index(vid); D = s.tr.D; q = D[D[:, 1] == i]; tr.append((i, q[:, 0], s.w.w2p(q[:, 2:4]), np.cumsum((np.diff(q[:, 5], prepend=9) < 0) & (q[:, 5] < .3) & (np.roll(q[:, 5], 1) >= .3))))
    def f(j):
        im = np.zeros((H, W, 3), np.uint8); im[:] = 20
        for c, ((s, r), (i, t, p, st)) in enumerate(zip(S, tr)):
            e = max(0.0, j/FPS*sp - 5); T = min(r.depart + e, t[-1]); g = np.exp(-.5*((t-T)/6)**2); g /= g.sum(); xy = g @ p; v = s.frame(T if r.depart + e < t[-1] else t[-1], camera(xy[0], xy[1], 1.75, 0, .35, w, H), w, H, mark=i); done = r.depart + e >= t[-1]; box(v, 0, 0, w, 118); put(v, NAME[s.k], 24, 14, 38); put(v, f"Clock {clock(T)}", 24, 66, 28, False); k = int(np.searchsorted(t, T)); k = min(k, len(t)-1)
            m = int(T - r.depart); put(v, f"Trip {m//60}:{m%60:02d} min", w-24, 14, 38, True, (120, 230, 140) if done else (255, 255, 255), "r"); put(v, f"Stops {int(st[k])}" + ("   arrived" if done else ""), w-24, 66, 28, False, anchor="r"); im[:, c*(w+6):c*(w+6)+w] = v
        box(im, 0, H-44, W, H); put(im, "Typical trip, same vehicle in both runs, demand +10 %, 5x", 20, H-36, 24, False); legend(im, 760, H-34); credit(im); return im
    emit("follow_cam_split", n, f)
def smooth(keys, u):
    k = np.array(keys, float); i = min(int(np.searchsorted(k[:, 0], u, "right")) - 1, len(k)-2); a = (u-k[i, 0])/(k[i+1, 0]-k[i, 0]); from scipy.interpolate import PchipInterpolator as Pc; return [float(Pc(k[:, 0], k[:, c])(u)) for c in range(1, k.shape[1])]
def drone(k=1):
    s = Scene(k); P = lambda lo, la: s.w.w2p([s.w.net.convertLonLat2XY(lo, la)])[0]; K = []
    for u, lo, la, z, r, tl in ((0, 8.0610, 47.3950, .24, 0, .1), (.10, 8.0690, 47.3975, .6, -12, .35), (.24, 8.0693, 47.3982, 1.25, -30, .6), (.38, 8.0600, 47.3955, .95, -48, .6), (.50, 8.0551, 47.3931, 1.55, -62, .62), (.62, 8.0551, 47.3931, 1.6, -20, .62), (.74, 8.0573, 47.3919, 1.6, 20, .6), (.86, 8.0630, 47.3932, .95, 30, .55), (1, 8.0610, 47.3950, .24, 0, .1)): x, y = P(lo, la); K.append((u, x, y, math.log(z), r, tl))
    n = 56*FPS; t0 = 27000
    def f(j):
        x, y, z, r, tl = smooth(K, j/(n-1)); t = t0 + j/FPS*4; im = s.frame(t, camera(x, y, math.exp(z), r, tl), minpx=0 if math.exp(z) > .8 else 7); box(im, 0, 0, 640, 104); put(im, "Aarau, morning peak: " + NAME[k], 22, 12, 32); put(im, f"{clock(t)}   4x real time, demand +10 %", 22, 58, 26, False); box(im, 0, H-40, W, H); legend(im, 20, H-32); credit(im); return im
    emit("drone_flight", n, f)
def timelapse():
    b = (8.0445, 47.3885, 8.0790, 47.4040); w0 = World(1, 17, b, .55); S = [Scene(1, world=w0), Scene(BEST, world=World(BEST, 17, b, .55))]; h = H//2 - 24; n = 58*FPS; import metrics as M
    x, y = w0.bg.shape[1], w0.bg.shape[0]; Hm = camera(*w0.w2p([w0.net.convertLonLat2XY(8.0612, 47.3948)])[0], .52, 0, 0, 1330, H//2 - 23)
    q = []
    for s in S: ids = [i for i, l in enumerate(np.load(f"{RUNS}/rec_{s.k}_{SCALE:.2f}/fcd.npz")["lid"]) if str(l).rsplit("_", 1)[0] in ("1288179076", "377115015", "342552525")]; D = s.tr.D; m = np.isin(D[:, 7], ids) & (D[:, 5] < 1.4); q.append(np.histogram(D[m, 0], np.append(s.tr.t, 1e9))[0])
    def f(j):
        t = 25200 + j/(n-1)*3590; im = np.zeros((H, W, 3), np.uint8); im[:] = 24
        for c, s in enumerate(S):
            v = s.frame(t, Hm, 1330, H//2 - 23, minpx=8, lights=False); y0 = c*(H//2 - 20); im[y0:y0+v.shape[0], :1330] = v; V = s.tr.at(t); put(im, NAME[s.k], 1360, y0+16, 38); k = min(int(np.searchsorted(s.tr.t, t)), len(s.tr.t)-1); a = max(k-10, 0)
            put(im, f"{len(V)}", 1360, y0+80, 60); put(im, "vehicles in the network", 1500, y0+108, 24, False); put(im, f"{V[:, 4].mean()*3.6:.0f}", 1360, y0+160, 60); put(im, "km/h mean speed", 1500, y0+188, 24, False); put(im, f"{q[c][a:k+1].mean():.0f}", 1360, y0+240, 60, True, (255, 150, 110)); put(im, "standing before the Gais", 1500, y0+252, 24, False); put(im, "roundabout (Industriestrasse)", 1500, y0+282, 24, False)
            g = q[c][:k+1]; X = np.linspace(1360, 1360 + 500*(t-25200)/3600, max(len(g)//20, 2)); Y = np.interp(np.linspace(0, max(len(g)-1, 1), len(X)), np.arange(max(len(g), 1)), np.convolve(g, np.ones(41)/41, "same") if len(g) > 41 else g); base = y0 + 450; cv2.line(im, (1360, base), (1860, base), (120, 120, 120), 1); cv2.polylines(im, [np.int32(np.c_[X, base - np.minimum(Y, 130)*.9])], False, (110, 150, 255), 3, cv2.LINE_AA)
        box(im, 0, H-40, W, H); put(im, clock(t)[:5], 20, H-40, 32); legend(im, 150, H-32); put(im, "60x real time, demand +10 %", 760, H-34, 22, False); credit(im); return im
    emit("timelapse_network", n, f)
def kreuzplatz():
    S = [Scene(1), Scene(BEST)]; w = W//2 - 3; n = 45*FPS; lanes = ("30240192", "165784446", "41529240", "89178171"); L = [np.array([i for i, l in enumerate(np.load(f"{RUNS}/rec_{s.k}_{SCALE:.2f}/fcd.npz")["lid"]) if str(l).rsplit("_", 1)[0] in lanes]) for s in S]; c0 = [s.w.w2p([s.w.net.convertLonLat2XY(8.0549, 47.3931)])[0] for s in S]
    def f(j):
        t = 27300 + j/FPS*4; im = np.zeros((H, W, 3), np.uint8); im[:] = 20
        for c, s in enumerate(S):
            v = s.frame(t, camera(*c0[c], 1.35, 0, 0, w, H), w, H); k = int(np.searchsorted(s.tr.t, t, "right"))-1; D = s.tr.D[s.tr.ix[k]:s.tr.ix[k+1]]; q = int((np.isin(D[:, 7], L[c]) & (D[:, 5] < 1.4)).sum()); box(v, 0, 0, w, 118); put(v, NAME[s.k], 24, 14, 38); put(v, f"Kreuzplatz   {clock(t)}", 24, 66, 28, False); put(v, f"{q}", w-24, 10, 60, True, (255, 150, 110), "r"); put(v, "standing vehicles", w-24, 78, 24, False, anchor="r"); im[:, c*(w+6):c*(w+6)+w] = v
        box(im, 0, H-44, W, H); put(im, "4x real time, demand +10 %", 20, H-36, 24, False); legend(im, 760, H-34); credit(im); return im
    emit("kreuzplatz_signals", n, f)
def heatmap():
    from lxml import etree; b = (8.0445, 47.3885, 8.0790, 47.4040); X = []
    for k in (1, BEST):
        w = World(k, 17, b, .38); V = {}
        for s in range(1, 6):
            for _, i in etree.iterparse(f"{RUNS}/scenario_{k}_x{SCALE:.2f}/seed{s}/edgedata.xml", tag="interval"):
                q = int((float(i.get("begin"))-20700)//900)
                for e in i:
                    if e.get("speed") and q < 13: a = V.setdefault(e.get("id"), np.zeros((13, 2))); m = float(e.get("sampledSeconds")); a[q] += (m*float(e.get("speed")), m)
                i.clear()
        X.append((w, [(w.w2p([p[:2] for p in e.getShape()]), np.where(V[e.getID()][:, 1] > 0, V[e.getID()][:, 0]/np.maximum(V[e.getID()][:, 1], 1e-9)/e.getSpeed(), np.nan), e.getLaneNumber()) for e in w.net.getEdges() if e.getID() in V]))
    n = 30*FPS; bgs = [cv2.warpPerspective(w.bg, camera(*w.w2p([w.net.convertLonLat2XY(8.0612, 47.3956)])[0], .47, 0, 0, W//2-3, H), (W//2-3, H), flags=cv2.INTER_AREA) for w, _ in X]; Hs = [camera(*w.w2p([w.net.convertLonLat2XY(8.0612, 47.3956)])[0], .47, 0, 0, W//2-3, H) for w, _ in X]; pts = [[(np.int32(proj(h, p)*16), v, l) for p, v, l in E] for (w, E), h in zip(X, Hs)]
    def f(j):
        t = 21600 + 10700*j/(n-1); u = (t-20700-450)/900; im = np.zeros((H, W, 3), np.uint8)
        for c in (0, 1):
            v = bgs[c].copy()
            for p, r, l in pts[c]:
                x = np.interp(u, np.arange(13), np.nan_to_num(r, nan=1.0)); cv2.polylines(v, [p], False, speedcol(max(x-.1, 0)*16), 3 + 2*l, cv2.LINE_AA, 4)
            box(v, 0, 0, W//2-3, 118); put(v, NAME[(1, BEST)[c]], 24, 14, 38); put(v, f"Link speed relative to the limit   {clock(t)[:5]}", 24, 66, 28, False); im[:, c*(W//2+3):c*(W//2+3)+W//2-3] = v
        box(im, 0, H-44, W, H); put(im, "Mean of 5 seeds, demand +10 %", 20, H-36, 24, False)
        for i, (r, s) in enumerate(((.1, "10 %"), (.3, "30 %"), (.55, "55 %"), (.95, "> 90 %"))): cv2.rectangle(im, (640+i*120, H-32), (664+i*120, H-14), speedcol(max(r-.1, 0)*16), -1); put(im, s, 670+i*120, H-36, 22, False)
        credit(im); return im
    emit("heatmap_speed", n, f)
if __name__ == "__main__":
    for a in ([x for x in sys.argv[1:] if x in ("follow", "drone", "timelapse", "kreuzplatz", "heatmap")] or ["follow", "drone", "timelapse", "kreuzplatz", "heatmap"]): globals()[a]()
