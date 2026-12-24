$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
Write-Host "Building Survive The Wild Classic for Windows..." -ForegroundColor Cyan

$addBin = @()
foreach ($dll in @("prism.dll", "Tolk.dll", "nvdaControllerClient64.dll")) {
    if (Test-Path $dll) {
        $addBin += "--add-binary"
        $addBin += "$dll;."
    }
}

python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name "Survive_The_Wild_Classic" `
    --add-data "assets;assets" `
    @addBin `
    main.py

Write-Host "Build complete: dist\Survive_The_Wild_Classic.exe" -ForegroundColor Green
