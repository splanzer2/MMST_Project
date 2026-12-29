# Literature and data sources

| Source | Used for |
|---|---|
| Varaiya, P. (2013): Max pressure control of a network of signalized intersections. Transportation Research Part C 36, 177-195. | Control law of scenario 2 and variants 11 and 12: the stage with the largest difference between upstream and downstream queues gets green. |
| Kouvelas, A., Lioris, J., Fayazi, S. A., Varaiya, P. (2014): Maximum pressure controller for stabilizing queues in signalized arterial networks. Transportation Research Record 2421. https://doi.org/10.3141/2421-15 | Practical form of max-pressure on arterials. |
| Liu, H., Gayah, V. V. (2022): A novel max pressure algorithm based on traffic delay. https://arxiv.org/abs/2202.03290 | Delay term in the pressure, which prevents long waits on minor approaches. |
| Gershenson, C. (2005): Self-organizing traffic lights. Complex Systems 16, 29-53. https://arxiv.org/abs/nlin/0411066 | Variant 7. |
| Keyvan-Ekbatani, M., Kouvelas, A., Papamichail, I., Papageorgiou, M. (2012): Exploiting the fundamental diagram of urban networks for feedback-based gating. Transportation Research Part B 46(10), 1393-1403. https://doi.org/10.1016/j.trb.2012.06.008 | Variant 8: PI regulator on the number of vehicles in the centre. |
| Papageorgiou, M., Hadj-Salem, H., Blosseville, J.-M. (1991): ALINEA: A local feedback control law for on-ramp metering. Transportation Research Record 1320, 58-64. https://trid.trb.org/view/365587 | Control law of scenario 3 (also course lecture on ramp metering). |
| Akcelik, R. (2004): Roundabouts with unbalanced flow patterns. https://www.sidrasolutions.com/learn/publications/roundabouts-unbalanced-flow-patterns and (2005): Capacity and performance analysis of roundabout metering signals. https://www.sidrasolutions.com/learn/publications/capacity-and-performance-analysis-roundabout-metering-signals | Scenario 3 and variant 13: part-time metering creates gaps for the approach that suffers from the circulating flow. |
| Alvarez Lopez, P. et al. (2018): Microscopic traffic simulation using SUMO. IEEE ITSC, 2575-2582. https://doi.org/10.1109/ITSC.2018.8569938 | Simulator. |
| Kanton Aargau (2019): Verkehrsmanagement Aarau, Steuer- und Leitdefinitionen. https://www.ag.ch/media/kanton-aargau/bvu/mobilitaet-und-verkehr/verkehrsmanagement/region-aarau/vm-aarau-steuer-und-leitdefintionen-schlussbericht.pdf | Independent evidence: Kreuzplatz at level of service D in the morning peak (p. 20), reduced saturation flow of 1600 pcu/h on the ramp Gais to Kreuzplatz (p. 20), metered inflow of 860 veh/h from Rohrerstrasse (p. 72), better control of the Kreuzplatz could shorten the queue towards Gais (p. 68). |
| Kanton Aargau: Neugestaltung Buchser-/Suhrer-/Tramstrasse. https://www.ag.ch/de/themen/mobilitaet-verkehr/strasseninfrastruktur/strassenprojekte/aarau-buchs-suhr | Problem statement: regular queues between Kreuzplatz and Gais in the peak hours. |

Only abstracts and catalogue entries of the journal papers were read, not the full texts. The cantonal report was read in extracts.

## Data

| Data | Source |
|---|---|
| Traffic counts 2025, seven stations | Kanton Aargau, Departement BVU, Abteilung Verkehr, https://www.ag.ch/de/themen/mobilitaet-verkehr/verkehrsdaten/verkehrserhebungen |
| Morning peak link volumes, national passenger transport model NPVM | Bundesamt fuer Raumentwicklung ARE, layer `ch.are.belastung-personenverkehr-strasse`, https://www.are.admin.ch/npvm |
| Population 2025 and jobs (FTE) 2023 per hectare | Bundesamt fuer Statistik (STATPOP, STATENT), layers `ch.bfs.volkszaehlung-bevoelkerungsstatistik_einwohner` and `ch.bfs.betriebszaehlungen-beschaeftigte_vollzeitaequivalente` on api3.geo.admin.ch |
| Road network | OpenStreetMap contributors, ODbL, https://www.openstreetmap.org |
| Aerial image and map | swisstopo, SWISSIMAGE and national map, https://www.swisstopo.admin.ch |
| Typical travel times Tuesday 07:30 and 08:30 | TomTom Routing API, queried 28 December 2026 for 12 January 2027 |
