$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
py -3 -m venv .buildenv
if ($LASTEXITCODE) { throw 'Python environment creation failed' }
$p = '.\.buildenv\Scripts\python.exe'
& $p -m pip install pyinstaller debugpy
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
& $p -m PyInstaller --noconfirm --clean --onedir --name radon --collect-all debugpy --hidden-import tkinter --hidden-import tkinter.ttk --hidden-import tkinter.messagebox radon.py
if ($LASTEXITCODE) { throw 'Runtime build failed' }
$stage = Join-Path $PSScriptRoot 'release-windows'
# Start with a clean staging directory to prevent nested runtime copies.
if (Test-Path -LiteralPath $stage) {
    Remove-Item -LiteralPath $stage -Recurse -Force
}
New-Item -ItemType Directory -Force $stage | Out-Null
Copy-Item dist\radon "$stage\runtime" -Recurse -Force
Copy-Item vscode "$stage\vscode" -Recurse -Force
Copy-Item install-release.ps1 $stage -Force
Copy-Item 'Install Radon.bat' $stage -Force
$zip = Join-Path $PSScriptRoot 'Radon-Windows.zip'
$tempZip = Join-Path $PSScriptRoot 'Radon-Windows.pending.zip'
$maxAttempts = 12
for ($attempt = 1; $attempt -le $maxAttempts; $attempt++) {
    try {
        if (Test-Path -LiteralPath $tempZip) {
            Remove-Item -LiteralPath $tempZip -Force
        }
        Compress-Archive -Path "$stage\*" -DestinationPath $tempZip -Force -ErrorAction Stop
        Move-Item -LiteralPath $tempZip -Destination $zip -Force -ErrorAction Stop
        break
    } catch {
        if ($attempt -eq $maxAttempts) {
            throw "ZIP packaging failed after $maxAttempts attempts. Close any running Radon applications and retry compression. $($_.Exception.Message)"
        }
        Write-Warning "ZIP attempt $attempt failed. Retrying in 5 seconds: $($_.Exception.Message)"
        Start-Sleep -Seconds 5
    }
}
Write-Host 'Created Radon-Windows.zip'
