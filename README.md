# Renab - Fleet Doctrine Test Range

X4: Foundations · Renab · 0.10

[Fleet Doctrine 1.68 strike control](Strike-168.md) · [Fleet Doctrine 1.67 standing doctrines](Standing-167.md) · [Fleet Doctrine 1.66 focused checks](Regroup-166.md)

Developer trials only. Disposable saves. Runs only in the dedicated Fleet Doctrine laboratory.

Developer test extension. Use only in an isolated profile with the dedicated laboratory start. Keep disabled for ordinary play. No campaign save or baseline is distributed.

## Installation

Copy the `fleet_doctrine_range` directory into X4’s `extensions` directory. The file `extensions/fleet_doctrine_range/content.xml` should be directly inside the mod directory. Check dependencies in the manifest and enable the mod in Extensions. Restart X4. Back up your saves first.

## Outer Range

For the two-sector configuration, overlay the contents of `dual/` onto the installed `fleet_doctrine_range/` directory, including the replacement language file. Keep the base directory intact for the single-sector configuration.

Development tools may require a local X4 installation, extracted schemas or external test fixtures. Game files, other mods, saves and local logs are excluded.

## Fleet comparisons

[Procurement and production](Procurement.md) covers all seven formations with fitted hulls, full ordnance and three production methods. [Paired Screen trials](Screen-trials.md) compare native Follow with Screen.

## Direct slot 1 launch

Tested on X4 8.00 with the dedicated 871010 profile. The [launcher](tools/start_range.ps1) requires the SHA256 of a known clean Test Range slot 1 backup. Store the backup independently. It refuses a different current save, a disabled range, or an existing X4 process. The installed fixture starts immediately on load. Start any log collectors first.

```powershell
$digest = (Get-FileHash -LiteralPath .\JFR-baseline.xml.gz -Algorithm SHA256).Hash
.\tools\start_range.ps1 -BaselineSha256 $digest
```

The [X4 modding guide](https://chemodun.github.io/x4/modding-support/running-x4-for-modding/) describes the module and save arguments. This launcher fixes both to the lab and checks the profile log for the second load pass and armed observer.

## Release verification

Read the [A-G results](A-G.md), [interpretation and limits](A-G-review.md), [plan](A-G-plan.md) and [initial single-sector pass](Nearby-164.md). Regenerate the tables from the aggregate observations with `python tools/report_pairs.py A-G.json`. The optional matrix generator takes a generated single-sector lab fixture as input. A live rerun requires local game files and an isolated save.
