$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$VenvPy = Join-Path $ScriptDir ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPy)) {
    Write-Error "Chưa thấy môi trường $VenvPy. Hãy tạo venv và cài video_downloader_bot\requirements.txt trước."
    exit 1
}

$env:PYTHONPATH = if ($env:PYTHONPATH) { "$RootDir;$($env:PYTHONPATH)" } else { $RootDir }
& $VenvPy -m video_downloader_bot @args
exit $LASTEXITCODE
