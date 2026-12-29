# Inventory of the interim repository (`MMST_Project`)

The interim repository was only read, never changed.

## Count stations against the interim network

Red: count station (coordinates of the cantonal reports), blue: interim network, green: entry edge used there.

![Interim network and count stations](img/old_network_vs_stations.png)

| Station | Road | Finding | Consequence for the rebuild |
|---|---|---|---|
| 1389 | Hintere Bahnhofstrasse | **Directions swapped.** The entry edge leads towards Gais, which is R2 in the report. R1 (towards Rosengarten) was used. | Entry 490 / 556 / 517, exit 284 / 411 / 406 veh/h (06, 07, 08 h) |
| 3050 | Poststrasse | **Wrong road.** The station counts the one-way approach from the north. The values were used for the western arm of Bahnhofstrasse, which is not counted. | Poststrasse is modelled as its own road, Bahnhofstrasse west is an uncounted gate |
| 1392 | Aaretalstrasse A1R | Lies east of the Rohr interchange, 650 m outside the interim network. The factor 0.5 was a guess. | Interchange included, full count used at the gate |
| 1004, 1047, 1624, 3011 | | Directions correct | kept |

## Keep or rebuild

| Part | Decision | Reason |
|---|---|---|
| Count reports (7 PDF) | keep, new assignment | basis of the demand |
| Network | rebuild | only primary and secondary roads, no neighbourhood access, interchange missing, intersections split into many nodes |
| Finding on split intersections | keep | cause of the earlier gridlock |
| Demand script | rebuild | wrong assignment, zones not at real junctions |
| Two vehicle types with HGV share per station | keep, calibrate | answers the feedback |
| Scenarios 2 and 3, analysis, report | rebuild | placeholders only |
