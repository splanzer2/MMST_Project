# Calibration and validation

Script: `tools/calibrate.py`. Data: `simulation_analysis/results/calibration.csv`.

## Method

1. Latin hypercube with 24 sets over eight parameters (car-following time gap, imperfection, mean and deviation of the speed factor, minimum gap, acceleration, impatience at yield lines, truck time gap), plus the initial set, one seed each. The initial set uses the SUMO defaults for the car-following parameters; truck length (12 m) and impatience (0.30, SUMO default 0) are our own. Truck values are coupled to the car values except for the time gap.
2. Objective: mean absolute relative travel time error on six relations, 07:00 to 08:00, against TomTom typical times for Tuesday 07:30, plus 0.02 times the mean GEH and a penalty for teleports.
3. The three best sets and the initial set were repeated with three more seeds. Practical ties (0.002) are decided by the smaller bias.
4. Validation with data not used in the search: TomTom times for 08:30 and six further seeds.

## Result

| Parameter | Initial car | Calibrated car | Initial truck | Calibrated truck | Search range (car) |
|---|---|---|---|---|---|
| Time gap tau [s] | 1.00 | 0.81 | 1.00 | 1.62 | 0.8 to 1.5 (truck 1.0 to 1.8) |
| Imperfection sigma | 0.50 | 0.35 | 0.50 | 0.35 | 0.2 to 0.7 |
| Speed factor, mean | 1.00 | 0.917 | 1.00 | 0.897 | 0.90 to 1.08 |
| Speed factor, deviation | 0.10 | 0.125 | 0.05 | 0.075 | 0.05 to 0.15 |
| Minimum gap [m] | 2.5 | 2.51 | 2.5 | 2.81 | 1.5 to 3.0 |
| Acceleration [m/s2] | 2.6 | 2.21 | 1.3 | 1.10 | 1.6 to 2.8 |
| Impatience | 0.30 | 0.24 | 0.30 | 0.24 | 0.1 to 0.5 |

Mean of four seeds:

| Set | Objective | Travel time error 07:30 | Bias 07:30 | Error 08:30 (not used) | Mean GEH |
|---|---|---|---|---|---|
| Initial set | 0.115 | 9.8 % | -9.7 % | 17.6 % | 0.84 |
| 11 | 0.094 | 7.6 % | -5.8 % | 15.5 % | 0.87 |
| **22 (chosen)** | 0.095 | 7.8 % | -1.7 % | 10.2 % | 0.86 |
| 17 | 0.261 | 9.1 % | +3.2 % | 15.0 % | 1.00 |

## Final base model, ten seeds

![Calibration](img/fig_calibration.png)

* Counts: all 39 hourly directional volumes have GEH < 5 in every seed. The largest single value is 4.1, the largest GEH of the ten-seed mean is 1.4. The counts were used in the estimation of the demand, so this is a fit, not an independent validation.
* Travel times 07:00 to 08:00 (mean of ten seeds against TomTom):

| Relation | Simulated [s] | TomTom 07:30 [s] | Difference |
|---|---|---|---|
| MUE > A1R | 291 | 271 | +7.5 % |
| A1R > MUE | 240 | 229 | +4.6 % |
| BUC > MUE | 169 | 208 | -18.7 % |
| HBS > A1R | 246 | 254 | -3.3 % |
| BAH > A1R | 252 | 241 | +4.5 % |
| A1R > BAH | 297 | 318 | -6.6 % |
| **Mean** | | | **7.5 % absolute, -2.0 % bias** |

## Limits

* The network delay reacts strongly to the parameters: between 43 and 184 s per vehicle over all sets, because the network works close to capacity. The absolute delay level is therefore less certain than the comparison of scenarios, which all use the same set.
* The initial time gap of 1.0 s also gives a fair fit. The low value of 0.81 s compensates for the lower desired speed.
* TomTom gives one typical value per relation without a spread. The weakest relation is Buchserstrasse to Muehlemattstrasse (-18.7 %).
* The search used one seed. Sets 5, 19 and 23 reach similar values in that single seed.
