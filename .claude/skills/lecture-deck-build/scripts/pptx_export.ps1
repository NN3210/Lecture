# Export a pptx to PDF and PNG through PowerPoint (COM). Needs Windows + PowerPoint.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/pptx_export.ps1 -Pptx <path.pptx> [-Pdf <path.pdf>] [-PngDir <dir>] [-NoPng]
# PNG files are written by Presentation.Export at 1280x720; PowerPoint chooses the file names
# (on a Japanese UI: the katakana word for "slide" + number + ".PNG").
# Safety: if PowerPoint was already running, attach to it, close only the file opened here, and never Quit.
#         If this script started PowerPoint, Quit at the end only when no presentation is left open.
# Keep this file ASCII-only: Windows PowerShell 5.1 reads a BOM-less script in the ANSI code page,
# and multi-byte UTF-8 text in a comment can swallow the following line.
# SaveAs fails (E_FAIL) on "/"-separated paths, so paths are normalized to absolute "\" paths.
param(
    [Parameter(Mandatory = $true)][string]$Pptx,
    [string]$Pdf = "",
    [string]$PngDir = "",
    [switch]$NoPng
)
$ErrorActionPreference = "Stop"
$Pptx = (Resolve-Path -LiteralPath $Pptx).Path
if ($Pdf -eq "") { $Pdf = [System.IO.Path]::ChangeExtension($Pptx, ".pdf") }
$Pdf = [System.IO.Path]::GetFullPath($Pdf)
if ($PngDir -ne "") { $PngDir = [System.IO.Path]::GetFullPath($PngDir) }

$wasRunning = $null -ne (Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    # Open(FileName, ReadOnly = msoTrue (-1), Untitled = msoFalse (0), WithWindow = msoFalse (0))
    $pres = $app.Presentations.Open($Pptx, -1, 0, 0)
    if ($null -eq $pres) { throw "PowerPoint did not open the file: $Pptx" }
    # 32 = ppSaveAsPDF
    $pres.SaveAs($Pdf, 32)
    Write-Output "PDF: $Pdf ($($pres.Slides.Count) slides)"
    if (-not $NoPng) {
        if ($PngDir -eq "") { $PngDir = Join-Path (Split-Path $Pptx) "preview" }
        New-Item -ItemType Directory -Force $PngDir | Out-Null
        $pres.Export($PngDir, "PNG", 1280, 720)
        Write-Output "PNG: $PngDir"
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
