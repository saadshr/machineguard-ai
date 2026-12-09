param([string]$BuildDirectory = '')
$ErrorActionPreference = 'Stop'
$reportRoot = Split-Path -Parent $PSScriptRoot
if (-not $BuildDirectory) {
    $repositoryRoot = Split-Path -Parent (Split-Path -Parent $reportRoot)
    $BuildDirectory = Join-Path $repositoryRoot '.work/report-build'
}
$buildRoot = [System.IO.Path]::GetFullPath($BuildDirectory)
New-Item -ItemType Directory -Force -Path $buildRoot | Out-Null
Push-Location -LiteralPath $reportRoot
try {
    $argsXe = @('-no-shell-escape','-interaction=nonstopmode','-halt-on-error',"-output-directory=$buildRoot",'main.tex')
    & xelatex @argsXe *> (Join-Path $buildRoot 'pass1.txt')
    if ($LASTEXITCODE -ne 0) { throw 'XeLaTeX pass 1 failed; inspect pass1.txt.' }
    & bibtex (Join-Path $buildRoot 'main') *> (Join-Path $buildRoot 'bibtex.txt')
    if ($LASTEXITCODE -ne 0) { throw 'BibTeX failed; inspect bibtex.txt.' }
    foreach ($passNumber in 2,3) {
        & xelatex @argsXe *> (Join-Path $buildRoot "pass$passNumber.txt")
        if ($LASTEXITCODE -ne 0) { throw "XeLaTeX pass $passNumber failed." }
    }
    $logText = Get-Content -LiteralPath (Join-Path $buildRoot 'main.log') -Raw
    if ($logText -match 'undefined|Overfull|Missing character|Rerun to get cross-references right') {
        throw 'Unresolved references, overfull boxes or missing glyphs; inspect main.log.'
    }
    $outputRoot = Join-Path $reportRoot 'output'
    New-Item -ItemType Directory -Force -Path $outputRoot | Out-Null
    Copy-Item -LiteralPath (Join-Path $buildRoot 'main.pdf') -Destination (Join-Path $outputRoot 'MachineGuard_AI_Rapport_Final.pdf')
    Write-Output 'XeLaTeX / BibTeX complete. Inspect the PDF before delivery.'
} finally { Pop-Location }
