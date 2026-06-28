# Traffic Sign Recognition App Launcher
# This script starts the model server, API gateway, and React frontend in separate windows.

Write-Host "=============================================" -ForegroundColor Green
Write-Host "Starting Traffic Sign Recognition System..." -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green

# 1. Start Flask Model Server
Write-Host "Launching Model Server on port 8080..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList '-NoExit', '-Command', '$env:MODEL_PATH="outputs/onnx/model.onnx"; .\.venv\Scripts\python.exe deployment/model_server/app.py' -WorkingDirectory (Get-Location).Path

# 2. Start Python API Gateway
Write-Host "Launching API Gateway on port 8081..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList '-NoExit', '-Command', '.\.venv\Scripts\python.exe deployment/api_gateway.py' -WorkingDirectory (Get-Location).Path

# 3. Start React Frontend
Write-Host "Launching React Frontend on port 3000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList '-NoExit', '-Command', 'npm start' -WorkingDirectory "$((Get-Location).Path)\deployment\frontend"

Write-Host ""
Write-Host "All processes have been launched in separate windows!" -ForegroundColor Green
Write-Host "- Model Server: http://localhost:8080" -ForegroundColor Yellow
Write-Host "- API Gateway:  http://localhost:8081" -ForegroundColor Yellow
Write-Host "- React App:    http://localhost:3000" -ForegroundColor Yellow
Write-Host ""
Write-Host "To stop the services, simply close their respective console windows." -ForegroundColor Green
