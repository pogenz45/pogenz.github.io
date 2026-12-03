param(
    [switch]$DryRun,
    [string]$FileName = "",
    [string]$PrivacyOverride = "",
    [switch]$IgnoreGap,
    [int]$NetworkWaitSeconds = 45
)

$ErrorActionPreference = "Stop"

# Giữ hệ thống tỉnh khi chạy tự động ngoài giờ (không bật màn hình)
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class MitFamilyWakePowerHelper {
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
                    "[WAKE-NET] Zernio reachable on attempt $attempt at $(Get-Date -Format 'HH:mm:ss')." | Out-File -FilePath $LogPath -Append -Encoding UTF8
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
$PythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $PythonExe) {
    $FallbackPy = Join-Path $env:LOCALAPPDATA "Programs\Python\Python310\python.exe"
    if (Test-Path $FallbackPy) { $PythonExe = $FallbackPy } else { $PythonExe = "python" }
}

$LogDir = Join-Path $ProjectRoot "output\mit_family_videos\logs"
$LockFile = Join-Path $LogDir ".mit_family.lock"
$FfmpegBin = "D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin"
if ((Test-Path $FfmpegBin) -and ($env:PATH -notlike "*$FfmpegBin*")) {
    $env:PATH = "$FfmpegBin;$env:PATH"
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalMinutes -lt 30) {
        Write-Output "[SKIP] Another Mit Family Uploader run is active (lock age: $([math]::Round($lockAge.TotalMinutes, 1)) min)."
        exit 0
    }
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "mit_family_run_$stamp.log"
Set-Content -Path $LockFile -Value "PID=$PID Started=$(Get-Date -Format o)" -Encoding UTF8

try {
    try {
        [MitFamilyWakePowerHelper]::SetThreadExecutionState([MitFamilyWakePowerHelper]::ES_CONTINUOUS -bor [MitFamilyWakePowerHelper]::ES_SYSTEM_REQUIRED) | Out-Null
    } catch {}

    Set-Location $ProjectRoot
    "=== Mit Family Auto-Publisher (@mit.family.vlog) started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ===" | Out-File -FilePath $LogFile -Encoding UTF8

    if ($NetworkWaitSeconds -gt 0) {
        Wait-ForNetworkReady -TimeoutSeconds $NetworkWaitSeconds -LogPath $LogFile | Out-Null
    }

    $argsList = @("-u", "-m", "mit_family_uploader_bot.cli", "run-once")
    if (-not $DryRun) { $argsList += "--live" }
    if ($FileName) { $argsList += @("--file", $FileName) }
    if ($PrivacyOverride) { $argsList += @("--privacy-override", $PrivacyOverride) }
    if ($IgnoreGap) { $argsList += "--ignore-gap" }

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

    Get-ChildItem -Path $LogDir -Filter "mit_family_run_*.log" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -Skip 60 |
        Remove-Item -Force -ErrorAction SilentlyContinue

    exit $exitCode
} finally {
    try {
        [MitFamilyWakePowerHelper]::SetThreadExecutionState([MitFamilyWakePowerHelper]::ES_CONTINUOUS) | Out-Null
    } catch {}
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
