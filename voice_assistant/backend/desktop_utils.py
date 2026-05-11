"""
NOVA AI OS - Desktop Utilities Module
Cross-platform desktop automation with safety and error handling.

Created by Dhruv Patel
"""

import os
import platform
import subprocess
import shutil
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

logger = logging.getLogger("voice_assistant")

# Platform detection
IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"
IS_LINUX = platform.system() == "Linux"

# Desktop automation libraries (lazy import)
_pyautogui = None
_keyboard = None


def get_pyautogui():
    """Lazy import pyautogui to avoid import errors."""
    global _pyautogui
    if _pyautogui is None:
        try:
            import pyautogui as pg
            _pyautogui = pg
        except ImportError:
            logger.warning("pyautogui not available")
    return _pyautogui


def get_keyboard():
    """Lazy import keyboard to avoid import errors."""
    global _keyboard
    if _keyboard is None:
        try:
            import keyboard as kb
            _keyboard = kb
        except ImportError:
            logger.warning("keyboard library not available")
    return _keyboard


def safe_subprocess(cmd: List[str], shell: bool = False, timeout: int = 10) -> Tuple[bool, str]:
    """Safely run a subprocess with error handling.
    
    Args:
        cmd: Command and arguments as list
        shell: Whether to use shell
        timeout: Timeout in seconds
        
    Returns:
        Tuple of (success, message)
    """
    try:
        result = subprocess.run(
            cmd,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )
        if result.returncode == 0:
            return True, result.stdout.strip() or "Success"
        else:
            return False, f"Error: {result.stderr.strip() or 'Unknown error'}"
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"
    except Exception as e:
        return False, f"Exception: {str(e)}"


def open_app(app_name: str) -> Tuple[bool, str]:
    """Open an application by name.
    
    Args:
        app_name: Name of the application
        
    Returns:
        Tuple of (success, message)
    """
    app_name = app_name.lower().strip()
    
    if IS_WINDOWS:
        # Try startfile first
        try:
            os.startfile(app_name)
            return True, f"Opened {app_name}"
        except (OSError, FileNotFoundError):
            pass
        
        # Try PowerShell
        success, msg = safe_subprocess(
            ["powershell", "-Command", f"Start-Process '{app_name}'"],
            timeout=15
        )
        if success:
            return True, f"Opened {app_name}"
        
        # Try cmd
        success, msg = safe_subprocess(
            ["cmd", "/c", "start", "", app_name],
            timeout=10
        )
        if success:
            return True, f"Opened {app_name}"
    
    elif IS_MAC:
        success, msg = safe_subprocess(["open", "-a", app_name], timeout=10)
        if success:
            return True, f"Opened {app_name}"
    
    elif IS_LINUX:
        success, msg = safe_subprocess([app_name], timeout=10)
        if not success:
            success, msg = safe_subprocess(["xdg-open", app_name], timeout=10)
        if success:
            return True, f"Opened {app_name}"
    
    return False, f"Could not open {app_name}. Is it installed?"


def open_url(url: str) -> Tuple[bool, str]:
    """Open a URL in the default browser.
    
    Args:
        url: URL to open
        
    Returns:
        Tuple of (success, message)
    """
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    
    try:
        import webbrowser
        webbrowser.open(url)
        return True, f"Opened {url}"
    except Exception as e:
        logger.error(f"Failed to open URL: {e}")
        return False, f"Could not open {url}"


def search_web(query: str, engine: str = "google") -> Tuple[bool, str]:
    """Search the web with a query.
    
    Args:
        query: Search query
        engine: Search engine (google, bing, duckduckgo)
        
    Returns:
        Tuple of (success, message)
    """
    search_urls = {
        "google": f"https://www.google.com/search?q={query}",
        "bing": f"https://www.bing.com/search?q={query}",
        "duckduckgo": f"https://duckduckgo.com/?q={query}",
    }
    
    url = search_urls.get(engine, search_urls["google"])
    return open_url(url)


