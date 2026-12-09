param([string]$BuildDirectory='')
$ErrorActionPreference='Stop'
$reportRoot=$PSScriptRoot
$repositoryRoot=Split-Path -Parent (Split-Path -Parent $reportRoot)
if(-not $BuildDirectory){$BuildDirectory=Join-Path $repositoryRoot '.work/report-v2-build'}
$buildRoot=[System.IO.Path]::GetFullPath($BuildDirectory)
New-Item -ItemType Directory -Force $buildRoot | Out-Null
Push-Location -LiteralPath $reportRoot
try {
    $argsTex=@('-no-shell-escape','-interaction=nonstopmode','-halt-on-error',"-output-directory=$buildRoot",'main.tex')
    & pdflatex @argsTex *> (Join-Path $buildRoot 'pass1.txt')
    if($LASTEXITCODE -ne 0){throw 'pdfLaTeX pass 1 failed; inspect pass1.txt'}
    # Relative paths avoid a Windows/Perl encoding failure on the repository's em dash.
    $biberRoot=[IO.Path]::GetRelativePath($reportRoot,$buildRoot)
    & biber "--input-directory=$biberRoot" "--output-directory=$biberRoot" 'main' *> (Join-Path $buildRoot 'biber.txt')
    if($LASTEXITCODE -ne 0){throw 'Biber failed; inspect biber.txt'}
    foreach($n in 2,3){
        & pdflatex @argsTex *> (Join-Path $buildRoot "pass$n.txt")
        if($LASTEXITCODE -ne 0){throw "pdfLaTeX pass $n failed"}
    }
    $logText=Get-Content -LiteralPath (Join-Path $buildRoot 'main.log') -Raw
    if($logText -match 'Overfull|Missing character|undefined|Please rerun|Rerun to get cross-references right'){
        throw 'Unresolved citations/references or layout problems; inspect main.log'
    }
    New-Item -ItemType Directory -Force (Join-Path $reportRoot 'output') | Out-Null
    Copy-Item -LiteralPath (Join-Path $buildRoot 'main.pdf') -Destination (Join-Path $reportRoot 'output/MachineGuard_AI_Rapport_V2_saad_template.pdf')
    Write-Output 'V2 compiled. Inspect every page before delivery.'
} finally {Pop-Location}
