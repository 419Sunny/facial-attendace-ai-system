"""
config.py
Central configuration: paths, constants, and tunable parameters
for the Face Recognition Attendance System.

Keeping these in one place makes the system easy to demo, tune,
and document in the project report.
"""

import os

# ---------------------------------------------------------------------------
# Project root (this file lives in src/, so root is one level up)
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
KNOWN_FACES_DIR = os.path.join(DATA_DIR, "known_faces")
ATTENDANCE_DIR = os.path.join(DATA_DIR, "attendance")
ENCODINGS_FILE = os.path.join(DATA_DIR, "encodings.pkl")

# Make sure required folders exist on import
for folder in (DATA_DIR, KNOWN_FACES_DIR, ATTENDANCE_DIR):
    os.makedirs(folder, exist_ok=True)

# ---------------------------------------------------------------------------
# Enrollment settings
# ---------------------------------------------------------------------------
# Number of face samples captured per student during enrollment.
# More samples = better recognition accuracy, at the cost of enrollment time.
SAMPLES_PER_STUDENT = 20

# Minimum gap (in frames) between saved samples during enrollment,
# so we don't save 20 near-identical frames in under a second.
ENROLLMENT_FRAME_INTERVAL = 4

# ---------------------------------------------------------------------------
# Recognition settings
# ---------------------------------------------------------------------------
# face_recognition uses a distance metric: LOWER distance = MORE similar.
# 0.6 is the library's default and a reasonable starting point.
# Lowering this (e.g. 0.45-0.5) makes matching stricter (fewer false positives,
# more false "unknown"). Raising it makes matching looser.
RECOGNITION_TOLERANCE = 0.5

# How many times the same student can be marked present in one calendar day.
# Attendance logging is deduplicated automatically, but this is documented
# here for clarity and report-writing purposes.
ALLOW_MULTIPLE_LOGS_PER_DAY = False

# Resize factor applied to camera frames before face detection, purely for
# performance (smaller frame = faster detection). Detected box coordinates
# are scaled back up before drawing/display.
FRAME_RESIZE_SCALE = 0.5

# Which face_recognition detection model to use: "hog" (CPU, fast, default)
# or "cnn" (more accurate, much slower, needs GPU to be practical).
DETECTION_MODEL = "hog"

# ---------------------------------------------------------------------------
# Attendance CSV settings
# ---------------------------------------------------------------------------
ATTENDANCE_COLUMNS = ["Student ID", "Name", "Date", "Time", "Status"]

# ---------------------------------------------------------------------------
# UI settings
# ---------------------------------------------------------------------------
APP_TITLE = "HallMaster Vision \u2014 Face Recognition Attendance System"
WINDOW_SIZE = "1100x680"
THEME_MODE = "dark"          # "dark" or "light" (customtkinter)
THEME_COLOR = "blue"          # customtkinter built-in color theme