def get_system_info() -> Dict[str, Any]:
    """Get system information.
    
    Returns:
        Dictionary with system info
    """
    info = {
        "platform": platform.system(),
        "platform_version": platform.version(),
        "architecture": platform.architecture()[0],
        "processor": platform.processor(),
        "hostname": platform.node(),
    }
    
    # Memory info
    try:
        import psutil
        mem = psutil.virtual_memory()
        info["memory_total"] = f"{mem.total / (1024**3):.2f} GB"
        info["memory_available"] = f"{mem.available / (1024**3):.2f} GB"
        info["memory_percent"] = f"{mem.percent}%"
        
        disk = psutil.disk_usage('/')
        info["disk_total"] = f"{disk.total / (1024**3):.2f} GB"
        info["disk_free"] = f"{disk.free / (1024**3):.2f} GB"
        info["disk_percent"] = f"{disk.percent}%"
        
        cpu_percent = psutil.cpu_percent(interval=1)
        info["cpu_usage"] = f"{cpu_percent}%"
        
        # Battery
        if hasattr(psutil, "sensors_battery"):
            battery = psutil.sensors_battery()
            if battery:
                info["battery_percent"] = f"{battery.percent}%"
                info["battery_plugged"] = battery.power_plugged
    except ImportError:
        info["psutil"] = "not installed (pip install psutil for detailed stats)"
    
    return info


def create_folder(path: str) -> Tuple[bool, str]:
    """Create a folder.
    
    Args:
        path: Folder path
        
    Returns:
        Tuple of (success, message)
    """
    try:
        folder_path = Path(path).expanduser()
        folder_path.mkdir(parents=True, exist_ok=True)
        return True, f"Created folder: {folder_path}"
    except Exception as e:
        return False, f"Failed to create folder: {str(e)}"


def create_file(path: str, content: str = "") -> Tuple[bool, str]:
    """Create a file with optional content.
    
    Args:
        path: File path
        content: File content
        
    Returns:
        Tuple of (success, message)
    """
    try:
        file_path = Path(path).expanduser()
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return True, f"Created file: {file_path}"
    except Exception as e:
        return False, f"Failed to create file: {str(e)}"


def delete_file(path: str) -> Tuple[bool, str]:
    """Delete a file or folder.
    
    Args:
        path: Path to delete
        
    Returns:
        Tuple of (success, message)
    """
    try:
        file_path = Path(path).expanduser()
        if file_path.is_file():
            file_path.unlink()
            return True, f"Deleted file: {file_path}"
        elif file_path.is_dir():
            shutil.rmtree(file_path)
            return True, f"Deleted folder: {file_path}"
        else:
            return False, f"Path not found: {file_path}"
    except Exception as e:
        return False, f"Failed to delete: {str(e)}"


def list_files(path: str = ".") -> Tuple[bool, Any]:
    """List files in a directory.
    
    Args:
        path: Directory path
        
    Returns:
        Tuple of (success, list or error message)
    """
    try:
        dir_path = Path(path).expanduser()
        if not dir_path.exists():
            return False, f"Path not found: {dir_path}"
        
        files = []
        for item in dir_path.iterdir():
            files.append({
                "name": item.name,
                "is_file": item.is_file(),
                "is_dir": item.is_dir(),
                "size": item.stat().st_size if item.is_file() else None,
                "modified": item.stat().st_mtime,
            })
        
        return True, sorted(files, key=lambda x: (not x["is_dir"], x["name"].lower()))
    except Exception as e:
        return False, f"Failed to list files: {str(e)}"


def run_command(command: str, shell: bool = True) -> Tuple[bool, str]:
    """Run a shell command safely.
    
    Args:
        command: Command string
        shell: Use shell
        
    Returns:
        Tuple of (success, message)
    """
    # Safety check - block dangerous commands
    dangerous_patterns = [
        "rm -rf /", "format", "del /f /s /q", "rmdir /s /q",
        "> /dev/sda", "dd if=", ":(){ :|: & };:",
    ]
    
    cmd_lower = command.lower()
    for pattern in dangerous_patterns:
        if pattern in cmd_lower:
            return False, f"Blocked dangerous command: {command}"
    
    return safe_subprocess(command if shell else command.split(), shell=shell, timeout=30)


def take_screenshot(path: Optional[str] = None) -> Tuple[bool, str]:
    """Take a screenshot.
    
    Args:
        path: Optional save path
        
    Returns:
        Tuple of (success, message)
    """
    pg = get_pyautogui()
    if pg is None:
        return False, "pyautogui not available for screenshots"
    
    try:
        screenshot = pg.screenshot()
        if path:
            save_path = Path(path).expanduser()
            save_path.parent.mkdir(parents=True, exist_ok=True)
            screenshot.save(str(save_path))
            return True, f"Screenshot saved to {save_path}"
        else:
            # Save to desktop
            desktop = Path.home() / "Desktop"
            if not desktop.exists():
                desktop = Path.home()
            save_path = desktop / f"screenshot_{int(os.time())}.png"
            screenshot.save(str(save_path))
            return True, f"Screenshot saved to {save_path}"
    except Exception as e:
        return False, f"Screenshot failed: {str(e)}"


