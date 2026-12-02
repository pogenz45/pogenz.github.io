$ErrorActionPreference = "Stop"
Set-Location "d:\Project\AI_video_tiktok"
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  AFFILIATE FLOW STUDIO (Standalone · Google Flow Ultra)" -ForegroundColor Cyan
Write-Host "  Web Form: http://127.0.0.1:8765" -ForegroundColor Green
Write-Host "  Zero impact on emulator_bot / custom_video_bot" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan
python -m affiliate_flow_studio.cli serve --host 127.0.0.1 --port 8765
