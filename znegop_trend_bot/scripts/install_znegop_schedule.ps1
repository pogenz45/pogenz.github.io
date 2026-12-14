param(
    [string]$TaskName = "AI_Video_TikTok_ZnegopTrend_Daily",
    [string[]]$Times = @("07:45"),
    [ValidateSet("flow_only", "hybrid", "local_only")]
    [string]$Mode = "flow_only",
    [switch]$Live
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ScriptPath = Join-Path $ScriptDir "run_znegop_daily.ps1"

$liveArg = if ($Live) { " -Live" } else { "" }
$ActionArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$ScriptPath`" -Mode $Mode$liveArg"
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

$modeDesc = if ($Live) { "LIVE Zernio 09:00 & 20:00" } else { "DRY-RUN an toan (duyet truoc khi bat -Live)" }
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Triggers `
    -Settings $Settings `
    -Description "Bot doc lap @znegop.studio (tiktok_3): doc Radar 07:30 -> chon 2 kich ban 100% Google Flow Ultra (Nano Banana 3.0 + Omni 1.2 Flash / Veo 3.1 - Lite) -> hen dang Sang 09:00 & Toi 20:00 [$modeDesc]." `
    -Force | Out-Null

Write-Output "Da dang ky lich Windows Task Scheduler '$TaskName' luc $($Times -join ', ') [Mode=$Mode | Live=$Live]"
