"""
attendance_log.py
Handles writing and reading attendance records as CSV files, one file
per calendar day (data/attendance/YYYY-MM-DD.csv). This keeps the
"dataset"/output simple, human-readable, and easy to open in Excel for
the project report's screenshots.
"""

import os
import csv
from datetime import datetime
from typing import List, Dict

from . import config


def _today_file() -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(config.ATTENDANCE_DIR, f"{today}.csv")


def _ensure_file_has_header(path: str) -> None:
    if not os.path.exists(path):
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(config.ATTENDANCE_COLUMNS)


def already_marked_today(student_id: str) -> bool:
    """Check if a student already has an attendance row for today."""
    path = _today_file()
    if not os.path.exists(path):
        return False
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Student ID"] == student_id:
                return True
    return False


def mark_present(student_id: str, name: str) -> bool:
    """
    Append an attendance row for the given student, for today, IF they
    have not already been marked present today (unless config allows
    multiple logs per day).

    Returns True if a new row was written, False if skipped (duplicate).
    """
    if not config.ALLOW_MULTIPLE_LOGS_PER_DAY and already_marked_today(student_id):
        return False

    path = _today_file()
    _ensure_file_has_header(path)

    now = datetime.now()
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            student_id,
            name,
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            "Present",
        ])
    return True


def read_attendance(date_str: str = None) -> List[Dict[str, str]]:
    """
    Read attendance rows for a given date (YYYY-MM-DD). Defaults to today.
    Returns a list of dicts, one per row, in insertion order.
    """
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(config.ATTENDANCE_DIR, f"{date_str}.csv")

    if not os.path.exists(path):
        return []

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def list_available_dates() -> List[str]:
    """Return all dates (YYYY-MM-DD) that have an attendance file, newest first."""
    if not os.path.exists(config.ATTENDANCE_DIR):
        return []
    dates = [
        fname[:-4] for fname in os.listdir(config.ATTENDANCE_DIR)
        if fname.endswith(".csv")
    ]
    return sorted(dates, reverse=True)
