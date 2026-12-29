"""Downloads the federal geodata used for the demand model from api3.geo.admin.ch (NPVM link volumes, population, jobs) and writes the two CSV files of this folder."""
import csv, json, os, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
def call(p, **q): return json.load(urllib.request.urlopen("https://api3.geo.admin.ch" + p + "?" + urllib.parse.urlencode(q), timeout=60))
B=(2645600,1248600,2648400,1250700)
def ident(layer,step=700):
    out={}
    e=B[0]
    while e<B[2]:
        n=B[1]
        while n<B[3]:
            off=0
            while True:
                r=call('/rest/services/all/MapServer/identify',geometry=f'{e},{n},{e+step},{n+step}',geometryType='esriGeometryEnvelope',layers='all:'+layer,mapExtent='0,0,1,1',imageDisplay='100,100,100',tolerance=0,sr=2056,geometryFormat='geojson',returnGeometry='true',lang='de',limit=50,offset=off)['results']
                for f in r: out[f.get('featureId',f.get('id'))]=f
                if len(r)<50: break
                off+=50
            n+=step
        e+=step
    return out
if __name__ == "__main__":
    P = {}; J = {}
    for l, year, T in (("ch.bfs.volkszaehlung-bevoelkerungsstatistik_einwohner", 2025, P), ("ch.bfs.betriebszaehlungen-beschaeftigte_vollzeitaequivalente", 2023, J)):
        for f in ident(l).values():
            q = f["properties"]
            if q["i_year"] == year: c = f["geometry"]["coordinates"][0][0]; T[(c[0]+50, c[1]+50)] = q["number"] or 0
    w = csv.writer(open(os.path.join(HERE, "population_jobs_hectare.csv"), "w", newline="")); w.writerow(["lv95_e", "lv95_n", "population_2025", "jobs_fte_2023"]); [w.writerow([*k, P.get(k, 0), J.get(k, 0)]) for k in sorted(set(P) | set(J))]
    w = csv.writer(open(os.path.join(HERE, "npvm_links.csv"), "w", newline="")); w.writerow(["nr", "dtv_fzg", "dwv_fzg", "msp_fzg", "msp_lw", "msp_lz", "coords_lv95"])
    for f in ident("ch.are.belastung-personenverkehr-strasse").values(): q = f["properties"]; w.writerow([q[k] for k in ("nr", "dtv_fzg", "dwv_fzg", "msp_fzg", "msp_lw", "msp_lz")] + [" ".join(f"{x:.0f},{y:.0f}" for x, y in f["geometry"]["coordinates"])])
