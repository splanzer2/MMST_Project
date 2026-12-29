import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sumolib
from pyproj import Transformer
from swisstopo import get
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
G=Transformer.from_crs(4326,3857,always_xy=True)
def load(p): return sumolib.net.readNet(p,withPrograms=True,withInternal=True)
def m(net,p): return G.transform(*net.convertXY2LonLat(p[0],p[1]))
def panel(ax,net,box,z,layer='ch.swisstopo.swissimage',conn=True,labels=True,bg=True):
    x0,y0=G.transform(box[0],box[1]);x1,y1=G.transform(box[2],box[3])
    if bg: im,ext=get(*box,z,layer);ax.imshow(im,extent=ext)
    for e in net.getEdges(withInternal=False):
        for l in e.getLanes():
            s=[m(net,q) for q in l.getShape()]
            if not any(x0-60<q[0]<x1+60 and y0-60<q[1]<y1+60 for q in s): continue
            ax.plot(*zip(*s),c='cyan' if l.allows('passenger') else 'magenta',lw=1.6)
            ax.annotate('',s[-1],s[-2],arrowprops=dict(arrowstyle='-|>',color='yellow',lw=.8))
            if conn:
                for c in l.getOutgoing():
                    v=c.getViaLaneID();s2=[m(net,q) for q in net.getLane(v).getShape()] if v else [s[-1],m(net,c.getToLane().getShape()[0])]
                    col=dict(s='lime',l='red',L='red',r='orange',R='orange').get(c.getDirection(),'white');ax.plot(*zip(*s2),c=col,lw=.8)
        if labels:
            q=m(net,sumolib.geomhelper.positionAtShapeOffset(e.getShape(),e.getLength()*.5))
            if x0<q[0]<x1 and y0<q[1]<y1: ax.text(*q,e.getID(),fontsize=6,color='white',bbox=dict(fc='k',alpha=.5,pad=.5,lw=0))
    for n in net.getNodes():
        q=m(net,n.getCoord())
        if x0<q[0]<x1 and y0<q[1]<y1:
            t=n.getType();ax.plot(*q,'o',ms=9 if 'traffic' in t else 4,mfc='none',mec='red' if 'traffic' in t else 'white',mew=2)
    ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.axis('off')
