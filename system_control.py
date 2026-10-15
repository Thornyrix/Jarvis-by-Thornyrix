import os
import time
import subprocess
import datetime
from pathlib import Path
import psutil
from config import SCREENSHOTS_DIR

def get_system_telemetry() -> dict:
    """Retrieve live CPU, RAM, Battery, Disk, and Uptime diagnostics."""
    try:
        cpu_usage = psutil.cpu_percent(interval=None)
        cpu_count = psutil.cpu_count(logical=True)

        vm = psutil.virtual_memory()
        ram_percent = vm.percent
        ram_used_gb = round(vm.used / (1024 ** 3), 2)
        ram_total_gb = round(vm.total / (1024 ** 3), 2)

        # Disk
        disk = psutil.disk_usage("C:\\")
        disk_percent = disk.percent
        disk_free_gb = round(disk.free / (1024 ** 3), 1)
        disk_total_gb = round(disk.total / (1024 ** 3), 1)

        # Battery
        battery = psutil.sensors_battery()
        if battery:
            battery_percent = round(battery.percent)
            is_charging = battery.power_plugged
        else:
            battery_percent = 100
            is_charging = True

        # Uptime
        boot_time = psutil.boot_time()
        uptime_seconds = int(time.time() - boot_time)
        hours = uptime_seconds // 3600
        minutes = (uptime_seconds % 3600) // 60
        uptime_str = f"{hours}h {minutes}m"

        return {
            "status": "nominal",
            "cpu_percent": cpu_usage,
            "cpu_cores": cpu_count,
            "ram_percent": ram_percent,
            "ram_used_gb": ram_used_gb,
            "ram_total_gb": ram_total_gb,
            "disk_percent": disk_percent,
            "disk_free_gb": disk_free_gb,
            "disk_total_gb": disk_total_gb,
            "battery_percent": battery_percent,
            "is_charging": is_charging,
            "uptime": uptime_str,
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "cpu_percent": 0,
            "ram_percent": 0,
            "battery_percent": 100,
            "uptime": "0h 0m",
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
        }

def open_application(app_name: str) -> str:
    """Launch recognized desktop applications."""
    app_lower = app_name.lower().strip()
    
    app_map = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "calc": "calc.exe",
        "chrome": "start chrome",
        "google chrome": "start chrome",
        "edge": "start msedge",
        "microsoft edge": "start msedge",
        "browser": "start msedge",
        "vs code": "code",
        "vscode": "code",
        "code": "code",
        "terminal": "start wt",
        "cmd": "start cmd",
        "command prompt": "start cmd",
        "powershell": "start powershell",
        "task manager": "taskmgr",
        "taskmgr": "taskmgr",
        "explorer": "explorer",
        "files": "explorer",
        "my pc": "explorer",
        "file explorer": "explorer",
        "settings": "start ms-settings:",
        "control panel": "control",
        "spotify": "start spotify:",
        "word": "start winword",
        "excel": "start excel",
        "paint": "mspaint.exe"
    }

    target = None
    for key, cmd in app_map.items():
        if key in app_lower:
            target = cmd
            break

    if target:
        try:
            if target.startswith("start "):
                subprocess.Popen(target, shell=True)
            else:
                subprocess.Popen([target], shell=True)
            return f"Opening {app_name}, sir."
        except Exception as e:
            return f"Unable to launch {app_name}: {e}"

    # Generic try
    try:
        subprocess.Popen(f"start {app_name}", shell=True)
        return f"Attempting to launch {app_name}, sir."
    except Exception as e:
        return f"Could not locate application '{app_name}'."

def control_volume(action: str) -> str:
    """Control system master audio using Windows shell virtual keys."""
    action = action.lower()
    try:
        if "mute" in action:
            # 173 is VK_VOLUME_MUTE
            subprocess.run(["powershell", "-NoProfile", "-Command", "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"], check=True)
            return "Audio mute toggled, sir."
        elif "up" in action or "raise" in action or "increase" in action:
            # 175 is VK_VOLUME_UP (send 5 times for noticeable change)
            ps_cmd = "$w = New-Object -ComObject WScript.Shell; 1..5 | ForEach-Object { $w.SendKeys([char]175) }"
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
            return "Increasing master volume, sir."
        elif "down" in action or "lower" in action or "decrease" in action:
            # 174 is VK_VOLUME_DOWN
            ps_cmd = "$w = New-Object -ComObject WScript.Shell; 1..5 | ForEach-Object { $w.SendKeys([char]174) }"
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
            return "Decreasing master volume, sir."
        return "Audio command adjusted."
    except Exception as e:
        return f"Volume control encountered an error: {e}"

def lock_workstation() -> str:
    """Lock the Windows workstation securely."""
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        return "Workstation locked securely. Protocols secured, sir."
    except Exception as e:
        return f"Unable to lock workstation: {e}"

def take_screenshot() -> tuple[str, str]:
    """Capture screen and save to screenshots folder."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"screenshot_{timestamp}.png"
    file_path = SCREENSHOTS_DIR / file_name
    
    # Try Pillow ImageGrab first
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
        img.save(str(file_path))
        return f"Screenshot captured and cataloged, sir.", f"/screenshots/{file_name}"
    except Exception:
        pass

    # Fallback to PowerShell
    try:
        ps_script = f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$gfx = [System.Drawing.Graphics]::FromImage($bmp)
$gfx.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
$bmp.Save('{str(file_path).replace('\\', '/')}')
$gfx.Dispose()
$bmp.Dispose()
"""
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True, timeout=5)
        if file_path.exists():
            return f"Screenshot captured and cataloged, sir.", f"/screenshots/{file_name}"
    except Exception as e:
        return f"I apologize, sir. I was unable to capture the screen: {e}", ""

    return "Screenshot capture completed, sir.", f"/screenshots/{file_name}"
