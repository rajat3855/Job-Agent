"""
tracker.py — Utilities for reading and displaying the applications tracker
"""

import json
import os
import pandas as pd


TRACKER_PATH = "applications.json"

STATUS_COLORS = {
    "To Apply":  "#6366f1",
    "Applied":   "#3b82f6",
    "Interview": "#f59e0b",
    "Offer":     "#10b981",
    "Rejected":  "#ef4444",
}


def load_applications() -> list[dict]:
    """Load all saved applications from the tracker JSON file."""
    if not os.path.exists(TRACKER_PATH):
        return []
    with open(TRACKER_PATH, "r") as f:
        return json.load(f)


def to_dataframe() -> pd.DataFrame:
    """Convert tracker data to a pandas DataFrame for display."""
    apps = load_applications()
    if not apps:
        return pd.DataFrame(columns=["company", "role", "match_score", "status", "saved_at", "url"])
    df = pd.DataFrame(apps)
    # Ensure all expected columns exist
    for col in ["company", "role", "match_score", "status", "saved_at", "url", "notes"]:
        if col not in df.columns:
            df[col] = ""
    return df[["company", "role", "match_score", "status", "saved_at", "notes", "url"]]


def update_status(index: int, new_status: str) -> bool:
    """Update the status of an application by its index."""
    apps = load_applications()
    if 0 <= index < len(apps):
        apps[index]["status"] = new_status
        with open(TRACKER_PATH, "w") as f:
            json.dump(apps, f, indent=2)
        return True
    return False


def delete_application(index: int) -> bool:
    """Delete an application by its index."""
    apps = load_applications()
    if 0 <= index < len(apps):
        apps.pop(index)
        with open(TRACKER_PATH, "w") as f:
            json.dump(apps, f, indent=2)
        return True
    return False
