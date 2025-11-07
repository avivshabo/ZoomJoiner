#!/usr/bin/env python3
"""
Join-RandomZoomMeeting.py
Randomly selects and joins one of Zoom meetings
Configuration is loaded from config.json
"""

import json
import os
import random
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    print("Error: psutil not installed. Run: pip install psutil")
    exit(1)

try:
    from pywinauto import Application
except ImportError:
    print("Error: pywinauto not installed. Run: pip install pywinauto")
    exit(1)

try:
    import pyautogui
except ImportError:
    print("Error: pyautogui not installed. Run: pip install pyautogui")
    exit(1)


# --- CONFIGURATION ---
CONFIG_FILE = "config.json"


def load_config():
    """Load configuration from JSON file"""
    config_path = Path(__file__).parent / CONFIG_FILE
    
    if not config_path.exists():
        print(f"Error: Configuration file '{CONFIG_FILE}' not found.")
        print(f"Please create '{CONFIG_FILE}' in the same directory as this script.")
        exit(1)
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in '{CONFIG_FILE}': {e}")
        exit(1)
    except Exception as e:
        print(f"Error loading configuration: {e}")
        exit(1)


def get_zoom_exe_path():
    """Find Zoom executable path"""
    paths = [
        os.path.join(os.environ.get('ProgramFiles', ''), 'Zoom', 'bin', 'Zoom.exe'),
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Zoom', 'bin', 'Zoom.exe'),
    ]
    
    for path in paths:
        if os.path.exists(path):
            return path
    return None


def stop_zoom():
    """Kill Zoom if already running"""
    zoom_processes = [p for p in psutil.process_iter(['name']) if p.info['name'] == 'Zoom.exe']
    
    if zoom_processes:
        print("Zoom is currently running. Terminating...")
        for proc in zoom_processes:
            try:
                proc.terminate()
            except psutil.NoSuchProcess:
                pass
        
        # Wait for processes to terminate
        gone, alive = psutil.wait_procs(zoom_processes, timeout=5)
        
        # Force kill if still alive
        for proc in alive:
            try:
                proc.kill()
            except psutil.NoSuchProcess:
                pass
        
        time.sleep(2)


def minimize_zoom_windows():
    """Minimize all Zoom windows to keep them in the background"""
    try:
        zoom_processes = [p for p in psutil.process_iter(['pid', 'name']) 
                        if p.info['name'] == 'Zoom.exe']
        
        for proc in zoom_processes:
            try:
                app = Application(backend='uia').connect(process=proc.pid)
                windows = app.windows()
                
                for window in windows:
                    try:
                        # Minimize the window
                        window.minimize()
                    except:
                        pass
            except:
                continue
    except:
        pass


def close_join_audio_window():
    """Close join audio window quickly without UI automation"""
    # Fast approach: Simply send Escape key - Zoom will close audio dialog if open
    # No need for UI automation - just check if Zoom is running and send keys
    # This is much faster than finding windows with UI automation (no window enumeration)
    
    try:
        # Quick check if Zoom is running (very fast)
        zoom_processes = [p for p in psutil.process_iter(['pid', 'name']) 
                        if p.info['name'] == 'Zoom.exe']
        
        if not zoom_processes:
            return False
        
        # Send Escape key directly - Zoom handles closing audio dialog
        # No window detection needed - this is the fastest approach
        # Sending twice for reliability
        pyautogui.press('escape')
        time.sleep(0.05)  # Reduced delay for speed
        pyautogui.press('escape')
        
        return True
        
    except:
        return False


def launch_url_background(url):
    """Launch URL in background (minimized)"""
    try:
        # Use PowerShell to launch URL in minimized window
        ps_command = f'Start-Process "{url}" -WindowStyle Minimized'
        kwargs = {
            'stdout': subprocess.DEVNULL,
            'stderr': subprocess.DEVNULL
        }
        # Only add CREATE_NO_WINDOW on Windows
        if os.name == 'nt':
            try:
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
            except AttributeError:
                pass  # CREATE_NO_WINDOW not available
        
        subprocess.Popen(['powershell', '-Command', ps_command], **kwargs)
        return True
    except Exception as e:
        # Fallback: try with os.startfile and then minimize windows
        try:
            os.startfile(url)
            # Wait a bit for window to appear, then minimize it
            time.sleep(1)
            minimize_zoom_windows()
            return True
        except:
            # Last resort: use subprocess with minimized flag
            try:
                kwargs = {
                    'stdout': subprocess.DEVNULL,
                    'stderr': subprocess.DEVNULL
                }
                if os.name == 'nt':
                    try:
                        kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                    except AttributeError:
                        pass
                subprocess.Popen(['cmd', '/c', 'start', '/min', url], **kwargs)
                return True
            except:
                return False



def parse_zoom_link(link):
    """Parse Zoom link to extract meeting ID and password"""
    match = re.search(r'j/(\d+)\?pwd=([A-Za-z0-9\-_]+)', link)
    if match:
        return match.group(1), match.group(2)
    return None, None


def build_join_url(meeting_id, password, display_name):
    """Build Zoom join URL"""
    return f"zoommtg://zoom.us/join?confno={meeting_id}&pwd={password}&uname={display_name}&zc=0&unmute=false&videooff=true"


def is_working_hours():
    """Check if current time is within working hours (8 AM - 8 PM, Mon-Fri)"""
    now = datetime.now()
    hour = now.hour
    day = now.weekday()  # 0=Monday, 6=Sunday
    
    if day >= 5:  # Saturday or Sunday
        return False
    
    if hour < 8 or hour >= 20:
        return False
    
    return True


def main():
    """Main function"""
    # Load configuration
    config = load_config()
    
    zoom_links = config.get('zoomLinks', [])
    display_name = config.get('displayName', 'User')
    
    if not zoom_links:
        print("Error: No Zoom links found in configuration file.")
        exit(1)
    
    # Check working hours
    if not is_working_hours():
        now = datetime.now()
        print(f"Outside of working hours ({now.hour:02d}:00 on {now.strftime('%A')}) — exiting.")
        return
    
    # Stop Zoom if already running
    stop_zoom()
    
    # Pick a random meeting
    selected_link = random.choice(zoom_links)
    print(f"Joining random Zoom meeting: {selected_link}")
    
    # Parse meeting ID and password
    meeting_id, meeting_pwd = parse_zoom_link(selected_link)
    
    if meeting_id and meeting_pwd:
        # Build join URL
        join_url = build_join_url(meeting_id, meeting_pwd, display_name)
    else:
        print("Warning: Could not parse meeting ID/password from link. Using link as-is.")
        join_url = selected_link
    
    # Find Zoom executable
    zoom_exe = get_zoom_exe_path()
    
    if zoom_exe:
        # Launch Zoom meeting using protocol handler in background
        print("Connecting to Zoom meeting (background)...")
        launch_url_background(join_url)
        
        # Give Zoom a moment to start
        time.sleep(1)
        
        # Periodically minimize windows and close audio dialog as they appear
        # This is faster - we start closing audio window immediately
        for i in range(15):  # Check for 3 seconds (15 * 0.2)
            minimize_zoom_windows()
            
            # Try closing audio window every few iterations (faster response)
            if i >= 2 and i % 2 == 0:  # Start after 0.4s, then every 0.4s
                close_join_audio_window()
            
            time.sleep(0.2)
        
        # Final attempt to close audio window
        close_join_audio_window()
        print("Zoom meeting join process completed.")

    else:
        print("Zoom executable not found, opening link in browser (background).")
        launch_url_background(selected_link)


if __name__ == "__main__":
    main()