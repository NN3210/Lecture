# Run Codex (GPT-6.2 Astra) jobs one after another. Run from Surveying/.
#   powershell -NoProfile -ExecutionPolicy Bypass -File notes\session07_08_20261203\codex\run_lane.ps1 -Jobs 02,03,04
# Prompt: job<NN>_prompt.md / report: job<NN>_report.md / logs: job<NN>_log.txt, job<NN>_err.txt
# (ASCII only: Windows PowerShell 5.1 misreads UTF-8 scripts without BOM.)
# windows.sandbox=unelevated: the elevated sandbox asks for admin consent (UAC) to redo its setup,
# and a hidden job waits on that prompt forever. The unelevated sandbox needs no consent.
param(
    [Parameter(Mandatory = $true)][string]$Jobs,
    [string]$Model = "gpt-6.2-astra"
)
$ErrorActionPreference = "Stop"
$dir = "notes\session07_08_20261203\codex"
$cx = Join-Path $env:APPDATA "npm\codex.cmd"
$wd = (Get-Location).Path
foreach ($j in ($Jobs -split ',')) {
    $j = $j.Trim()
    $prompt = "$dir\job${j}_prompt.md"
    if (-not (Test-Path $prompt)) {
        "job$j : prompt not found" | Out-File -Append -Encoding utf8 "$dir\lane_log.txt"
        continue
    }
    "job$j start $(Get-Date -Format 'HH:mm:ss')" | Out-File -Append -Encoding utf8 "$dir\lane_log.txt"
    $p = Start-Process -FilePath $cx `
        -ArgumentList @('exec', '-m', $Model, '-s', 'workspace-write', '-c', 'approval_policy=never', '-c', 'windows.sandbox=unelevated', '--skip-git-repo-check', '-C', '.', '-o', "$dir\job${j}_report.md", '-') `
        -WorkingDirectory $wd -RedirectStandardInput $prompt `
        -RedirectStandardOutput "$dir\job${j}_log.txt" -RedirectStandardError "$dir\job${j}_err.txt" `
        -WindowStyle Hidden -PassThru -Wait
    "job$j end   $(Get-Date -Format 'HH:mm:ss') exit $($p.ExitCode)" | Out-File -Append -Encoding utf8 "$dir\lane_log.txt"
}
