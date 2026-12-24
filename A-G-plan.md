# Fleet Doctrine 1.64 paired trial plan

The initial single-sector A–G check is separate from this series. Earlier builds and single-sector runs stay out of the paired sample.

## Design

Run five blocks of A through G in each sector. The clean observer remains in the nearby sector. Each controller creates a fresh roster and removes its actors between engagements. Keep attention fixed within each sector, with overlapping encounters staggered to separate UI requests. Use the same scripted formations and fittings each block. These repeats share one simulation and a fixed case sequence. They are descriptive, with no claim of independent random draws.

At 40 seconds the flagship attacks an Imperial II at 12 km while sixteen bombers each carrying eight proton bombs attack the friendly flagship. Move and Wait begins at 96 seconds. Release starts at 112 seconds and the last roster check is at or after 130 seconds. The objective is a surviving flagship obeying movement by 98 seconds and no sampled subordinate Attack order from 104 to 112 seconds, excluding the release instant. Continued turret fire is permitted. Check the full roster at activation, original group roles, attention, policy, casualties, and empty control registries. Report failed objectives separately. Do not convert a missing ship to a confirmed kill without a destruction event.

Compare maximum observed flagship hull lost, remaining hull percentage, enemy hull lost, event counts by role and restoration costs. Report medians and ranges by attention. Count hit notifications only as events. A single missile can cause multiple notifications. Use all replacement and ammunition costs, including failed missions, divided by successful objectives. Keep acquisition separate. Report parallel bay seconds excluding repairs, logistics, crew and stock shortages. No economic value is assigned to damage on a surviving hull.

After the five blocks, run one more F raid per sector with overlapping attack windows. Record the interval to the first interceptor attack order and first attributed event against a bomber. Score both objectives independently. Exclude these raids from the fleet comparison.

## Review criteria

Any unaccounted command rejection, crossed assignments, unrelated traffic, incorrect attention during the objective, missing census, or unfinished cleanup requires investigation before using a block. Retain the original recording. Do not replace failed missions with successful retries. A failed withdrawal counts against the fleet. A persistent unwanted order is a control failure.

Compare sustained simulation speed with the earlier 1.00 game second per real second range baseline. Inspect any block below 0.95, any unexpected sample gap longer than four simulation seconds, and any steady growth in memory across like-for-like blocks. Flag sustained CPU above the earlier 300-pilot native process reading of 3.73 cores for diagnosis. The paired workload differs from idle scale trials. These are investigation thresholds, not claims of equal work or per-script CPU cost. The offline panel budget remains 32 blackboard reads per ten-group render. Record processing time separately from presentation latency.
