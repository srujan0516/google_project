"""
Helper functions for DialTutor
"""

import os
import json
from datetime import datetime


def load_json_file(filepath):
    """Load JSON file safely"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return None


def save_json_file(filepath, data):
    """Save data to JSON file"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_timestamp():
    """Get current timestamp in ISO format"""
    return datetime.utcnow().isoformat()


def format_duration(seconds):
    """Format seconds to HH:MM:SS"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{int(hours):02d}:{int(minutes):02d}:{int(secs):02d}"


def sanitize_input(text):
    """Sanitize user input"""
    if not isinstance(text, str):
        return ""
    # Remove leading/trailing whitespace and limit length
    return text.strip()[:1000]
