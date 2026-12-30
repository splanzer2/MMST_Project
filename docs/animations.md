# Animations

[Back to the overview](../README.md)

All films are made from recorded trajectories of the simulation, drawn on the swisstopo aerial image. Each shows **one run** (seed 1), so they illustrate the results and do not prove them. The statements in the report rest on ten runs. Click a title for the film in full quality.

### [One car, four controls](media/race.mp4)
![Race](media/race.gif)

The same car drives the same route from Industriestrasse through Gais, at +10 % demand. It was chosen because its times lie closest to the medians of the 14 comparable trips: 527 s in the base, 413 s with max-pressure, 361 s with ALINEA and 356 s with max-pressure including Gais. These trips gain far more than the average vehicle, because they pass the bottleneck.

### [The queue on Industriestrasse](media/shockwave.mp4)
![Shockwave](media/shockwave.gif)

Below, every thin line is a vehicle on its way to the Kreuzplatz. Red is standing traffic. The queue starts at the yield line at Gais and grows backwards.

### [How max-pressure decides](media/max_pressure_explained.mp4)
![Max-pressure](media/max_pressure_explained.gif)

Waiting vehicles and their waiting time build up pressure. The stage with the highest pressure gets green.

### [The roundabout as a tenth controller](media/gais_explained.mp4)
![Gais](media/gais_explained.gif)

Variant 14: two signals hold the entries with priority for a few seconds when Industriestrasse waits too long. The dark red bands on the right are these moments.

### [The tipping point](media/tipping_point.mp4)
![Tipping point](media/tipping_point.gif)

Six runs at the same time. At +20 % the queue from Gais reaches back through Industriestrasse and locks the east of the network, with either control.

### [A breakdown at 07:15](media/incident.mp4)
![Breakdown](media/incident.gif)

A stopped car blocks one of two lanes before the Kreuzplatz for 15 minutes, demand of today. Results over ten runs: [measures.md](measures.md).

### [Where time is lost](media/delay_towers.mp4)
![Delay towers](media/delay_towers.gif)

The height of a column is the time that vehicles spent standing there in the last two minutes.

### [Long exposure](media/light_trails.mp4)
![Light trails](media/light_trails.gif)

Every vehicle draws a line of light in the colour of the road it came from.

### [Flight over the area](media/drone_flight.mp4)
![Flight](media/drone_flight.gif)

Motorway link, Kreuzplatz, Gais and Industriestrasse at +10 % demand, with the control of variant 14.

## Make them again

```
python run_all.py --videos
python tools/animations.py race shockwave --gif     (single films)
```

Needs ffmpeg. The trajectories are recorded first, about 90 s per scenario.
