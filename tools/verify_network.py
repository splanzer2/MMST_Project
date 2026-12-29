"""Panels aerial image | SUMO lanes and connections for every signalised or complex junction -> docs/img/junction_*.jpg"""
from plotnet import *
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
K = dict(KP=("Kreuzplatz", 8.0550, 47.39315, .0010), GAIS=("Roundabout Gais", 8.0572, 47.39185, .0010), TRFE=("Tellirain / Poststrasse and Feerstrasse", 8.0508, 47.39408, .0011), SD=("Schwanennest and roundabout Telli west", 8.0506, 47.3952, .0013), PO=("Bahnhofstrasse / Poststrasse / Feerstrasse", 8.0508, 47.3920, .0011),
 AA=("Rohrerstrasse / Aaretalstrasse", 8.0592, 47.3955, .0010), IR=("Rohr interchange", 8.0693, 47.3982, .0012), ME=("Exit A1R / Hauptstrasse Rohr", 8.0712, 47.3987, .0010), GI=("Tellistrasse / Girixweg", 8.0576, 47.3976, .0009), K24=("Roundabout Tellistrasse K24", 8.0681, 47.4003, .0009), NR=("Roundabout Nordring", 8.0668, 47.3931, .0009), NB=("Roundabout Neubuchsstrasse", 8.0715, 47.3949, .0008), DE=("Roundabout Delfterstrasse", 8.0619, 47.3985, .0008), NM=("Roundabout Neumattstrasse", 8.0657, 47.3998, .0008), HR=("Hauptstrasse Rohr / Kuenzlimattstrasse", 8.0727, 47.3993, .0010))
if __name__ == "__main__":
    net = load(os.path.join(ROOT, "simulation_models/network_source/Network.net.xml"))
    for k, (name, x, y, r) in K.items():
        f, a = plt.subplots(1, 2, figsize=(17, 5.9)); b = (x-r, y-r*.47, x+r, y+r*.47); im, ext = get(*b, 20); x0, y0 = G.transform(*b[:2]); x1, y1 = G.transform(*b[2:])
        a[0].imshow(im, extent=ext); a[0].set_xlim(x0, x1); a[0].set_ylim(y0, y1); a[0].axis("off"); panel(a[1], net, b, 20, labels=False); a[0].set_title(f"{k}: {name}", loc="left"); a[1].set_title("SUMO lanes and connections (green straight, orange right, red left, magenta bus lane)", loc="left", fontsize=9)
        f.tight_layout(pad=.3); f.savefig(os.path.join(ROOT, f"docs/img/junction_{k}.jpg"), dpi=75, pil_kwargs=dict(quality=82)); plt.close(f)
