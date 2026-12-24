# Patrol regroup verification on 1.65

The [1.64 paired run](A-G-review.md) exposed two remote failures. Both involved a patrol being hit while returning to a commander that still had an Attack order. The [proposed change](https://github.com/renab/x4-fleet-doctrine/commit/d4188a7) defers automatic counterattacks on the exact CAP Follow order throughout regrouping. Strike Reserve retains its original conditions. The patch does not cancel a new order, change turret settings or suppress flight.

## Focused repeat

Five runs of each affected formation in each sector produced 20 successful withdrawals. Both additional overlapping raids passed as well. There were no sampled late attackers, no rejected group requests and no remaining global control slots or groups. See [all 22 observations](Regroup-165.json). Keep them separate from the [1.64 comparison](A-G.md).

| Configuration | Nearby withdrawals | Remote withdrawals | Nearby losses | Remote losses |
|---|---:|---:|---:|---:|
| F | 5/5 | 5/5 | 0 | 0 |
| G | 5/5 | 5/5 | 13 | 0 |

## Extra stress case

The [single-sector fixture](tools/probe_regroup.py) redirected the 16 hostile bombers against individual interceptors in F and moved the synthetic commander 14 km behind the starting center at 50 seconds. Its Attack order was still active. This deliberately forced unusual geometry and is excluded from all cost comparisons.

There were 58 incoming attack notifications on interceptors between separation and the withdrawal command. Three occurred between consecutive samples showing an owned regroup on the same pilot, across two pilots. Twelve pilots received Flee during the trial. No sampled subordinate still had Attack from 104 to 112 seconds. No friendly ship was destroyed, and the group and slot counts ended at zero.

## Verification limit

The two-stack XML check and the 16-case predicate check passed. Only the CAP case outside recovery before a movement order changed. All logged counterattack deferrals in the paired rerun occurred after movement began. The extra stress case logged no deferral. The order outcomes passed, but the new branch lacks direct live confirmation.

Release remains on hold. Removing the extension while active also left a native Follow order in the earlier removal trial. Stop the groups with the extension enabled and save separately before disabling it.
