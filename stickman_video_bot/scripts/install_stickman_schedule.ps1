param(
    [string]$TaskName = "AI_Video_TikTok_StickmanWhatIf_4xDaily",
    [string[]]$Times = @("08:30", "12:00", "17:30", "21:00"),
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

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Triggers `
    -Settings $Settings `
    -Description "Bot Stickman tu dong 4 bai/ngay (08:30, 12:00, 17:30, 21:00) cho kenh tiktok_2 (@stickman.what_if) - tu sinh chu de moi me, doc lap 100% voi emulator_bot." `
    -Force | Out-Null

$modeText = if ($DryRun) { "DRY-RUN (chay mo phong an toan)" } else { "LIVE 4 bai/ngay (tu dong dang len tiktok_2 @stickman.what_if)" }
Write-Output "Da dang ky lich Windows Task Scheduler '$TaskName' vao 4 khung gio: $($Times -join ', ') | Che do: $modeText"
