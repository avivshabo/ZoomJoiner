@echo off
REM Batch file to run Scheduler.ps1 with execution policy bypass
powershell.exe -ExecutionPolicy Bypass -NoProfile -File "%~dp0Scheduler.ps1" %*

