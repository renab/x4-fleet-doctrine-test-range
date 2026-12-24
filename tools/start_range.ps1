# Launch only the dedicated test profile. Supply a known clean baseline digest.
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$BaselineSha256,
    [string]$SteamPath = (Join-Path ${env:ProgramFiles(x86)} 'Steam\steam.exe')
)
$ErrorActionPreference='Stop'
$lab=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Egosoft\X4\871010'
$save=Join-Path $lab 'save\save_001.xml.gz'
$log=Join-Path $lab 'JFR-debug.log'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $save).Hash -ne $BaselineSha256) {throw 'Lab slot 1 differs from the known baseline'}
[xml]$profile=Get-Content -LiteralPath "$lab\content.xml" -Raw
if (!$profile.SelectSingleNode('/content/extension[@id="renab_fleet_doctrine_range" and @enabled="true"]')) {throw 'Range disabled'}
if (Get-Process X4 -ErrorAction SilentlyContinue) {throw 'X4 already running'}
if (!$PSCmdlet.ShouldProcess('Fleet Doctrine Test Range, slot 1','Launch isolated X4 and run the installed fixture')) {return}
$start=Get-Date
Start-Process -FilePath $SteamPath -WindowStyle Hidden -ArgumentList '-applaunch 392160 -personalfolderid 871010 -module renab_jfr_lab -load save_001 -skipintro -scriptlogfiles -debug all -logfile JFR-debug.log -noworkshopsync -nocputhrottle -nosound'
do {
    Start-Sleep -Seconds 2
    if (!(Test-Path -LiteralPath $log) -or (Get-Item -LiteralPath $log).LastWriteTime -lt $start) {continue}
    $lines=Select-String -LiteralPath $log -SimpleMatch -Pattern 'id: renab_fleet_doctrine_range',"gamestart 'renab_jfr_lab'","Loading saved game 'save_001', second pass",'[JFR] armed module=renab_jfr_lab'
    if ($lines -and ($lines.Pattern | Sort-Object -Unique).Count -eq 4) {
        Write-Output 'Confirmed slot 1, isolated lab and active observer'
        return
    }
} while ((Get-Date) -lt $start.AddMinutes(5))
throw 'Could not confirm a fresh range load. Inspect the isolated debug log before proceeding.'
