# ZoomJoiner

A utility to automatically join Zoom meetings. This tool randomly selects a meeting from your configured list and joins it during working hours (Monday-Friday, 8 AM - 8 PM).

## Features

- Automatically joins Zoom meetings from a configured list
- Randomly selects a meeting each time it runs
- Runs only during working hours (Mon-Fri, 8 AM - 8 PM)
- Minimizes Zoom windows to keep them in the background
- Can be scheduled to run automatically every hour

## Prerequisites

- Python 3.6 or higher
- Zoom Desktop Client installed
- Windows operating system (for scheduler functionality)

## Installation

### 1. Install Python Dependencies

Install the required Python packages using `requirements.txt`:

```bash
pip install -r requirements.txt
```

Alternatively, you can install each package individually:

```bash
pip install psutil>=5.9.0
pip install pywinauto>=0.6.8
pip install pyautogui>=0.9.54
```

## Configuration

### Configuring `config.json`

Edit the `config.json` file to add your Zoom meeting links and display name:

1. Open `config.json` in a text editor
2. Add your Zoom meeting links to the `zoomLinks` array. Each link should be in the format:
   ```
   https://checkpoint.zoom.us/j/MEETING_ID?pwd=PASSWORD
   ```
3. Set your `displayName` to the name you want to appear when joining meetings

Example `config.json`:

```json
{
  "zoomLinks": [
    "https://checkpoint.zoom.us/j/12345678901?pwd=YourPasswordHere",
    "https://checkpoint.zoom.us/j/98765432109?pwd=AnotherPassword",
    "https://checkpoint.zoom.us/j/55555555555?pwd=YetAnotherPassword"
  ],
  "displayName": "Your Name"
}
```

**Important Notes:**
- Make sure the JSON syntax is valid (commas between items, proper quotes)
- Each Zoom link must include the meeting ID and password (`pwd` parameter)
- You can add as many meeting links as you want to the array
- The script will randomly select one meeting from this list each time it runs

## Usage

### Running the Python Script Manually

To run the ZoomJoiner script manually:

```bash
python ZoomJoiner.py
```

The script will:
1. Check if it's within working hours (Mon-Fri, 8 AM - 8 PM)
2. Stop any running Zoom instances
3. Randomly select a meeting from your `zoomLinks` array
4. Join the selected meeting in the background
5. Minimize Zoom windows and handle the audio dialog automatically

**Note:** The script will exit silently if run outside of working hours.

### Running the Scheduler

To schedule ZoomJoiner to run automatically every hour:

1. **Right-click** on `Run-Scheduler.bat` and select **"Run as Administrator"**
   - This is required to create a Windows scheduled task

2. The scheduler will:
   - Create a Windows scheduled task named "ZoomJoinerHourly"
   - Configure it to run every hour
   - Automatically detect and use `ZoomJoiner.py` from the current directory

**Alternative: Manual PowerShell Execution**

If you prefer to run the scheduler manually:

1. Open PowerShell as Administrator
2. Navigate to the ZoomJoiner directory
3. Run:
   ```powershell
   powershell.exe -ExecutionPolicy Bypass -NoProfile -File "Scheduler.ps1"
   ```

**Managing the Scheduled Task:**

To view the scheduled task:
```powershell
Get-ScheduledTask -TaskName "ZoomJoinerHourly"
```

To remove the scheduled task:
```powershell
Unregister-ScheduledTask -TaskName "ZoomJoinerHourly" -Confirm:$false
```

## How It Works

1. The script loads configuration from `config.json`
2. It checks if the current time is within working hours (Mon-Fri, 8 AM - 8 PM)
3. If outside working hours, the script exits
4. If within working hours:
   - Stops any running Zoom instances
   - Randomly selects a meeting from the configured list
   - Parses the meeting ID and password from the Zoom link
   - Launches Zoom using the Zoom protocol handler
   - Minimizes Zoom windows to keep them in the background
   - Closes the audio join dialog automatically

## Troubleshooting

### Zoom executable not found
- Make sure Zoom Desktop Client is installed
- The script looks for Zoom in:
  - `C:\Program Files\Zoom\bin\Zoom.exe`
  - `%LOCALAPPDATA%\Zoom\bin\Zoom.exe`

### Configuration file errors
- Ensure `config.json` exists in the same directory as `ZoomJoiner.py`
- Verify the JSON syntax is valid (use a JSON validator if needed)
- Check that all Zoom links include both the meeting ID and password

### Scheduler not working
- Make sure you're running `Run-Scheduler.bat` as Administrator
- Check if Python is in your system PATH
- Verify the scheduled task was created using `Get-ScheduledTask -TaskName "ZoomJoinerHourly"`

### Script runs but doesn't join meetings
- Verify your Zoom links are correct and include passwords
- Make sure Zoom Desktop Client is installed and up to date
- Check that you're running the script during working hours (Mon-Fri, 8 AM - 8 PM)

## License

This project is provided as-is for personal use.
