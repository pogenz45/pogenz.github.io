param(
    [string]$TaskName = "AI_Video_TikTok_StickmanWhatIf_4xDaily",
    [string[]]$Times = @("08:30", "17:30"),
    [switch]$DryRun,
    [switch]$PreferFresh
)

$ErrorActionPreference = "Stop"
$ScriptPath = "d:\Project\AI_video_tiktok\stickman_video_bot\scripts\run_stickman_bot.ps1"
$ExtraFlags = ""
if ($DryRun) { $ExtraFlags += " -DryRun" }
if ($PreferFresh) { $ExtraFlags += " -PreferFresh" }

$ActionArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$ScriptPath`"$ExtraFlags"
$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $ActionArgs

$Triggers = @()
foreach ($t in $Times) {
    $Triggers += New-ScheduledTaskTrigger -Daily -At $t
}

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -WakeToRun `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew

$Desc = "Bot Stickman tu dong 2 bai/ngay chat luong cao (08:30, 17:30 VN - bo khung 21:00 chet 0 view) bang engine Chrome Skia 60fps cho kenh tiktok_2 (@stickman.what_if) + yt_stickman, doc lap 100% voi emulator_bot."
$RegisteredName = $TaskName

try {
    Register-ScheduledTask `
        -TaskName $RegisteredName `
        -Action $Action `
        -Trigger $Triggers `
        -Settings $Settings `
        -Description $Desc `
        -Force -ErrorAction Stop | Out-Null
} catch {
    # Neu task ten goc thuoc user khac (Access denied), dang ky ten rieng cho user hien tai
    $RegisteredName = "${TaskName}_$($env:USERNAME)"
    Register-ScheduledTask `
        -TaskName $RegisteredName `
        -Action $Action `
        -Trigger $Triggers `
        -Settings $Settings `
        -Description $Desc `
        -Force -ErrorAction Stop | Out-Null
}

$modeText = if ($DryRun) { "DRY-RUN (chay mo phong an toan)" } else { "LIVE 2 bai/ngay @ 60fps (tu dong dang len tiktok_2 @stickman.what_if + yt_stickman)" }
Write-Output "Da dang ky lich Windows Task Scheduler '$RegisteredName' cho user '$env:USERNAME' vao $($Times.Count) khung gio: $($Times -join ', ') | Che do: $modeText"
