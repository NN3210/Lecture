# Export a pptx to PDF and per-slide PNG through PowerPoint (COM) without touching other open presentations.
# - If PowerPoint is already running, attach to it and close only the file opened here (never Quit).
# - If PowerPoint was not running, start it and Quit at the end (only when no presentation is left open).
# Keep this file ASCII-only: Windows PowerShell 5.1 reads a BOM-less script in the ANSI code page,
# and multi-byte UTF-8 text in a comment can swallow the following line.
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx <path.pptx> [-Pdf <path.pdf>] [-PngDir <dir>] [-Width 1600] [-NoPdf] [-NoPng]
param(
    [Parameter(Mandatory = $true)][string]$Pptx,
    [string]$Pdf = "",
    [string]$PngDir = "",
    [int]$Width = 1600,
    [switch]$NoPdf,
    [switch]$NoPng
)
$ErrorActionPreference = "Stop"
$Pptx = (Resolve-Path -LiteralPath $Pptx).Path
if ($Pdf -eq "") { $Pdf = [System.IO.Path]::ChangeExtension($Pptx, ".pdf") }
$Pdf = [System.IO.Path]::GetFullPath($Pdf)
if ($PngDir -eq "") { $PngDir = Join-Path (Split-Path $Pptx) "preview" }
$PngDir = [System.IO.Path]::GetFullPath($PngDir)

$wasRunning = $null -ne (Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    # Open(FileName, ReadOnly = msoTrue (-1), Untitled = msoFalse (0), WithWindow = msoFalse (0))
    $pres = $app.Presentations.Open($Pptx, -1, 0, 0)
    if ($null -eq $pres) { throw "PowerPoint did not open the file: $Pptx" }
    $n = $pres.Slides.Count
    if (-not $NoPdf) {
        # 32 = ppSaveAsPDF
        $pres.SaveAs($Pdf, 32)
        Write-Output "PDF: $Pdf ($n slides)"
    }
    if (-not $NoPng) {
        New-Item -ItemType Directory -Force $PngDir | Out-Null
        Get-ChildItem -LiteralPath $PngDir -Filter "slide_*.png" -ErrorAction SilentlyContinue | Remove-Item -Force -Confirm:$false
        $h = [int]($Width * 9 / 16)
        foreach ($s in $pres.Slides) {
            $out = Join-Path $PngDir ("slide_{0:D3}.png" -f $s.SlideIndex)
            $s.Export($out, "PNG", $Width, $h)
        }
        Write-Output "PNG: $PngDir ($n files)"
    }
} finally {
    if ($null -ne $pres) {
        $pres.Close()
        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres)
    }
    if (-not $wasRunning) {
        try { if ($app.Presentations.Count -eq 0) { $app.Quit() } } catch {}
    }
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
