param(
    [int]$Top = 20,
    [int]$MaxPerChannel = 2,
    [int]$MaxAgeDays = 21,
    [int]$NetworkWaitSeconds = 45
)

$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class TrendRadarWakePowerHelper {
    public const uint ES_CONTINUOUS = 0x80000000;
    public const uint ES_SYSTEM_REQUIRED = 0x00000001;
    [DllImport("kernel32.dll", CharSet = CharSet.Auto, SetLastError = true)]
    public static extern uint SetThreadExecutionState(uint esFlags);
}
"@ -ErrorAction SilentlyContinue

function Wait-ForNetworkReady {
    param(
        [int]$TimeoutSeconds = 45,
        [string]$LogPath = ""
    )
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    $attempt = 0
    while ((Get-Date) -lt $deadline) {
        $attempt++
        try {
            $client = New-Object System.Net.Sockets.TcpClient
            $iar = $client.BeginConnect("www.googleapis.com", 443, $null, $null)
            $connected = $iar.AsyncWaitHandle.WaitOne(2500, $false)
            if ($connected -and $client.Connected) {
                $client.EndConnect($iar)
                $client.Close()
                if ($LogPath) {
                    "[WAKE-NET] googleapis.com reachable on attempt $attempt at $(Get-Date -Format 'HH:mm:ss')." | Out-File -FilePath $LogPath -Append -Encoding UTF8
                }
                return $true
            }
            $client.Close()
        } catch {}
        Start-Sleep -Seconds 3
    }
    if ($LogPath) {
        "[WAKE-NET] Warning: Network check timed out after ${TimeoutSeconds}s; continuing anyway." | Out-File -FilePath $LogPath -Append -Encoding UTF8
    }
    return $false
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$VenvPy = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (Test-Path $VenvPy) {
    $PythonExe = $VenvPy
} else {
    $CmdPy = (Get-Command python -ErrorAction SilentlyContinue).Source
    $PythonExe = if ($CmdPy) { $CmdPy } else { "python" }
}

$OutDir = Join-Path $ProjectRoot "output\tiktok_trend_radar"
$LogDir = Join-Path $OutDir "logs"
$LockFile = Join-Path $LogDir ".trend_radar.lock"

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalMinutes -lt 20) {
        Write-Output "[SKIP] Another TikTok Trend Radar run is active (lock age: $([math]::Round($lockAge.TotalMinutes, 1)) min)."
        exit 0
    }
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}

$today = Get-Date -Format "yyyy-MM-dd"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "trend_radar_$stamp.log"
Set-Content -Path $LockFile -Value "PID=$PID Started=$(Get-Date -Format o)" -Encoding UTF8

try {
    try {
        [TrendRadarWakePowerHelper]::SetThreadExecutionState([TrendRadarWakePowerHelper]::ES_CONTINUOUS -bor [TrendRadarWakePowerHelper]::ES_SYSTEM_REQUIRED) | Out-Null
    } catch {}

    Set-Location $ProjectRoot
    "=== TikTok AI Trend Radar ($0 Free Combo) started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ===" | Out-File -FilePath $LogFile -Encoding UTF8

    if ($NetworkWaitSeconds -gt 0) {
        Wait-ForNetworkReady -TimeoutSeconds $NetworkWaitSeconds -LogPath $LogFile | Out-Null
    }

    $argsList = @(
        "-u", "-m", "tiktok_trend_radar_bot.cli", "scan",
        "--date", $today,
        "--top", "$Top",
        "--max-per-channel", "$MaxPerChannel",
        "--max-age-days", "$MaxAgeDays"
    )
    $tkFile = Join-Path $OutDir "tiktok_verification_$today.json"
    if (Test-Path $tkFile) {
        $argsList += @("--tiktok-json", $tkFile)
    }

    "Command: $PythonExe $($argsList -join ' ')" | Out-File -FilePath $LogFile -Append -Encoding UTF8
    $prevPref = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $PythonExe @argsList *>&1 | ForEach-Object {
        $line = "$_"
        Write-Output $line
        $line | Out-File -FilePath $LogFile -Append -Encoding UTF8
    }
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $prevPref

    "=== Finished at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') with exit code $exitCode ===" | Out-File -FilePath $LogFile -Append -Encoding UTF8

    Get-ChildItem -Path $LogDir -Filter "trend_radar_*.log" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -Skip 30 |
        Remove-Item -Force -ErrorAction SilentlyContinue

    exit $exitCode
} finally {
    try {
        [TrendRadarWakePowerHelper]::SetThreadExecutionState([TrendRadarWakePowerHelper]::ES_CONTINUOUS) | Out-Null
    } catch {}
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
