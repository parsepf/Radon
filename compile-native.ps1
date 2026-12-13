param([Parameter(Mandatory=$true)][string]$File)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path $File).Path
Set-Location $PSScriptRoot
py -3 -m pip install nuitka ordered-set zstandard
if ($LASTEXITCODE) { throw 'Nuitka installation failed' }
$stage = Join-Path $PSScriptRoot 'native-build'
New-Item -ItemType Directory -Force $stage | Out-Null
$out = Join-Path $stage (([IO.Path]::GetFileNameWithoutExtension($source)) + '.py')
py -3 radon.py build $source -o $out
if ($LASTEXITCODE) { throw 'Radon translation failed' }
py -3 -m nuitka --standalone --onefile --enable-plugin=tk-inter --assume-yes-for-downloads --output-dir=$stage $out
if ($LASTEXITCODE) { throw 'Native compilation failed' }
