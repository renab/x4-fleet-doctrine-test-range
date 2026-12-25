# Standing doctrines in 1.67

The disposable range loaded its original baseline with Reactive Docking enabled and the carrier set to react. No campaign save was loaded. The test used the same request dispatcher as the Loadout panel. No Start request was sent.

- All nine roles acquired pilots. Three docked interceptors entered deck standby, undocked on contact and attacked. One started at 94% hull. A fourth pilot took up CAP after a separate Wait order ended.
- The same escort at 92% hull accepted Screen, Heavy Escort, Forward Screen, Siege Support and Reserve in sequence. An intervening Wait took priority. The pilot resumed Reserve without another selection. A separate defence group accepted Battle Line and Stand-off Artillery.
- Three docked bombers held in Manual Strike Reserve. The carrier's brief native Attack ended before authorization, so the first release request had no offer. Both groups returned to native control on Vanilla.
- A separate designated-target check exposed a missing radar reference in the group request context. The final package resolves the lookup explicitly and initializes the radar cache there. On the corrected run all three bombers remained docked through target designation. Manual authorization at second 18 led to Undock with Attack queued. At second 28 all three were flying under Attack with seven missiles each, down from eight. Vanilla cleared all three slots by second 36. No Fleet Doctrine or fixture errors appeared in the final strike check.

The panel checks ran in LuaJIT with simulated X4 menu callbacks for native assignment changes, target-list refresh, layout, dropdown sizing and role compatibility. The range tested orders in X4. Screen clipping at different resolutions, save reload, player-flown flagship behavior and every possible fleet composition were not exercised live. Reactive Docking logged an optional Simple Menu Options initialization error in the stripped lab profile. The fixture supplied the carrier setting directly.

[Scenario adapter](tools/standing.py) takes a staged deckalert fixture directory, the production groups.lua path and either mixed or strike. Use a fresh fixture per run and only in the disposable lab. The current mixed scenario omits the stale authorization request. The strike setup establishes hostility in both directions.
