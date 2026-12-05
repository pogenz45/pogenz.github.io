param(
    [string]$TaskName = "AI_Video_TikTok_EmulatorNews_4xDaily",
    [string[]]$Times = @("11:00", "19:00")
)

$ErrorActionPreference = "Stop"

$RunnerScript = "d:\Project\AI_video_tiktok\emulator_bot\scripts\run_scheduled_pipeline.ps1"
if (-not (Test-Path $RunnerScript)) {
    throw "Runner script not found: $RunnerScript"
}

$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$RunnerScript`"" `
    -WorkingDirectory "d:\Project\AI_video_tiktok"

$triggers = @()
foreach ($t in $Times) {
    $triggers += New-ScheduledTaskTrigger -Daily -At $t
}

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -WakeToRun `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 45)

$principal = New-ScheduledTaskPrincipal `
    -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) `
    -LogonType Interactive `
    -RunLevel Limited

$desc = "Tu dong chay 2 video/ngay chat luong cao (11:00, 19:00 VN): uu tien 70-80% Huong dan/Meo/So sanh @muaz_emulation + toi da 1 Tin Lon (>=85, cat alpha/beta nho), dung Remotion v4 va dang len YouTube + TikTok (@gialap.game)."
$RegisteredName = $TaskName

try {
    Register-ScheduledTask `
        -TaskName $RegisteredName `
        -Action $action `
        -Trigger $triggers `
        -Settings $settings `
        -Principal $principal `
        -Description $desc `
        -Force -ErrorAction Stop | Out-Null
} catch {
    # Neu task ten goc thuoc user khac (Access denied), dang ky ten rieng cho user hien tai
    $RegisteredName = "${TaskName}_$($env:USERNAME)"
    Register-ScheduledTask `
        -TaskName $RegisteredName `
        -Action $action `
        -Trigger $triggers `
        -Settings $settings `
        -Principal $principal `
        -Description $desc `
        -Force -ErrorAction Stop | Out-Null
}

$task = Get-ScheduledTask -TaskName $RegisteredName
$info = Get-ScheduledTaskInfo -TaskName $RegisteredName

[PSCustomObject]@{
    TaskName      = $task.TaskName
    User          = $env:USERNAME
    State         = $task.State
    NextRunTime   = $info.NextRunTime
    TriggerCount  = $task.Triggers.Count
    TriggerTimes  = ($Times -join ", ")
    RunnerScript  = $RunnerScript
} | Format-List
