# PowerShell script to schedule ZoomJoiner execution every hour
# Run this script as Administrator

param(
    [Parameter(Mandatory=$false)]
    [string]$ZoomJoinerPath = "",
    
    [Parameter(Mandatory=$false)]
    [string]$TaskName = "ZoomJoinerHourly"
)

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "Error: This script must be run as Administrator." -ForegroundColor Red
    Write-Host "Please right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# If path not provided, try to find zoomjoiner
if ([string]::IsNullOrEmpty($ZoomJoinerPath)) {
    Write-Host "Searching for zoomjoiner..." -ForegroundColor Yellow
    
    # Common locations to search (prioritize current directory)
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    $possiblePaths = @(
        "$scriptDir\ZoomJoiner.py",
        "$scriptDir\zoomjoiner.py",
        "$scriptDir\ZoomJoiner.exe",
        "$scriptDir\zoomjoiner.exe",
        "$scriptDir\ZoomJoiner.ps1",
        "$scriptDir\zoomjoiner.ps1",
        ".\ZoomJoiner.py",
        ".\zoomjoiner.py",
        ".\ZoomJoiner.exe",
        ".\zoomjoiner.exe",
        ".\ZoomJoiner.ps1",
        ".\zoomjoiner.ps1",
        "$env:USERPROFILE\ZoomJoiner.py",
        "$env:USERPROFILE\zoomjoiner.exe",
        "$env:USERPROFILE\zoomjoiner.ps1",
        "$env:USERPROFILE\zoomjoiner.py",
        "C:\zoomjoiner.exe",
        "$env:LOCALAPPDATA\zoomjoiner.exe"
    )
    
    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $ZoomJoinerPath = (Resolve-Path $path).Path
            Write-Host "Found zoomjoiner at: $ZoomJoinerPath" -ForegroundColor Green
            break
        }
    }
    
    if ([string]::IsNullOrEmpty($ZoomJoinerPath)) {
        Write-Host "Error: Could not find zoomjoiner. Please specify the path using -ZoomJoinerPath parameter" -ForegroundColor Red
        Write-Host "Example: .\Schedule-ZoomJoiner.ps1 -ZoomJoinerPath 'C:\path\to\zoomjoiner.exe'" -ForegroundColor Yellow
        exit 1
    }
} else {
    if (-not (Test-Path $ZoomJoinerPath)) {
        Write-Host "Error: The specified path does not exist: $ZoomJoinerPath" -ForegroundColor Red
        exit 1
    }
    $ZoomJoinerPath = (Resolve-Path $ZoomJoinerPath).Path
}

Write-Host "Using path: $ZoomJoinerPath" -ForegroundColor Green

# Check if task already exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

if ($existingTask) {
    Write-Host "Task '$TaskName' already exists. Removing it..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Determine the action based on file type
$actionArgs = ""
$actionPath = ""

$fileExtension = [System.IO.Path]::GetExtension($ZoomJoinerPath).ToLower()

switch ($fileExtension) {
    ".ps1" {
        $actionPath = "powershell.exe"
        $actionArgs = "-ExecutionPolicy Bypass -NoProfile -File `"$ZoomJoinerPath`""
    }
    ".py" {
        $actionPath = "python.exe"
        $actionArgs = "`"$ZoomJoinerPath`""
        # Try to find python
        $pythonPath = Get-Command python -ErrorAction SilentlyContinue
        if ($pythonPath) {
            $actionPath = $pythonPath.Source
        } else {
            Write-Host "Warning: Python not found in PATH. You may need to specify full path to python.exe" -ForegroundColor Yellow
        }
    }
    default {
        $actionPath = $ZoomJoinerPath
        $actionArgs = ""
    }
}

# Create the action
$action = New-ScheduledTaskAction -Execute $actionPath -Argument $actionArgs

# Create the trigger (every hour)
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration (New-TimeSpan -Days 365)

# Create the principal (run whether user is logged on or not, with highest privileges)
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest

# Create settings
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RunOnlyIfNetworkAvailable:$false

# Register the scheduled task
try {
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "Runs ZoomJoiner every hour" | Out-Null
    Write-Host "`nSuccessfully scheduled '$TaskName' to run every hour!" -ForegroundColor Green
    Write-Host "Task will execute: $actionPath $actionArgs" -ForegroundColor Cyan
    Write-Host "`nTo view the task: Get-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
    Write-Host "To remove the task: Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:`$false" -ForegroundColor Yellow
} catch {
    Write-Host "Error creating scheduled task: $_" -ForegroundColor Red
    exit 1
}

