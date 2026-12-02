param(
 [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$RunId,
 [string]$FreeCADHome=(Join-Path $env:USERPROFILE 'AppData/Local/Programs/FreeCAD 1.1'),
 [switch]$Inspect
)
$ErrorActionPreference='Stop'
$python=Join-Path $FreeCADHome 'bin/python.exe'
$savedPath=$env:PYTHONPATH;$savedUtf8=$env:PYTHONUTF8;$savedBytecode=$env:PYTHONDONTWRITEBYTECODE
try {
 $env:PYTHONPATH=(Join-Path $FreeCADHome 'bin')+';'+(Join-Path $FreeCADHome 'lib');$env:PYTHONUTF8='1';$env:PYTHONDONTWRITEBYTECODE='1'
 $runnerArgs=@('-X','utf8',(Join-Path $PSScriptRoot 'mcu_external/r020/run.py'),'--run-id',$RunId)
 if ($Inspect) {$runnerArgs+='--inspect'}
 & $python @runnerArgs
 if ($LASTEXITCODE -ne 0) {throw 'Standalone case reconstruction or validation failed'}
} finally {$env:PYTHONPATH=$savedPath;$env:PYTHONUTF8=$savedUtf8;$env:PYTHONDONTWRITEBYTECODE=$savedBytecode}
