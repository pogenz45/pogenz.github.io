param(
    [switch]$DryRun,
    [switch]$Live,
    [switch]$PreferFresh,
    [int]$DailyLimit = 4,
    [string]$Uid = "",
    [string]$Style = "",
    [ValidateSet("auto", "what_if", "explainer", "prehistoric_satire", "survival_clock")]
    [string]$Pillar = "auto",
    [ValidateSet("now", "smart", "manifest")]
    [string]$UploadSchedule = "now",
    [string]$Channels = "tiktok_2,yt_stickman",
    [ValidateSet("canvas", "pillow")]
    [string]$Engine = "canvas",
    [int]$Fps = 60,
    [int]$Workers = 4,
    [int]$NetworkWaitSeconds = 45
)

$ErrorActionPreference = "Stop"

# Windows API helper to keep PC awake (without turning display on) while running unattended after S3 Wake
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class StickmanWakePowerHelper {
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

function Resolve-StickmanPython {
    param([string]$RootDir)
    $candidates = @()
    if ($env:LOCALAPPDATA) {
        $candidates += (Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\python.exe")
        $candidates += (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe")
        $candidates += (Join-Path $env:LOCALAPPDATA "Programs\Python\Python310\python.exe")
    }
    $candidates += (Join-Path $RootDir ".venv\Scripts\python.exe")
    foreach ($cmdName in @("python", "python3")) {
        $cmd = Get-Command $cmdName -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source) {
            $candidates += $cmd.Source
        }
    }

    $seen = @{}
    foreach ($cand in $candidates) {
        if (-not $cand -or $seen.ContainsKey($cand)) { continue }
        $seen[$cand] = $true
        $exists = $false
        try { $exists = Test-Path $cand -ErrorAction Stop } catch { $exists = $false }
        if (-not $exists) { continue }
        try {
            & $cand -c "import PIL, numpy, edge_tts, aiohttp" 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                return $cand
            }
        } catch {}
        try {
            & $cand -c "import PIL, numpy, edge_tts" 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                return $cand
            }
        } catch {}
    }
    throw "Khong tim thay Python kha dung (can PIL, numpy, edge_tts) cho user '$env:USERNAME'."
}

$ProjectRoot = "d:\Project\AI_video_tiktok"
$PythonExe = Resolve-StickmanPython -RootDir $ProjectRoot
$PythonDir = Split-Path -Parent $PythonExe
$LogDir = Join-Path $ProjectRoot "output\stickman_videos\logs"
$LockFile = Join-Path $LogDir ".stickman.lock"

$RequiredDirs = @(
    $PythonDir,
    (Join-Path $PythonDir "Scripts"),
    "D:\App\ffmpeg\ffmpeg-8.0.1-essentials_build\bin"
)
foreach ($d in $RequiredDirs) {
    $okDir = $false
    try { $okDir = Test-Path $d -ErrorAction Stop } catch { $okDir = $false }
    if ($okDir -and ($env:PATH -notlike "*$d*")) {
        $env:PATH = "$d;$env:PATH"
    }
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalMinutes -lt 45) {
        Write-Output "[SKIP] Another Stickman Bot run is active (lock age: $([math]::Round($lockAge.TotalMinutes, 1)) min)."
        exit 0
    }
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "stickman_run_$stamp.log"
Set-Content -Path $LockFile -Value "PID=$PID Started=$(Get-Date -Format o)" -Encoding UTF8

try {
    try {
        [StickmanWakePowerHelper]::SetThreadExecutionState([StickmanWakePowerHelper]::ES_CONTINUOUS -bor [StickmanWakePowerHelper]::ES_SYSTEM_REQUIRED) | Out-Null
    } catch {}

    Set-Location $ProjectRoot
    "=== Stickman Bot 4xDaily Run ($Channels | DailyLimit=$DailyLimit | Engine=$Engine @ ${Fps}fps) started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ===" | Out-File -FilePath $LogFile -Encoding UTF8

    if ($NetworkWaitSeconds -gt 0) {
        Wait-ForNetworkReady -TimeoutSeconds $NetworkWaitSeconds -LogPath $LogFile | Out-Null
    }

    $argsList = @(
        "-u",
        (Join-Path $ProjectRoot "stickman_video_bot\cli.py"),
        "run-once",
        "--daily-limit", "$DailyLimit",
        "--pillar", $Pillar,
        "--ratio", "9:16",
        "--lang", "vi",
        "--engine", $Engine,
        "--fps", "$Fps",
        "--workers", "$Workers",
        "--channels", $Channels,
        "--commit-seen",
        "--skip-preview",
        "--auto-upload",
        "--upload-schedule", $UploadSchedule
    )
    if ($Uid) { $argsList += @("--uid", $Uid) }
    if ($Style) { $argsList += @("--style", $Style) }
    if ($PreferFresh) { $argsList += "--prefer-fresh" }
    if (-not $DryRun) {
        $argsList += "--upload-live"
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
    Get-ChildItem -Path $LogDir -Filter "stickman_run_*.log" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -Skip 60 |
        Remove-Item -Force -ErrorAction SilentlyContinue

    exit $exitCode
} finally {
    try {
        [StickmanWakePowerHelper]::SetThreadExecutionState([StickmanWakePowerHelper]::ES_CONTINUOUS) | Out-Null
    } catch {}
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
