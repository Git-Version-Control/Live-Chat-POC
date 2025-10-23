"""
Socket.IO event handler registration system.
This module automatically imports all event modules in the events directory.
"""

import importlib
import os
from pathlib import Path

# Get the current directory
current_dir = Path(__file__).parent


def register_all_events():
    """
    Dynamically import all Python modules in the events directory to register
    their Socket.IO event handlers.
    """
    # Skip __init__.py and any __pycache__ directories
    excluded_files = ["__init__.py", "__pycache__"]

    # Get all Python files in the current directory
    event_files = [
        f[:-3]
        for f in os.listdir(current_dir)
        if f.endswith(".py") and f not in excluded_files
    ]

    # Import each event module
    for event_module in event_files:
        try:
            importlib.import_module(f"sockets.events.{event_module}")
            print(f"✅ Loaded event handlers from: {event_module}")
        except Exception as e:
            print(f"❌ Failed to load events from {event_module}: {str(e)}")

    return event_files


# Register all events when this package is imported
loaded_modules = register_all_events()
