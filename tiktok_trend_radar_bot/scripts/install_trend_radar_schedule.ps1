param(
    [string]$TaskName = "AI_Video_TikTok_TrendRadar_Daily",
    [string[]]$Times = @("07:30")
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ScriptPath = Join-Path $ScriptDir "run_trend_radar.ps1"

$ActionArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$ScriptPath`""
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
    -Description "Bot doc lap 100% tu dong quet xu huong AI TikTok/Shorts ($0 Free Combo: YouTube RSS + YouTube API v3 loc VN/EN + Google Trends/News/HN) moi sang luc 07:30." `
    -Force | Out-Null

Write-Output "Da dang ky lich Windows Task Scheduler '$TaskName' vao khung gio: $($Times -join ', ')"
