# Decision log

Each row: options, criterion, choice and reason. Values are reproducible with the scripts named.

| No. | Decision | Options | Choice | Reason |
|---|---|---|---|---|
| 1 | Network depth | main roads only (interim); all roads; main and tertiary roads plus stubs | main and tertiary roads with 28 stubs (25 become neighbourhood accesses, three lie on gate roads) of at most 70 m at real side roads | Traffic of the neighbourhoods starts and ends at real junctions, but there are no unrealistic rat runs. Feedback 1. |
| 2 | Perimeter | interim perimeter; extended to the Rohr interchange | extended | Station 1392 lies east of the interchange. The motorway link A1R is the largest inflow. |
| 3 | Error correction | manual work in netedit; patch files | patch files `patch.nod.xml`, `patch2.nod.xml`, `patch.con.xml` | Reproducible from the raw OSM extract. |
| 4 | Signal type of the base | fixed time (Webster), actuated | actuated | Real plans are not public. Fixed time gives 72.7 s delay against 55.0 s, 179.0 s against 84.6 s at +10 %, with a larger TomTom error (10.6 % against 8.2 %, three seeds). Swiss main junctions are normally actuated. |
| 5 | Signal timing | | 3 s yellow, 2 s all-red, minimum greens of 6 to 15 s that cover the crossings, conflict-free stages | Assumption, usual Swiss values at 50 km/h. Pedestrian demand itself is not modelled. |
| 6 | Time step | 0.5 s, 1 s | 0.5 s | Must be well below the driver time gap (calibrated 0.81 s), otherwise the Krauss model is not collision-free. |
| 7 | Period | | 05:45 to 09:30, evaluation of all trips planned to depart 06:00 to 09:00 | 15 min warm-up, 30 min to let the last vehicles arrive. |
| 8 | Vehicle types | four (interim); two | cars incl. vans and motorcycles, trucks | The counts only separate heavy vehicles. Feedback 2. |
| 9 | Direction of station 1389 and place of station 3050 | as in the interim model; corrected | corrected | Cantonal reports: at 1389 the interim entry edge led towards Gais, which is the opposite direction. 3050 counts the one-way approach on Poststrasse from the north, not Bahnhofstrasse west. |
| 10 | Demand approach | five approaches, see below | generalised least squares plus route equilibrium | Only approach without gridlock and with all counts reproduced. |
| 11 | Uncounted gates | guess; NPVM national model | NPVM volume 07 to 08 h times 1.25, 55 % inbound | Assumption. The counts are 1.64 times NPVM over the seven stations, with 1.25 to 2.32 per station (`structure_data/npvm_station_ratio.csv`). The lower end was used. Tested with 1.0, 1.5 and 1.64, see `sensitivity.md`. |
| 12 | Neighbourhood traffic | fixed 30 % share (interim); population and jobs per hectare | 0.08 car trips per resident and 0.12 per job in the peak hour, 25 % in the opposite direction, as weak prior | Rates are assumptions, so the prior weight is low and half and 1.5 times the traffic were tested. |
| 13 | Route choice | shortest path; equilibrium | logit split over up to three routes per iteration, at most four in total (scale 0.06 1/s), five iterations of successive averages with simulated travel times | Route change falls from 9.0 % to 0.7 %. Routes are then fixed for all scenarios except variant 10. |
| 14 | Calibration target | counts; travel times | travel times on six relations (weight 1) and counts (weight 0.02 times mean GEH) | The counts already determine the demand. Driving behaviour only shows in travel times. |
| 15 | Parameter set | set 11 or 22 | set 22 | Practical tie of the objective (0.094 against 0.095), smaller bias (-1.7 % against -5.8 %). |
| 16 | Number of seeds | 3 / 5 / 10 | 3 for screening, 10 for the scenarios of the report | With 10 seeds the 95 % confidence interval of the base delay is 2.7 % of the mean, with 3 seeds 13 %. |
| 17 | Scenarios of the report | 11 variants | base (1), max-pressure (2), ALINEA metering at Gais (3) | Two traffic control measures with TraCI at the two possible bottlenecks. The bypass variants 4 and 12 reduce the delay more at +10 %, but need construction. They stay in the repository as an outlook. |
| 18 | Route guidance | main scenario; rejected variant | rejected variant (10) | +5.1 % delay today, because the network offers only few alternatives. It helps at +10 % (-18.5 %, not significant with three seeds). Feedback 3. |
| 19 | Emergency braking | zero (own acceptance target) | target not fully met | 1 to 13 events per run in scenarios 1 to 3 up to +10 % demand, at yellow onset and in merges. Up to the demand of today no collision follows. At +10 % one collision occurs in one run each of scenarios 2 and 3. Reported in section 3.4 of the report. |
| 20 | Lane use at the Gais roundabout | two circulating lanes; one | one | Aerial image. The two-lane import led to vehicles stuck on the wrong lane. |
| 21 | Roads without a count station | no target; NPVM volumes as soft targets | eight two-way NPVM volumes 07 to 08 h times 1.25, relative sigma 0.25 (counts: 0.02) | Keeps corridors between the stations plausible. The counts have priority, so the estimate deviates by 14 to 43 % from these targets, see the table below. |
| 22 | Inflow from Rohrerstrasse to the Kreuzplatz | NPVM only; directional target | 900 veh/h from 07 to 08 h, relative sigma 0.10, other hours scaled with the counts | Assumption. The canton meters this inflow down to 860 veh/h in the morning peak (see `literature.md`), so the unmetered inflow should be higher. The estimate gives 876 veh/h. |
| 23 | Weights of the start matrix | equal weights; reduced weights for implausible pairs | 1.0; 0.1 for six pairs of neighbouring gates (both directions); 0.3 between two neighbourhoods | Assumption. Traffic between these gates would normally pass outside the perimeter: BAH-HBS, BAH-LAU, MUE-LAU, IND-BUC, NEU-IND, LAU-HBS. Short trips in the centre are often made on foot, by bicycle or by bus. Another structure of the OD matrix was not tested. |
| 24 | Control law of the metering at Gais | on/off metering driven by the queue (variant 13); ALINEA | ALINEA with queue override | Known feedback law from the course, needs only three induction loops. The simple metering had almost no effect (+0.2 % today, -2.3 % at +10 %, three seeds). |
| 25 | Place of the control detectors | detector 1 at 60 m or 150 m before the yield line | 60 m; override detectors about 210 m before the metering signals | At 150 m the control reacts later and was not better in the tuning. The override detectors lie far enough upstream to allow normal metering queues. |
| 26 | Version of SUMO | system installation; pinned package | pinned 1.29.0 for all runs | With another version the base delay changes. 65 of 66 runs of scenarios 1 and 2 repeated on macOS agree exactly with the runs on Linux. |
| 27 | Signals at Gais (variant 14) | in the report as fourth scenario; variant | variant | Best mean at +10 % demand, but the gain over scenario 2 is not significant (-2.8 %, p = 0.26). |
| 28 | Protection against failed detectors | none; forced maximum red; fixed-time fallback | documented as a requirement, fallback tested | Only the fallback prevents the breakdown of the network, see `measures.md`. The controllers of scenarios 2 and 3 are unchanged. |
| 29 | Course material | copy in the repository; link | link | The course tools are maintained in the [repository of Kevin Riehl](https://github.com/DerKevinRiehl/eth_microsimulation_traffic). |

## Soft targets on roads without a count station (decision 21)

Two-way volumes from 07 to 08 h [veh/h]. Target = NPVM times 1.25. Defined in `NPVM_LINKS` in `demand_model_data/od_matrix_estimation/estimate_od.py`.

| Road section | NPVM | Target | Final OD matrix | Deviation |
|---|---|---|---|---|
| Rohrerstrasse | 1800 | 2250 | 1774 | -21 % |
| Aaretalstrasse | 1848 | 2310 | 1558 | -33 % |
| Industriestrasse | 404 | 505 | 433 | -14 % |
| Neubuchsstrasse | 717 | 896 | 583 | -35 % |
| Tellistrasse east | 668 | 835 | 978 | +17 % |
| Feerstrasse | 694 | 868 | 546 | -37 % |
| Bahnhofstrasse east | 541 | 676 | 967 | +43 % |
| Buchserstrasse at the Kreuzplatz | 871 | 1089 | 1519 | +39 % |

## Comparison of demand approaches (decision 10)

| Approach | Seeds | Teleports | Still waiting to enter at 09:30 | GEH < 5 | Mean GEH | Mean delay [s] |
|---|---|---|---|---|---|---|
| Furness, shortest path (interim approach) | 1 | 1140 | 7271 | 28 % | 13.5 | 3240 |
| `routeSampler.py` on counts | 1 | 0 | 8323 | 23 % | 12.1 | 2339 |
| Entropy method of the [course toolbox](https://github.com/DerKevinRiehl/eth_microsimulation_traffic), shortest path | 1 | 1183 | 7954 | 28 % | 14.8 | 3528 |
| Furness, `duaIterate.py` (12 iterations) | 1 | 813 | 6410 | 31 % | 13.0 | 1827 |
| **Generalised least squares, route equilibrium** | 3 | 0 | 0 | 100 % | 0.9 | 50 |

Teleports are vehicles that SUMO removes after 300 s of blocking. The approaches A to D gridlock, so one seed is enough to reject them. Script: `demand_model_data/od_matrix_estimation/compare_approaches.py`. A and C balance only the totals at the entries and exits and ignore the counts inside the network. B reproduces edge counts but may put the trips on arbitrary routes, which overloads single entries.
