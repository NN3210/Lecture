# Run several Codex (gpt-6-astra) jobs one after another (ASCII only: PS 5.1 reads BOM-less UTF-8 as cp932).
# Usage: powershell -NoProfile -File run_codex_chain.ps1 -Dir notes/codex/<folder> -Jobs A1,A2,B,C
# Each job reads <Dir>/job_<name>.md (waits until the file exists) and writes <Dir>/report_<name>.md.
param(
  [Parameter(Mandatory=$true)][string]$Dir,
  [Parameter(Mandatory=$true)][string]$Jobs,
  [string]$Effort = 'high'
)
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location $root
$OutputEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
foreach ($j in $Jobs.Split(',')) {
  $p = Join-Path $Dir ("job_" + $j + ".md")
  while (-not (Test-Path $p)) { Start-Sleep -Seconds 20 }
  "__START__ " + $j + " " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
  $prompt = Get-Content -Raw -Encoding UTF8 $p
  $prompt | codex exec -m gpt-6-astra -c model_reasoning_effort=$Effort -s workspace-write -C $root --skip-git-repo-check -o (Join-Path $Dir ("report_" + $j + ".md")) -
  "__DONE__ " + $j + " exit=" + $LASTEXITCODE + " " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
}
"__ALL_DONE__ " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
