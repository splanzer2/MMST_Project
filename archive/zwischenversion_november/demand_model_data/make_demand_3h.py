"""Erweitert Demand.xml (Spitzenstunde 07-08) auf 06-09 Uhr (t=0 entspricht 06:00).
Stundenfaktoren relativ zur Spitzenstunde, PEAK_SCALE = Kalibrierung auf Netzkapazitaet."""
import re, sys
SRC, DST = sys.argv[1], sys.argv[2]
PEAK_SCALE = 0.60
HOURS = [(0, 3600, 0.6), (3600, 7200, 1.0), (7200, 10800, 0.8)]
out = []
flows = {i: [] for i in range(len(HOURS))}
for line in open(SRC, encoding='utf-8'):
    if '<flow ' in line:
        fid = re.search(r'id="([^"]+)"', line).group(1)
        vph = float(re.search(r'vehsPerHour="([\d.]+)"', line).group(1))
        for i, (b, e, f) in enumerate(HOURS):
            l = line.replace(f'id="{fid}"', f'id="{fid}_h{6+i:02d}"')
            l = re.sub(r'begin="\d+"', f'begin="{b}"', l)
            l = re.sub(r'end="\d+"', f'end="{e}"', l)
            l = re.sub(r'vehsPerHour="[\d.]+"', f'vehsPerHour="{vph*f*PEAK_SCALE:.2f}"', l)
            flows[i].append(l)
    elif '</routes>' in line:
        tail = line
    else:
        out.append(line)
for i in flows:
    out.append(f'    <!-- Stunde {6+i:02d}-{7+i:02d} Uhr -->\n')
    out.extend(flows[i])
out.append(tail)
open(DST, 'w', encoding='utf-8').writelines(out)
