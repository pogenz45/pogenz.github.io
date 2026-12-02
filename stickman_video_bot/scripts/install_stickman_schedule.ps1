param(
    [string]$TaskName = "StickmanWhatIf_AutoBot",
    [string[]]$Times = @("11:00", "19:30"),
    [switch]$Live
)

$ErrorActionPreference = "Stop"
$ScriptPath = "d:\Project\AI_video_tiktok\stickman_video_bot\scripts\run_stickman_bot.ps1"
$LiveFlag = if ($Live) { " -Live" } else { "" }
$ActionArgs = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$ScriptPath`" -SkipPreview$LiveFlag"

$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $ActionArgs
$Triggers = @()
foreach ($t in $Times) {
    $Triggers += New-ScheduledTaskTrigger -Daily -At $t
}

$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Triggers -Settings $Settings -Description "Bot tu dong san xuat va dang video Stickman cho kenh tiktok_2 (@stickman.what_if) - doc lap hoan toan voi emulator_bot." -Force | Out-Null

$modeText = if ($Live) { "LIVE (dang that len tiktok_2 @stickman.what_if)" } else { "DRY-RUN (chay mo phong an toan)" }
Write-Output "Da dang ky lich Windows Task Scheduler '$TaskName' vao cac khung gio: $($Times -join ', ') | Che do: $modeText"
