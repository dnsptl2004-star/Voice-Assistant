"""
NOVA AI OS - Memory Store Module
Simple JSON-based memory for user preferences and common tasks.

Created by Dhruv Patel
"""

import json
import os
from pathlib import Path
from typing import Any, Optional, Dict
from datetime import datetime

# Memory file path
MEMORY_DIR = Path(__file__).resolve().parent / "data"
MEMORY_FILE = MEMORY_DIR / "nova_memory.json"


def _ensure_memory_file():
    """Ensure memory directory and file exist."""
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    if not MEMORY_FILE.exists():
        MEMORY_FILE.write_text(json.dumps({}), encoding="utf-8")


def load_memory() -> Dict[str, Any]:
    """Load all memory data.
    
    Returns:
        Dictionary of stored memory
    """
    _ensure_memory_file()
    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def save_memory(data: Dict[str, Any]):
    """Save memory data to file.
    
    Args:
        data: Dictionary to save
    """
    _ensure_memory_file()
    MEMORY_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def remember(key: str, value: Any):
    """Store a memory value.
    
    Args:
        key: Memory key
        value: Value to store (must be JSON serializable)
    """
    # Skip sensitive data
    sensitive_keys = ['password', 'token', 'secret', 'key', 'credential', 'auth']
    if any(s in key.lower() for s in sensitive_keys):
        return
    
    data = load_memory()
    data[key] = {
        "value": value,
        "updated": datetime.now().isoformat(),
    }
    save_memory(data)


def recall(key: str, default: Any = None) -> Any:
    """Recall a memory value.
    
    Args:
        key: Memory key
        default: Default value if not found
        
    Returns:
        Stored value or default
    """
    data = load_memory()
    entry = data.get(key)
    if entry and isinstance(entry, dict) and "value" in entry:
        return entry["value"]
    return default


def forget(key: str) -> bool:
    """Forget a memory entry.
    
    Args:
        key: Key to remove
        
    Returns:
        True if removed
    """
    data = load_memory()
    if key in data:
        del data[key]
        save_memory(data)
        return True
    return False


def get_user_preferences() -> Dict[str, Any]:
    """Get all user preferences.
    
    Returns:
        Dictionary of preferences
    """
    return {
        "preferred_language": recall("preferred_language", "auto"),
        "preferred_apps": recall("preferred_apps", []),
        "common_tasks": recall("common_tasks", []),
        "coding_language": recall("coding_language", "python"),
        "theme": recall("theme", "dark"),
        "tts_enabled": recall("tts_enabled", True),
    }


def update_preference(key: str, value: Any):
    """Update a user preference.
    
    Args:
        key: Preference key
        value: New value
    """
    remember(f"preference_{key}", value)
    remember(key, value)


def add_common_task(task: str):
    """Add a task to common tasks.
    
    Args:
        task: Task description
    """
    tasks = recall("common_tasks", [])
    if task not in tasks:
        tasks.append(task)
        remember("common_tasks", tasks[-20:])  # Keep last 20


def add_preferred_app(app: str):
    """Add an app to preferred apps.
    
    Args:
        app: App name
    """
    apps = recall("preferred_apps", [])
    if app not in apps:
        apps.append(app)
        remember("preferred_apps", apps[-10:])  # Keep last 10


def clear_all_memory():
    """Clear all memory (use with caution)."""
    save_memory({})


def get_memory_summary() -> str:
    """Get a summary of stored memory.
    
    Returns:
        Summary string
    """
    data = load_memory()
    prefs = get_user_preferences()
    
    lines = ["Memory Summary:"]
    lines.append(f"Total entries: {len(data)}")
    lines.append(f"Preferred language: {prefs['preferred_language']}")
    lines.append(f"Coding language: {prefs['coding_language']}")
    lines.append(f"Theme: {prefs['theme']}")
    lines.append(f"Preferred apps: {', '.join(prefs['preferred_apps']) or 'None'}")
    lines.append(f"Common tasks: {len(prefs['common_tasks'])} stored")
    
    return "\n".join(lines)
