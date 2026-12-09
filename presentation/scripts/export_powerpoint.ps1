$ErrorActionPreference = 'Stop'
$reportRoot = Split-Path -Parent $PSScriptRoot
$deckPath = Join-Path $reportRoot 'MachineGuard_AI_Presentation.pptx'
$pdfPath = Join-Path $reportRoot 'MachineGuard_AI_Presentation.pdf'
$previews = Join-Path $reportRoot 'evidence/slide_previews'
$hadPowerPoint = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$powerPoint = $null
$deck = $null
try {
    $powerPoint = New-Object -ComObject PowerPoint.Application
    # Read-only, original file, no presentation window. No user deck is edited.
    $deck = $powerPoint.Presentations.Open($deckPath, -1, 0, 0)
    $deck.SaveAs($pdfPath, 32)
    New-Item -ItemType Directory -Force $previews | Out-Null
    for ($i = 1; $i -le $deck.Slides.Count; $i++) {
        $file = Join-Path $previews ('slide-{0:D2}.png' -f $i)
        $deck.Slides.Item($i).Export($file, 'PNG', 1920, 1080)
    }
    [ordered]@{
        application = 'Microsoft PowerPoint'
        version = $powerPoint.Version
        readOnly = $true
        slidesOpened = $deck.Slides.Count
        pdfExported = (Test-Path -LiteralPath $pdfPath)
        previews = $deck.Slides.Count
        widthPoints = $deck.PageSetup.SlideWidth
        heightPoints = $deck.PageSetup.SlideHeight
    } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $reportRoot 'evidence/powerpoint_export.json') -Encoding utf8NoBOM
    Write-Output "Opened and exported $($deck.Slides.Count) slides with Microsoft PowerPoint."
} finally {
    if ($null -ne $deck) { $deck.Close() }
    if ($null -ne $powerPoint -and -not $hadPowerPoint) { $powerPoint.Quit() }
    if ($null -ne $deck) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($deck) }
    if ($null -ne $powerPoint) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($powerPoint) }
}
