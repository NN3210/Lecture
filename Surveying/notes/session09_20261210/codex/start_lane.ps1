# Start the Codex lane detached (survives the 600 s foreground limit). ASCII only.
# Usage (from Surveying/):  powershell -ExecutionPolicy Bypass -File notes\session09_20261210\codex\start_lane.ps1 -Jobs "01"
param(
    [Parameter(Mandatory = $true)][string]$Jobs,
    [string]$Sandbox = "workspace-write",
    [int]$TimeoutMin = 60
)
$ErrorActionPreference = "Stop"
$work = (Get-Location).Path
$lane = Join-Path $work "notes\session09_20261210\codex"
$runner = Join-Path $env:USERPROFILE ".claude\skills\spec-driven-production\scripts\run_lane.ps1"
$tag = $Jobs -replace ",", "_"
$out = Join-Path $lane ("lane_stdout_" + $tag + ".txt")
$err = Join-Path $lane ("lane_stderr_" + $tag + ".txt")
$argList = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$runner`"", "-Dir", "`"$lane`"", "-Jobs", "`"$Jobs`"",
    "-WorkDir", "`"$work`"", "-Model", "gpt-6.2-astra", "-Sandbox", $Sandbox, "-TimeoutMin", $TimeoutMin)
$p = Start-Process -FilePath "powershell.exe" -ArgumentList $argList -RedirectStandardOutput $out -RedirectStandardError $err -WindowStyle Hidden -PassThru
Write-Output ("started pid " + $p.Id + " jobs " + $Jobs)
