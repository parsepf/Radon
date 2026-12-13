$ErrorActionPreference = 'Stop'
$target = Join-Path $env:LOCALAPPDATA 'Programs\Radon'
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item "$PSScriptRoot\runtime\*" $target -Recurse -Force
$ext = Join-Path $HOME '.vscode\extensions\parsecodeproductfamily.radon-language-1.0.0'
New-Item -ItemType Directory -Force $ext | Out-Null
Copy-Item "$PSScriptRoot\vscode\*" $ext -Recurse -Force
$old = [Environment]::GetEnvironmentVariable('Path','User')
if (($old -split ';') -notcontains $target) { [Environment]::SetEnvironmentVariable('Path',(($old,$target | Where-Object { $_ }) -join ';'),'User') }
& "$target\radon.exe" --version
Write-Host 'Installed. Restart VS Code and open a new terminal.'
