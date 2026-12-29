# Network verification

Source: OpenStreetMap extract `aarau.osm` (Overpass API, 28 December 2026). Every signalised and every complex junction was compared with the aerial image SWISSIMAGE (swisstopo). Left: image, right: SUMO lanes and connections. Images: `python tools/verify_network.py`.

**Not checked:** Street View was not used, so lane arrows hidden by trees or vehicles rest on the OSM tags. Signal positions come from OSM. The permitted movements at the Kreuzplatz were cross-checked with TomTom routing: Muehlemattstrasse to A1R is routed through the tunnel, around the Gais roundabout and back, which agrees with the OSM turn restrictions.

| Junction | Control in the model | Check | Correction (patch file or script) |
|---|---|---|---|
| Kreuzplatz (KP) | signal, 3 stages | approaches 3 / 3 / 2 / 1 lanes correct | OSM nodes joined to one junction, three separately drawn turning ways of Bahnhofstrasse merged to one approach (`prepare_osm.py`, `patch.nod.xml`, `patch.con.xml`) |
| Roundabout Gais | yield | one circulating lane, bypasses to Hintere Bahnhofstrasse and Industriestrasse correct | illegal left turn from the bypass Buchserstrasse removed (`patch.con.xml`) |
| Tellirain / Poststrasse (TR), Feerstrasse (FE) | signals, 3 and 2 stages | one-way Poststrasse and Feerstrasse correct | nodes joined |
| Schwanennest (SD) | signal, 2 stages | two lanes to Telli, one to the tunnel correct | none |
| Bahnhofstrasse / Poststrasse (PO) | signal, 2 stages | right turn only from Poststrasse correct | none |
| Rohrerstrasse / Aaretalstrasse (AA) | signal, 2 stages | correct | nodes joined |
| Rohr interchange (IR) | one controller, 4 stages | lane numbers correct | both halves share a controller, ramp turns into the two western lanes |
| Exit A1R / Hauptstrasse (ME) | signal, 2 stages | stop lines visible | signal was missing after the import, added |
| Tellistrasse / Girixweg (GI) | signal, 2 stages | correct | none |
| Roundabouts K24, Nordring, Neubuchsstrasse, Delfterstrasse, Neumattstrasse | yield | one lane, bypasses correct | signals at the Nordring roundabout belong to the railway crossing and are not modelled |

Bus lanes (Buchserstrasse, Tellistrasse, Feerstrasse) are closed to cars. On Buchserstrasse the OSM lane tag had no direction and was assigned to the inbound side.

![KP](img/junction_KP.jpg)

![GAIS](img/junction_GAIS.jpg)

![TRFE](img/junction_TRFE.jpg)

![SD](img/junction_SD.jpg)

![PO](img/junction_PO.jpg)

![AA](img/junction_AA.jpg)

![IR](img/junction_IR.jpg)

![ME](img/junction_ME.jpg)

![GI](img/junction_GI.jpg)

![K24](img/junction_K24.jpg)

![NR](img/junction_NR.jpg)

![NB](img/junction_NB.jpg)

![DE](img/junction_DE.jpg)

![NM](img/junction_NM.jpg)

![HR](img/junction_HR.jpg)

