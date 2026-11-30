param(
    [switch]$ScanOnly,
    [switch]$DryRun,
    [int]$MinScore = 75,
    [ValidateSet("smart", "manifest", "now")]
    [string]$UploadSchedule = "smart",
    [int]$NetworkWaitSeconds = 45
)

$ErrorActionPreference = "Stop"

# Windows API helper to keep PC awake (without turning display on) while running unattended after S3 Wake
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class WakePowerHelper {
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
            $iar = $client.BeginConnect("github.com", 443, $null, $null)
            $connected = $iar.AsyncWaitHandle.WaitOne(2500, $false)
            if ($connected -and $client.Connected) {
                $client.EndConnect($iar)
                $client.Close()
                if ($LogPath) {
                    "[WAKE-NET] Network ready on attempt $attempt at $(Get-Date -Format 'HH:mm:ss')." | Out-File -FilePath $LogPath -Append -Encoding UTF8
                }
                return $true
            }
            $client.Close()
        } catch {
            # Card mang co the dang reconnect sau khi tinh day tu Sleep S3
        }
        Start-Sleep -Seconds 3
    }
    if ($LogPath) {
        "[WAKE-NET] Warning: Network check timed out after ${TimeoutSeconds}s; continuing anyway." | Out-File -FilePath $LogPath -Append -Encoding UTF8
    }
    return $false
}

$ProjectRoot = "d:\Project\AI_video_tiktok"
$PythonExe = "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310\python.exe"
$LogDir = Join-Path $ProjectRoot "output\emulator_news\logs"
$LockFile = Join-Path $LogDir ".pipeline.lock"

# Ensure tool binaries are always resolvable inside Windows Task Scheduler's minimal environment
$RequiredDirs = @(
    "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310",
    "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310\Scripts",
    "C:\Program Files\nodejs",
    "D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin"
)
foreach ($d in $RequiredDirs) {
    if ((Test-Path $d) -and ($env:PATH -notlike "*$d*")) {
        $env:PATH = "$d;$env:PATH"
    }
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

# Prevent overlapping scheduled runs (expire stale lock after 45 minutes)
if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalMinutes -lt 45) {
        Write-Output "[SKIP] Another scheduled pipeline run is active (lock age: $([math]::Round($lockAge.TotalMinutes, 1)) min)."
        exit 0
    }
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "run_$stamp.log"

Set-Content -Path $LockFile -Value "PID=$PID Started=$(Get-Date -Format o)" -Encoding UTF8

try {
    # Prevent Windows S3 unattended 2-minute sleep while scanning/rendering/uploading (keeps monitor off)
    try {
        [WakePowerHelper]::SetThreadExecutionState([WakePowerHelper]::ES_CONTINUOUS -bor [WakePowerHelper]::ES_SYSTEM_REQUIRED) | Out-Null
    } catch {}

    Set-Location $ProjectRoot
    $startMsg = "=== EmulatorNews Scheduled Run started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ==="
    $startMsg | Out-File -FilePath $LogFile -Encoding UTF8
    "[WAKE-POWER] Execution state lock acquired (ES_SYSTEM_REQUIRED)." | Out-File -FilePath $LogFile -Append -Encoding UTF8

    if ($NetworkWaitSeconds -gt 0) {
        Wait-ForNetworkReady -TimeoutSeconds $NetworkWaitSeconds -LogPath $LogFile | Out-Null
    }

    if ($ScanOnly) {
        $argsList = @(
            "-u",
            (Join-Path $ProjectRoot "emulator_bot\pipeline.py"),
            "scan",
            "--max-per-source", "1",
            "--json-out", (Join-Path $ProjectRoot "output\emulator_news\latest_scan_report.json")
        )
    } else {
        $argsList = @(
            "-u",
            (Join-Path $ProjectRoot "emulator_bot\pipeline.py"),
            "run-once",
            "--daily-policy", "1news_3editorial",
            "--news-daily-limit", "1",
            "--editorial-daily-limit", "3",
            "--max-per-source", "1",
            "--min-score", "$MinScore",
            "--unseen-only",
            "--commit-seen",
            "--tts-provider", "edge",
            "--voice", "vi-VN-NamMinhNeural",
            "--rate", "+14%",
            "--auto-upload",
            "--upload-schedule", $UploadSchedule
        )
        if (-not $DryRun) {
            $argsList += "--upload-live"
        }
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

    # Keep latest 60 log files only
    Get-ChildItem -Path $LogDir -Filter "run_*.log" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -Skip 60 |
        Remove-Item -Force -ErrorAction SilentlyContinue

    exit $exitCode
} finally {
    try {
        [WakePowerHelper]::SetThreadExecutionState([WakePowerHelper]::ES_CONTINUOUS) | Out-Null
    } catch {}
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