def type_text(text: str, interval: float = 0.01) -> Tuple[bool, str]:
    """Type text using keyboard automation.
    
    Args:
        text: Text to type
        interval: Typing interval
        
    Returns:
        Tuple of (success, message)
    """
    pg = get_pyautogui()
    if pg is None:
        return False, "pyautogui not available for typing"
    
    try:
        pg.typewrite(text, interval=interval)
        return True, f"Typed: {text[:50]}..." if len(text) > 50 else f"Typed: {text}"
    except Exception as e:
        return False, f"Typing failed: {str(e)}"


def press_key(key: str) -> Tuple[bool, str]:
    """Press a keyboard key.
    
    Args:
        key: Key to press
        
    Returns:
        Tuple of (success, message)
    """
    pg = get_pyautogui()
    if pg is None:
        return False, "pyautogui not available"
    
    try:
        pg.press(key)
        return True, f"Pressed: {key}"
    except Exception as e:
        return False, f"Key press failed: {str(e)}"


def hotkey(*keys: str) -> Tuple[bool, str]:
    """Press a keyboard shortcut.
    
    Args:
        *keys: Keys to press together
        
    Returns:
        Tuple of (success, message)
    """
    pg = get_pyautogui()
    if pg is None:
        return False, "pyautogui not available"
    
    try:
        pg.hotkey(*keys)
        return True, f"Pressed: {'+'.join(keys)}"
    except Exception as e:
        return False, f"Hotkey failed: {str(e)}"


def get_clipboard() -> Tuple[bool, str]:
    """Get clipboard content.
    
    Returns:
        Tuple of (success, content or error)
    """
    try:
        import pyperclip
        content = pyperclip.paste()
        return True, content
    except ImportError:
        return False, "pyperclip not installed (pip install pyperclip)"
    except Exception as e:
        return False, f"Clipboard read failed: {str(e)}"


def set_clipboard(text: str) -> Tuple[bool, str]:
    """Set clipboard content.
    
    Args:
        text: Text to copy
        
    Returns:
        Tuple of (success, message)
    """
    try:
        import pyperclip
        pyperclip.copy(text)
        return True, "Copied to clipboard"
    except ImportError:
        return False, "pyperclip not installed (pip install pyperclip)"
    except Exception as e:
        return False, f"Clipboard write failed: {str(e)}"


def volume_control(action: str, value: Optional[int] = None) -> Tuple[bool, str]:
    """Control system volume.
    
    Args:
        action: Action (mute, unmute, set, up, down)
        value: Volume level (0-100)
        
    Returns:
        Tuple of (success, message)
    """
    if IS_WINDOWS:
        if action == "mute":
            return safe_subprocess(["nircmd", "mutesysvolume", "1"])
        elif action == "unmute":
            return safe_subprocess(["nircmd", "mutesysvolume", "0"])
        elif action == "set" and value is not None:
            return safe_subprocess(["nircmd", "setsysvolume", str(int(value * 655.35))])
        elif action == "up":
            return safe_subprocess(["nircmd", "changesysvolume", "5000"])
        elif action == "down":
            return safe_subprocess(["nircmd", "changesysvolume", "-5000"])
    
    elif IS_MAC:
        if action == "mute":
            return safe_subprocess(["osascript", "-e", "set volume output muted true"])
        elif action == "unmute":
            return safe_subprocess(["osascript", "-e", "set volume output muted false"])
        elif action == "set" and value is not None:
            return safe_subprocess(["osascript", "-e", f"set volume output volume {value}"])
    
    elif IS_LINUX:
        if action == "mute":
            return safe_subprocess(["amixer", "set", "Master", "mute"])
        elif action == "unmute":
            return safe_subprocess(["amixer", "set", "Master", "unmute"])
        elif action == "set" and value is not None:
            return safe_subprocess(["amixer", "set", "Master", f"{value}%"])
    
    return False, "Volume control not supported on this platform"


