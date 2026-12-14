param(
    [ValidateSet("flow_only", "hybrid", "local_only")]
    [string]$Mode = "flow_only",
    [string]$FocusArchetypes = "miniature_asmr_timelapse,impossible_asmr_visual",
    [switch]$Live,
    [int]$NetworkWaitSeconds = 45
)

$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class ZnegopWakePowerHelper {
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
            $iar = $client.BeginConnect("zernio.com", 443, $null, $null)
            $connected = $iar.AsyncWaitHandle.WaitOne(2500, $false)
            if ($connected -and $client.Connected) {
                $client.EndConnect($iar)
                $client.Close()
                if ($LogPath) {
                    "[WAKE-NET] zernio.com reachable on attempt $attempt at $(Get-Date -Format 'HH:mm:ss')." | Out-File -FilePath $LogPath -Append -Encoding UTF8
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

$OutDir = Join-Path $ProjectRoot "output\znegop_videos"
$LogDir = Join-Path $OutDir "logs"
$LockFile = Join-Path $LogDir ".znegop_daily.lock"

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalMinutes -lt 45) {
        Write-Output "[SKIP] Another Znegop Trend Studio run is active (lock age: $([math]::Round($lockAge.TotalMinutes, 1)) min)."
        exit 0
    }
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}

$today = Get-Date -Format "yyyy-MM-dd"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "znegop_daily_$stamp.log"
Set-Content -Path $LockFile -Value "PID=$PID Started=$(Get-Date -Format o)" -Encoding UTF8

try {
    try {
        [ZnegopWakePowerHelper]::SetThreadExecutionState([ZnegopWakePowerHelper]::ES_CONTINUOUS -bor [ZnegopWakePowerHelper]::ES_SYSTEM_REQUIRED) | Out-Null
    } catch {}

    Set-Location $ProjectRoot
    $modeLabel = if ($Live) { "LIVE (tiktok_3 @znegop.studio)" } else { "DRY-RUN (Safe Mode)" }
    "=== Znegop Trend Studio [$modeLabel | mode=$Mode] started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ===" | Out-File -FilePath $LogFile -Encoding UTF8

    if ($NetworkWaitSeconds -gt 0) {
        Wait-ForNetworkReady -TimeoutSeconds $NetworkWaitSeconds -LogPath $LogFile | Out-Null
    }

    $argsList = @(
        "-u", "-m", "znegop_trend_bot.cli", "run-daily",
        "--date", $today,
        "--mode", $Mode
    )
    if ($FocusArchetypes) {
        $argsList += @("--focus-archetypes", $FocusArchetypes)
    }
    if ($Live) {
        $argsList += "--live"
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

    Get-ChildItem -Path $LogDir -Filter "znegop_daily_*.log" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -Skip 30 |
        Remove-Item -Force -ErrorAction SilentlyContinue

    exit $exitCode
} finally {
    try {
        [ZnegopWakePowerHelper]::SetThreadExecutionState([ZnegopWakePowerHelper]::ES_CONTINUOUS) | Out-Null
    } catch {}
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
