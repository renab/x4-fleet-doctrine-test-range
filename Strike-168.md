# Strike Reserve 1.68

Two isolated low-attention exercises used a synthetic hostile capital, three missile bombers and Reactive Docking. The target was deliberately unarmed to isolate launch authority and native order handling. These checks measure orders and target identity, not damage, kill rates or survivability.

Run the deckalert generator first for each case. Apply `tools/strike_modes.py STAGE_PATH GROUPS_LUA_PATH deck` or the same command with `flight`. Use only staged copies in the isolated lab. The generated Lua calls the group's request handler.

## Deck

- Fleet target, 10 km. All three remained docked during a flagship Attack at about 14.7 km.
- After switching to 25 km, all three queued Attack behind Undock by 24 seconds. The carrier stayed on Follow. The combat trace recorded the same capital for all three pilots. They rejoined after cancellation.
- Manual designation waited for Send at 48 seconds. All three held Attack at 50 seconds.
- Native travel caused an early recall. The corrected build allows guarded travel to an unarmed target while retaining exposure and order checks. The unarmed carrier also dropped its own Attack, so the next trial used an armed direct commander.

## Flight

- With 50 km selected, all three airborne bombers had Attack on the intended capital by 22 seconds. Their immediate commander held a Reserve MoveWait and the flagship had Wait. The trace recorded approved travel while engaged.
- Switching to Carrier target ended the autonomous attacks. With the commander still holding position all three were off Attack at 32 seconds.
- The direct commander attacked at 36 seconds. All three pilots held Attack on the same capital by 44 seconds. A new move at 48 seconds retired all three attacks by 50 seconds.

The map harness also checked 48 combinations of launch authority, manual source, resupply and repeat settings, both new requests and the effective 10/25/50 km labels. No live 50 km boundary or high-attention combat trial was performed.
