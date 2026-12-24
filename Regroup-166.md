# Fleet Doctrine 1.66 focused checks

## Withdrawal

A single remote F formation in the synthetic range used 25 CAP pilots and three Line ships. The fixture separated 16 pilots, sent a hostile wave and ordered the commander to withdraw at second 96. From seconds 100 through 230, all 1,848 regroup samples showed the tracked MoveWait as current and a single queued order. All 28 were back on Escort with empty queues at second 250 after release. There were no Fleet Doctrine or range script errors. This run did not record a spontaneous pre-withdrawal counterattack.

## Automatic response

The 16 role, movement and recovery checks in [test_regroup.py](https://github.com/renab/x4-fleet-doctrine/blob/v1.66/tools/test_regroup.py) isolate the changed decision. For the in-engine check, the range copied the release guard, substituted the live ship and its pilot for the interrupt context, and supplied a pending attack response. All six CAP ships deferred and the Line control did not. All seven used auto response, had a 45-second regroup order, and were outside recovery before commander movement. This exercises the actual decision with simulated input. It does not measure how often the native interrupt fires.

## Cleanup without Fleet Doctrine

The range loaded the same disposable mixed-carrier snapshot where an indefinite Line Follow previously persisted for 320 seconds. Fleet Doctrine was disabled at launch. The range replaced the original tracked orders once with the release RegroupLeg routine and then only observed the queues. The six CAP ships returned to Escort with empty queues between 46 and 51 seconds. At 136.3 seconds the Line ship had a native Attack order and its temporary order was neither active nor queued. All seven kept their commander. The test establishes that control returned to X4. It does not distinguish timer expiry from native replacement on the Line ship. No new save was written or reloaded with a 1.66 order already in flight.

## Fixtures

[Withdrawal](tools/probe_return.py) adapts the remote matrix fixture. [Cleanup](tools/probe_cleanup.py) takes the path to the Fleet Doctrine checkout, the matching mixed-carrier range XML and a separate output file. Use only with the matching active synthetic snapshot and Fleet Doctrine disabled. The fixture substitutes orders in memory. Never use a campaign save.

See the [earlier focused repeats](Regroup-165.md) and [A–G comparison](A-G-review.md). These were not repeated for 1.66.
