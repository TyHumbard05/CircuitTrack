$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$TempRoot = Join-Path $ProjectRoot "tmp\package-source"
$StageRoot = Join-Path $TempRoot "CircuitTrack"
$Deliverables = Join-Path $ProjectRoot "deliverables"
$OutputZip = Join-Path $Deliverables "CircuitTrack_source.zip"

if (-not $TempRoot.StartsWith($ProjectRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Temporary package path is outside the project root."
}

if (Test-Path -LiteralPath $TempRoot) {
    Remove-Item -LiteralPath $TempRoot -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $StageRoot, $Deliverables | Out-Null

$Files = git -C $ProjectRoot ls-files --cached --others --exclude-standard
$ExcludedPrefixes = @("deliverables/", "output/", "tmp/")

foreach ($Relative in $Files) {
    $Normalized = $Relative.Replace("\", "/")
    if ($ExcludedPrefixes | Where-Object { $Normalized.StartsWith($_) }) {
        continue
    }

    $Source = Join-Path $ProjectRoot $Relative
    if (-not (Test-Path -LiteralPath $Source -PathType Leaf)) {
        continue
    }

    $Destination = Join-Path $StageRoot $Relative
    $DestinationDirectory = Split-Path -Parent $Destination
    New-Item -ItemType Directory -Force -Path $DestinationDirectory | Out-Null
    Copy-Item -LiteralPath $Source -Destination $Destination
}

if (Test-Path -LiteralPath $OutputZip) {
    Remove-Item -LiteralPath $OutputZip -Force
}
Compress-Archive -Path $StageRoot -DestinationPath $OutputZip -CompressionLevel Optimal
Remove-Item -LiteralPath $TempRoot -Recurse -Force

Write-Host "Created $OutputZip" -ForegroundColor Green
