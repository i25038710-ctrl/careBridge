$ErrorActionPreference = "Stop"
$projectPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $projectPath

$bundledPython = "C:\Users\Admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$pythonCommand = if (Test-Path -LiteralPath $bundledPython) { $bundledPython } else { "python" }

Write-Host "Starting CareBridge AI at http://localhost:8501"
Write-Host "Press Ctrl+C to stop the application."
& $pythonCommand -m streamlit run app.py --browser.gatherUsageStats false
