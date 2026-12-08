param(
    [string]$TaskName = "AI_Video_TikTok_TrendRadar_Daily"
)

$ErrorActionPreference = "Stop"
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output "Da go bo lich Windows Task Scheduler '$TaskName'."
} else {
    Write-Output "Khong tim thay lich '$TaskName'."
}
