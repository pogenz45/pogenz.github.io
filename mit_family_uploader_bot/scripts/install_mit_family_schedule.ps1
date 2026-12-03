param(
    [string]$TaskName = "AI_Video_TikTok_MitFamily_4xDaily",
    [string[]]$Times = @("07:30", "11:45", "18:15", "20:45"),
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ScriptPath = Join-Path $ScriptDir "run_mit_family_bot.ps1"
$ExtraFlags = if ($DryRun) { " -DryRun" } else { "" }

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
    -Description "Bot tu dong dang 4 bai/ngay (07:30, 11:45, 18:15, 20:45) doc lap 100% cho kenh TikTok @mit.family.vlog (Mit Family)." `
    -Force | Out-Null

$modeText = if ($DryRun) { "DRY-RUN (mo phong an toan)" } else { "LIVE 4 bai/ngay (tu dong dang len @mit.family.vlog)" }
Write-Output "Da dang ky lich Windows Task Scheduler '$TaskName' vao 4 khung gio: $($Times -join ', ') | Che do: $modeText"
