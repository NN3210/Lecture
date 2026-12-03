# Run Codex CLI jobs one at a time (a "specialist lane"). ASCII-only on purpose (Windows PowerShell 5.1
# reads a BOM-less UTF-8 script as the ANSI code page, and a non-ASCII comment can swallow the next line).
#
# Each job NN needs <Dir>\job<NN>_prompt.md. The runner writes, in the same folder:
#   job<NN>_report.md  final message of the agent     job<NN>_log.txt / job<NN>_err.txt  stdout / stderr
#   lane_log.txt       start / end / exit code of every job
#
# Usage (from the project working directory):
#   powershell -ExecutionPolicy Bypass -File run_lane.ps1 -Dir notes\session\codex -Jobs "01,02" -Model <model>
#     -DryRun            print the command lines only (nothing is started, nothing is logged)
#     -Force             rerun jobs whose report already exists
#     -TimeoutMin 40     stop the lane when a job runs longer than this (the job is NOT killed; its pid is logged)
#     -Config "k=v"      extra "codex -c" overrides. Anything that weakens the sandbox needs the user's consent first.
#
# The sandbox is limited to read-only / workspace-write here on purpose. Logs may contain the home directory
# path: scrub them before committing to a public repository.
param(
    [Parameter(Mandatory = $true)][string]$Dir,
    [Parameter(Mandatory = $true)][string]$Jobs,
    [string]$WorkDir = "",
    [string]$Model = "",
    [ValidateSet("read-only", "workspace-write")][string]$Sandbox = "workspace-write",
    [string[]]$Config = @(),
    [string]$Codex = "",
    [int]$TimeoutMin = 0,
    [switch]$Force,
    [switch]$DryRun
)
$ErrorActionPreference = "Stop"

if ($WorkDir -eq "") { $WorkDir = (Get-Location).Path }
$WorkDir = (Resolve-Path -LiteralPath $WorkDir).Path
if ([System.IO.Path]::IsPathRooted($Dir)) { $laneDir = $Dir } else { $laneDir = Join-Path $WorkDir $Dir }
if (-not (Test-Path -LiteralPath $laneDir)) { throw "lane directory not found: $Dir" }

if ($Codex -eq "") {
    $cand = Join-Path $env:APPDATA "npm\codex.cmd"
    if (Test-Path -LiteralPath $cand) {
        $Codex = $cand
    } else {
        $cmd = Get-Command codex -ErrorAction SilentlyContinue
        if ($null -eq $cmd) { throw "codex CLI not found; pass -Codex <path>" }
        $Codex = $cmd.Source
    }
}

$laneLog = Join-Path $laneDir "lane_log.txt"

function Write-LaneLog([string]$Message) {
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    if (-not $DryRun) { Add-Content -LiteralPath $laneLog -Value $line -Encoding utf8 }
    Write-Output $line
}

function Format-Arg([string]$Value) {
    if ($Value -match '\s') { return '"' + $Value + '"' }
    return $Value
}

$jobList = $Jobs -split "," | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
foreach ($j in $jobList) {
    $prompt = Join-Path $laneDir "job${j}_prompt.md"
    $report = Join-Path $laneDir "job${j}_report.md"
    $reportArg = Join-Path $Dir "job${j}_report.md"

    if (-not (Test-Path -LiteralPath $prompt)) {
        Write-LaneLog "job $j SKIP (no prompt file)"
        continue
    }
    if ((Test-Path -LiteralPath $report) -and -not $Force) {
        Write-LaneLog "job $j SKIP (report exists; use -Force to rerun)"
        continue
    }

    $a = @("exec")
    if ($Model -ne "") { $a += @("-m", $Model) }
    $a += @("-s", $Sandbox, "-c", "approval_policy=never")
    foreach ($c in $Config) { $a += @("-c", (Format-Arg $c)) }
    $a += @("--skip-git-repo-check", "-C", ".", "-o", (Format-Arg $reportArg), "-")

    if ($DryRun) {
        Write-Output ("DRYRUN job {0}: codex {1}" -f $j, ($a -join " "))
        continue
    }

    if ((Test-Path -LiteralPath $report) -and $Force) { Remove-Item -LiteralPath $report -Confirm:$false }
    Write-LaneLog "job $j START"
    $p = Start-Process -FilePath $Codex -ArgumentList $a -WorkingDirectory $WorkDir `
        -RedirectStandardInput $prompt `
        -RedirectStandardOutput (Join-Path $laneDir "job${j}_log.txt") `
        -RedirectStandardError (Join-Path $laneDir "job${j}_err.txt") `
        -WindowStyle Hidden -PassThru
    $null = $p.Handle   # keep the handle so that ExitCode is available after the process ends

    if ($TimeoutMin -gt 0) {
        $done = $p.WaitForExit($TimeoutMin * 60000)
    } else {
        $p.WaitForExit()
        $done = $true
    }
    if (-not $done) {
        Write-LaneLog ("job {0} TIMEOUT after {1} min (pid {2} left running; lane stopped)" -f $j, $TimeoutMin, $p.Id)
        break
    }
    Write-LaneLog ("job {0} END exit={1} report={2}" -f $j, $p.ExitCode, (Test-Path -LiteralPath $report))
}
