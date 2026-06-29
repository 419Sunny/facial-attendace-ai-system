# HallMaster Vision — Face Recognition Attendance System

An AI-based facial recognition attendance system built with Python, OpenCV,
and the `face_recognition` library, with a modern desktop GUI (CustomTkinter).

Students are enrolled via webcam (their face is captured and encoded).
During a class session, the system runs live recognition on the webcam
feed and automatically logs each recognized student as "Present" in a
daily CSV file — no manual marking required.

---

## 1. Requirements

- Python 3.9–3.11 recommended (3.12 also generally works, but `dlib`
  wheels are most readily available for 3.9–3.11 on Windows)
- A working webcam
- Windows, macOS, or Linux

> **Important:** `face_recognition` depends on `dlib`, which is a C++
> library with Python bindings. On some systems `pip install dlib` will
> try to compile from source, which can take a long time and requires
> CMake and a C++ compiler. See the OS-specific notes below.

---

## 2. Installation

### Step 1 — Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 2 — Install dlib first (OS-specific)

**Windows (easiest path):**
```bash
pip install cmake
pip install dlib
```
If that fails, install a prebuilt dlib wheel matching your Python version
from a trusted wheel source, or install Visual Studio Build Tools
("Desktop development with C++") first, then retry `pip install dlib`.

**macOS:**
```bash
brew install cmake
pip install dlib
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install -y cmake build-essential
pip install dlib
```

### Step 3 — Install the rest of the requirements

```bash
pip install -r requirements.txt
```

---

## 3. Running the application

From the project root folder:

```bash
python main.py
```

A window titled **"HallMaster Vision"** will open with a sidebar:
**Dashboard**, **Enroll Student**, **Take Attendance**, **View Records**.

---

## 4. How to use it

### Enroll a student
1. Go to **Enroll Student**.
2. Enter a Student ID (e.g. `STU001`) and Full Name.
3. Click **Start Capture**. Look at the camera and slowly turn your head
   slightly left/right/up/down — the system captures 20 samples
   automatically as it detects your face clearly.
4. When capture finishes, click **Finish & Save**.
5. Repeat for each student you want enrolled.

Captured face images are saved under `data/known_faces/<student_id>/`
(this is your "dataset" deliverable). Encodings are saved to
`data/encodings.pkl` so the app remembers enrolled students next time
it's launched.

### Take attendance
1. Go to **Take Attendance** and click **Start Recognition**.
2. As enrolled students appear on camera, their name and a confidence
   percentage appear in a green box. They're automatically marked
   "Present" once, with a timestamp, in today's CSV file.
3. Unrecognized faces are boxed in red and labeled "Unknown" — they are
   not logged.
4. Click **Stop** when the session is done.

### View records
- Go to **View Records**, pick a date from the dropdown, and the table
  shows Student ID, Name, Date, Time, and Status for that day.
- Attendance files live in `data/attendance/YYYY-MM-DD.csv` and can be
  opened directly in Excel for your report screenshots.

---

## 5. Project structure

```
face_attendance/
├── main.py                  # entry point
├── requirements.txt
├── README.md
├── src/
│   ├── config.py            # paths & tunable settings
│   ├── face_engine.py       # enrollment + recognition logic
│   ├── attendance_log.py    # CSV read/write logic
│   └── gui_app.py           # CustomTkinter GUI
└── data/
    ├── known_faces/         # saved face images per student (the dataset)
    ├── attendance/           # one CSV per day
    └── encodings.pkl        # saved face encodings (auto-generated)
```

---

## 6. Tuning recognition accuracy

In `src/config.py`:

- `RECOGNITION_TOLERANCE` (default `0.5`) — lower = stricter matching
  (fewer false positives, but may reject legitimate matches in poor
  lighting). Try `0.45`–`0.55` if you get misclassifications.
- `SAMPLES_PER_STUDENT` (default `20`) — more samples generally improves
  accuracy, especially across different lighting/angles, at the cost of
  longer enrollment time.
- `DETECTION_MODEL` — `"hog"` (fast, CPU-only, default) or `"cnn"`
  (more accurate, much slower without a GPU).

---

## 7. Known limitations (for your report's "Recommendations" section)

- Recognition accuracy drops in poor lighting or with partial face
  occlusion (masks, extreme angles).
- The system currently runs as a local desktop app for a single camera;
  a real classroom deployment serving many rooms would need a
  client-server architecture with centralized storage.
- No liveness detection — a printed photo could potentially be matched.
  Production systems typically add blink/motion-based liveness checks.
- Scaling to a full class roster (30+ students) is supported by the
  data model, but enrollment time and recognition load both increase
  with the number of enrolled students.
