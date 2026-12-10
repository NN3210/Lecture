# Wait until an earlier job has ended in lane_log.txt, then run the next jobs in the same lane. ASCII only.
# Usage (from Surveying/, detached):
#   Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','notes\session09_20261210\codex\chain_lane.ps1','-After','04','-Jobs','05,06' -WindowStyle Hidden
param(
    [Parameter(Mandatory = $true)][string]$After,
    [Parameter(Mandatory = $true)][string]$Jobs,
    [string]$Sandbox = "workspace-write",
    [int]$TimeoutMin = 60,
    [int]$MaxWaitMin = 180
)
$ErrorActionPreference = "Stop"
$work = (Get-Location).Path
$lane = Join-Path $work "notes\session09_20261210\codex"
$log = Join-Path $lane "lane_log.txt"
$runner = Join-Path $env:USERPROFILE ".claude\skills\spec-driven-production\scripts\run_lane.ps1"
$needle = "job " + $After + " END"
$deadline = (Get-Date).AddMinutes($MaxWaitMin)
while ((Get-Date) -lt $deadline) {
    if ((Test-Path $log) -and (Select-String -Path $log -SimpleMatch $needle -Quiet)) { break }
    Start-Sleep -Seconds 20
}
if (-not (Select-String -Path $log -SimpleMatch $needle -Quiet)) {
    Add-Content -Path $log -Value ((Get-Date -Format "yyyy-MM-dd HH:mm:ss") + " chain gave up waiting for job " + $After) -Encoding utf8
    exit 1
}
Start-Sleep -Seconds 10
& $runner -Dir $lane -Jobs $Jobs -WorkDir $work -Model "gpt-6.2-astra" -Sandbox $Sandbox -TimeoutMin $TimeoutMin
