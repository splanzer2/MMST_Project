"""swisstopo WMTS tiles (EPSG:3857) stitched; georeferenced in web mercator metres."""
import math,os,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
C=os.environ.get('MMST_TILES',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','.cache','tiles'));R=6378137*math.pi
def merc(lon,lat): return math.radians(lon)*6378137, math.log(math.tan(math.pi/4+math.radians(lat)/2))*6378137
def tile(layer,z,x,y):
    p=f'{C}/{layer}/{z}/{x}_{y}.jpeg'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        d=urllib.request.urlopen(f'https://wmts.geo.admin.ch/1.0.0/{layer}/default/current/3857/{z}/{x}/{y}.jpeg',timeout=60).read();open(p,'wb').write(d)
    return Image.open(p).convert('RGB')
def get(lon0,lat0,lon1,lat1,z,layer='ch.swisstopo.swissimage'):
    s=2*R/2**z; x0,y0=merc(lon0,lat0);x1,y1=merc(lon1,lat1)
    a,b=int((x0+R)//s),int((x1+R)//s);c,d=int((R-y1)//s),int((R-y0)//s)
    im=Image.new('RGB',((b-a+1)*256,(d-c+1)*256)); J=[(x,y) for x in range(a,b+1) for y in range(c,d+1)]
    with ThreadPoolExecutor(4) as ex:
        for (x,y),t in zip(J,ex.map(lambda q:tile(layer,z,*q),J)): im.paste(t,((x-a)*256,(y-c)*256))
    return im,(a*s-R,(b+1)*s-R,R-(d+1)*s,R-c*s)
