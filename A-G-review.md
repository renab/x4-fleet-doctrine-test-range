# What the 1.64 trials showed

**Release held.** All 35 nearby withdrawals passed. Remote withdrawals passed 33 of 35. The two failed missions remain in [the tables](A-G.md) and the [per-encounter data](A-G.json). Two extra overlapping raids passed separately. The complete run ended with zero combat slots and zero groups. The [plan](A-G-plan.md) preceded the paired run.

## Choosing a fleet for this encounter

- **B minimizes acquisition spending.** B saved 38,215,578 credits against A. Both completed all withdrawals with zero observed rebuild or ammunition cost. A retained more hull at the nearby median. Neither reliably penetrated the opposing flagship's shields during this short engagement.
- **C and D reduce hull construction time** when independent large and extra-large bays are available. Both used ammunition. D's nearby flagship low point varied from 70.72% to 90.70% hull. The extra ships do not guarantee a consistent advantage.
- **F recorded the smallest median flagship HP loss** in both modes, with 300,478 nearby and 36,000 remotely. Compared with E's otherwise identical core, F took less damage in three nearby pairs and four remote pairs. The Lancer in E had no attributed attack notifications during the scoring window. This deployment provides no evidence of useful fire from that ship. The [isolated Follow and Screen controls](Screen-trials.md) address native fire separately. Neither force lost a ship. F did fail one remote withdrawal.
- **G put the most damage on the opposing flagship** at both medians. Nearby, it dealt 760,175 hull damage and lost one to five bombers per encounter, 15 total. Rebuild and ammunition averaged 1,498,168 credits per nearby success. Remote G lost no ships and spent 637,384 credits per success including the cost of a failed mission. Its initial loaded discount against A was only 825,504 credits. Those losses can consume the initial saving in one battle.

These are withdrawal objectives at 12 km against a capital and sixteen bombers. Fewer HP lost and greater percentage of hull remaining are different measures when flagships have different maximum hull. No single fleet wins every comparison. See [resource ceilings and production assumptions](Procurement.md). A surviving hull's repair bill and shipyard queue time are unknown. A missing notification cannot establish that a weapon never fired. Paired observations share one simulation and fixed ordering.

## Failed withdrawals

In remote block three, one CAP interceptor in each of F and G switched from a doctrine regroup to a native Attack before the commander began withdrawal. Each suffered an incoming hit during the first second of regroup. Both had lost their control slots by withdrawal, and each still had an Attack order in all four samples from 104 to 112 seconds. These failures concern orders, independently of weapons continuing to fire. Both subsequently completed registry cleanup. The next test isolates automatic counterattack handling on owned regroup orders. No late Attack was observed in the other 68 encounters.

## Run quality

The two controllers spawned separate fleets in separate sectors and logged the expected attention through each objective. No group request was rejected. The longest interval between consecutive fleet samples was 2.33 simulation seconds rounded up. No Fleet Doctrine or range runtime error matched the audit. The game did report 41 other error lines, including content definitions, mission scripts, missing sector placement and one failed room lookup in orders.base. The recording does not establish the source of that lookup failure.

The process recorder sampled 545 times over 5,447 wall seconds including startup, averaging 0.82 CPU cores. The span from first encounter to last cleanup was about 5,406 simulation seconds. Five approximate cycle windows had median private memory of 5,865, 6,381, 6,387, 6,389 and 6,390 MiB. Memory rose after the first cycle and then changed by nine MiB across the next four. Working set medians remained within 3,856 to 3,900 MiB. Windows were aligned backwards from cleanup assuming normal simulation speed. Process counters cover all game work. They do not measure frame presentation or prove the absence of long-term leaks.

The [focused 1.65 follow-up](Regroup-165.md) covers the two failed formations and a separate forced-separation test.
