"""Georeferenced SWISSIMAGE background and GUI settings for sumo-gui: writes simulation_models/common/{background.jpg,gui_settings.xml}. Open with: sumo-gui -c <scenario>/Configuration.sumocfg -g simulation_models/common/gui_settings.xml"""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from make_videos import World, ROOT
w = World(1, 17, (8.0445, 47.3885, 8.0790, 47.4045), .85); o = os.path.join(ROOT, "simulation_models/common"); Ai = np.linalg.inv(np.vstack([w.A, [0, 0, 1]])); h, W = w.bg.shape[:2]
c = (Ai @ np.array([[0, 0, 1], [W, 0, 1], [W, h, 1], [0, h, 1.0]]).T).T[:, :2]; x0, y0 = c.min(0); x1, y1 = c.max(0); s = 2.0; nw, nh = int((x1-x0)/s*1.6), int((y1-y0)/s*1.6); sx = (x1-x0)/nw
M = np.vstack([w.A, [0, 0, 1]]) @ np.array([[sx, 0, x0], [0, -sx, y1], [0, 0, 1.0]]); im = cv2.warpPerspective(w.bg, M, (nw, nh), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP); cv2.imwrite(o + "/background.jpg", im, [1, 82])
open(o + "/gui_settings.xml", "w").write(f"""<viewsettings>
    <scheme name="real world"/>
    <delay value="50"/>
    <viewport zoom="900" x="700" y="330"/>
    <decals><decal file="background.jpg" centerX="{(x0+x1)/2:.2f}" centerY="{(y0+y1)/2:.2f}" centerZ="0" width="{x1-x0:.2f}" height="{y1-y0:.2f}" rotation="0"/></decals>
</viewsettings>
""")
print(nw, nh, os.path.getsize(o + "/background.jpg")//1000, "kB")