def brightness_control(action: str, value: Optional[int] = None) -> Tuple[bool, str]:
    """Control screen brightness.
    
    Args:
        action: Action (set, up, down)
        value: Brightness level (0-100)
        
    Returns:
        Tuple of (success, message)
    """
    if IS_WINDOWS:
        try:
            import screen_brightness_control as sbc
            if action == "set" and value is not None:
                sbc.set_brightness(value)
                return True, f"Brightness set to {value}%"
            elif action == "up":
                current = sbc.get_brightness()
                new_val = min(100, current[0] + 10)
                sbc.set_brightness(new_val)
                return True, f"Brightness increased to {new_val}%"
            elif action == "down":
                current = sbc.get_brightness()
                new_val = max(0, current[0] - 10)
                sbc.set_brightness(new_val)
                return True, f"Brightness decreased to {new_val}%"
        except ImportError:
            return False, "screen_brightness_control not installed"
        except Exception as e:
            return False, f"Brightness control failed: {str(e)}"
    
    elif IS_MAC:
        if action == "set" and value is not None:
            return safe_subprocess(["brightness", str(value / 100)])
    
    return False, "Brightness control not fully supported on this platform"


def system_control(action: str) -> Tuple[bool, str]:
    """Control system (shutdown, restart, sleep, lock).
    
    Args:
        action: Action to perform
        
    Returns:
        Tuple of (success, message)
    """
    if action not in ["shutdown", "restart", "sleep", "lock"]:
        return False, f"Unknown action: {action}"
    
    if IS_WINDOWS:
        actions = {
            "shutdown": ["shutdown", "/s", "/t", "0"],
            "restart": ["shutdown", "/r", "/t", "0"],
            "sleep": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
            "lock": ["rundll32.exe", "user32.dll,LockWorkStation"],
        }
        return safe_subprocess(actions[action], timeout=5)
    
    elif IS_MAC:
        actions = {
            "shutdown": ["osascript", "-e", "tell application 'System Events' to shut down"],
            "restart": ["osascript", "-e", "tell application 'System Events' to restart"],
            "sleep": ["osascript", "-e", "tell application 'System Events' to sleep"],
            "lock": ["pmset", "displaysleepnow"],
        }
        return safe_subprocess(actions[action], timeout=5)
    
    elif IS_LINUX:
        actions = {
            "shutdown": ["systemctl", "poweroff"],
            "restart": ["systemctl", "reboot"],
            "sleep": ["systemctl", "suspend"],
            "lock": ["gnome-screensaver-command", "-l"],
        }
        return safe_subprocess(actions[action], timeout=5)
    
    return False, "System control not supported on this platform"


def get_installed_apps() -> List[str]:
    """Get list of installed applications.
    
    Returns:
        List of app names
    """
    apps = []
    
    if IS_WINDOWS:
        # Check Start Menu
        start_menu_paths = [
            Path(os.environ.get("PROGRAMDATA", "C:/ProgramData")) / "Microsoft/Windows/Start Menu/Programs",
            Path.home() / "AppData/Roaming/Microsoft/Windows/Start Menu/Programs",
        ]
        
        for path in start_menu_paths:
            if path.exists():
                for item in path.rglob("*.lnk"):
                    apps.append(item.stem)
    
    elif IS_MAC:
        apps_dir = Path("/Applications")
        if apps_dir.exists():
            for app in apps_dir.iterdir():
                if app.suffix == ".app":
                    apps.append(app.stem)
    
    elif IS_LINUX:
        desktop_dirs = [
            Path("/usr/share/applications"),
            Path.home() / ".local/share/applications",
        ]
        
        for d in desktop_dirs:
            if d.exists():
                for f in d.glob("*.desktop"):
                    apps.append(f.stem)
    
    return sorted(set(apps))


def open_folder(path: str) -> Tuple[bool, str]:
    """Open a folder in the file manager.
    
    Args:
        path: Folder path
        
    Returns:
        Tuple of (success, message)
    """
    folder_path = Path(path).expanduser()
    
    if not folder_path.exists():
        return False, f"Folder not found: {folder_path}"
    
    if IS_WINDOWS:
        return safe_subprocess(["explorer", str(folder_path)])
    elif IS_MAC:
        return safe_subprocess(["open", str(folder_path)])
    elif IS_LINUX:
        return safe_subprocess(["xdg-open", str(folder_path)])
    
    return False, "Folder opening not supported"
