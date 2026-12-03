# Wait until another lane (a PowerShell process) has exited, then run Codex jobs one after another.
# Run from Surveying/.
#   powershell -NoProfile -ExecutionPolicy Bypass -File notes\session07_08_20261203\codex\run_lane_after.ps1 -WaitPid 1234 -Jobs "08,10"
# (ASCII only: Windows PowerShell 5.1 misreads UTF-8 scripts without BOM.)
param(
    [Parameter(Mandatory = $true)][int]$WaitPid,
    [Parameter(Mandatory = $true)][string]$Jobs,
    [string]$Model = "gpt-6.2-astra"
)
$dir = "notes\session07_08_20261203\codex"
while (Get-Process -Id $WaitPid -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 5 }
"lane after pid $WaitPid : jobs $Jobs  $(Get-Date -Format 'HH:mm:ss')" | Out-File -Append -Encoding utf8 "$dir\lane_log.txt"
& "$dir\run_lane.ps1" -Jobs $Jobs -Model $Model
