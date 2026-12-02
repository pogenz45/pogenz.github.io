param(
    [switch]$Live,
    [string]$Uid = "",
    [string]$Style = "",
    [ValidateSet("smart", "manifest", "now")]
    [string]$UploadSchedule = "smart",
    [switch]$SkipPreview
)

$ErrorActionPreference = "Stop"

$ProjectRoot = "d:\Project\AI_video_tiktok"
$PythonExe = "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310\python.exe"
$LogDir = Join-Path $ProjectRoot "output\stickman_videos\logs"
$LockFile = Join-Path $LogDir ".stickman.lock"

$RequiredDirs = @(
    "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310",
    "C:\Users\nghialt2\AppData\Local\Programs\Python\Python310\Scripts",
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
    Set-Location $ProjectRoot
    "=== Stickman Bot Run (@stickman.what_if / tiktok_2) started at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') ===" | Out-File -FilePath $LogFile -Encoding UTF8

    $argsList = @(
        "-u",
        (Join-Path $ProjectRoot "stickman_video_bot\cli.py"),
        "run-once",
        "--ratio", "9:16",
        "--lang", "vi",
        "--channels", "tiktok_2",
        "--commit-seen",
        "--auto-upload",
        "--upload-schedule", $UploadSchedule
    )
    if ($Uid) { $argsList += @("--uid", $Uid) }
    if ($Style) { $argsList += @("--style", $Style) }
    if ($SkipPreview) { $argsList += "--skip-preview" }
    if ($Live) { $argsList += "--upload-live" }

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
    exit $exitCode
} finally {
    Remove-Item -Force $LockFile -ErrorAction SilentlyContinue
}
