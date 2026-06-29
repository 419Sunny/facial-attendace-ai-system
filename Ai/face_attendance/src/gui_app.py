"""
gui_app.py
Main application window for the Face Recognition Attendance System.

Built with CustomTkinter for a modern look. The window has a sidebar
for navigation between three screens:
    - Dashboard       : overview + quick stats
    - Enroll Student   : capture face samples for a new student
    - Take Attendance  : live recognition + automatic attendance logging
    - View Records      : browse saved attendance CSVs in a table

This file only handles UI/event wiring. All face logic lives in
face_engine.py and all attendance persistence lives in attendance_log.py.
"""

import threading
import time
from datetime import datetime

import cv2
import customtkinter as ctk
from PIL import Image, ImageTk
from tkinter import ttk, messagebox

from . import config
from .face_engine import FaceEngine
from . import attendance_log

ctk.set_appearance_mode(config.THEME_MODE)
ctk.set_default_color_theme(config.THEME_COLOR)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(config.APP_TITLE)
        self.geometry(config.WINDOW_SIZE)
        self.minsize(1000, 620)

        self.engine = FaceEngine()
        self.camera = None  # cv2.VideoCapture, opened lazily per-screen

        # Layout: sidebar (left) + content area (right)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()

        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for FrameClass in (DashboardFrame, EnrollFrame, AttendanceFrame, RecordsFrame):
            frame = FrameClass(self.content, self)
            self.frames[FrameClass.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("DashboardFrame")

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_rowconfigure(6, weight=1)

        title = ctk.CTkLabel(
            sidebar, text="HallMaster\nVision",
            font=ctk.CTkFont(size=20, weight="bold"), justify="left"
        )
        title.grid(row=0, column=0, padx=20, pady=(24, 4), sticky="w")

        subtitle = ctk.CTkLabel(
            sidebar, text="Face Attendance System",
            font=ctk.CTkFont(size=12), text_color="gray"
        )
        subtitle.grid(row=1, column=0, padx=20, pady=(0, 24), sticky="w")

        nav_items = [
            ("Dashboard", "DashboardFrame"),
            ("Enroll Student", "EnrollFrame"),
            ("Take Attendance", "AttendanceFrame"),
            ("View Records", "RecordsFrame"),
        ]
        for i, (label, frame_name) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w",
                command=lambda f=frame_name: self.show_frame(f)
            )
            btn.grid(row=i, column=0, padx=16, pady=6, sticky="ew")

        status = ctk.CTkLabel(
            sidebar, text="Camera idle", text_color="gray", font=ctk.CTkFont(size=11)
        )
        status.grid(row=7, column=0, padx=20, pady=(0, 16), sticky="sw")
        self.camera_status_label = status

    # ------------------------------------------------------------------
    def show_frame(self, name: str):
        # Release the camera whenever we navigate away from a screen
        # that was using it, so only one screen ever owns the webcam.
        self.release_camera()
        frame = self.frames[name]
        frame.tkraise()
        if hasattr(frame, "on_show"):
            frame.on_show()

    # ------------------------------------------------------------------
    def get_camera(self):
        """Lazily open the default webcam (index 0). Shared accessor so
        only one VideoCapture object exists at a time."""
        if self.camera is None or not self.camera.isOpened():
            self.camera = cv2.VideoCapture(0)
            self.camera_status_label.configure(text="Camera active", text_color="#4CAF50")
        return self.camera

    def release_camera(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None
            self.camera_status_label.configure(text="Camera idle", text_color="gray")

    def _on_close(self):
        self.release_camera()
        self.destroy()


# =============================================================================
# Dashboard
# =============================================================================
class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        heading = ctk.CTkLabel(self, text="Dashboard", font=ctk.CTkFont(size=26, weight="bold"))
        heading.pack(anchor="w", padx=30, pady=(30, 4))

        sub = ctk.CTkLabel(
            self, text="Overview of enrolled students and today's attendance",
            text_color="gray"
        )
        sub.pack(anchor="w", padx=30, pady=(0, 20))

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=30)

        self.enrolled_card = self._stat_card(cards, "Enrolled Students", "0")
        self.enrolled_card.grid(row=0, column=0, padx=(0, 16), pady=8, sticky="nsew")

        self.present_card = self._stat_card(cards, "Present Today", "0")
        self.present_card.grid(row=0, column=1, padx=16, pady=8, sticky="nsew")

        self.date_card = self._stat_card(cards, "Today's Date", datetime.now().strftime("%Y-%m-%d"))
        self.date_card.grid(row=0, column=2, padx=(16, 0), pady=8, sticky="nsew")

        for i in range(3):
            cards.grid_columnconfigure(i, weight=1)

        info = ctk.CTkLabel(
            self,
            text=(
                "How to use this system:\n\n"
                "1.  Go to 'Enroll Student' and register each student with their webcam.\n"
                "2.  Go to 'Take Attendance' to start live recognition \u2014 students are\n"
                "     marked present automatically when recognized.\n"
                "3.  Go to 'View Records' to see or export attendance for any date."
            ),
            justify="left", anchor="w", font=ctk.CTkFont(size=13)
        )
        info.pack(anchor="w", padx=30, pady=(30, 0))

    def _stat_card(self, parent, label, value):
        card = ctk.CTkFrame(parent, corner_radius=12)
        ctk.CTkLabel(card, text=label, text_color="gray", font=ctk.CTkFont(size=13)).pack(
            anchor="w", padx=18, pady=(16, 0)
        )
        value_label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=30, weight="bold"))
        value_label.pack(anchor="w", padx=18, pady=(0, 16))
        card.value_label = value_label
        return card

    def on_show(self):
        self.enrolled_card.value_label.configure(text=str(len(self.app.engine.students)))
        rows = attendance_log.read_attendance()
        self.present_card.value_label.configure(text=str(len(rows)))
        self.date_card.value_label.configure(text=datetime.now().strftime("%Y-%m-%d"))


# =============================================================================
# Enroll Student
# =============================================================================
class EnrollFrame(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.capturing = False
        self.samples_captured = 0
        self.last_capture_time = 0
        self.current_student_id = None
        self.current_name = None

        heading = ctk.CTkLabel(self, text="Enroll Student", font=ctk.CTkFont(size=26, weight="bold"))
        heading.grid(row=0, column=0, columnspan=2, sticky="w", padx=30, pady=(30, 16))

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.grid(row=1, column=0, sticky="new", padx=30)

        ctk.CTkLabel(form, text="Student ID").grid(row=0, column=0, sticky="w", pady=(0, 4))
        self.id_entry = ctk.CTkEntry(form, placeholder_text="e.g. STU001", width=240)
        self.id_entry.grid(row=1, column=0, sticky="w", pady=(0, 12))

        ctk.CTkLabel(form, text="Full Name").grid(row=2, column=0, sticky="w", pady=(0, 4))
        self.name_entry = ctk.CTkEntry(form, placeholder_text="e.g. Emmanuel Owusu", width=240)
        self.name_entry.grid(row=3, column=0, sticky="w", pady=(0, 12))

        self.start_btn = ctk.CTkButton(form, text="Start Capture", command=self.start_capture)
        self.start_btn.grid(row=4, column=0, sticky="w", pady=(10, 4))

        self.stop_btn = ctk.CTkButton(
            form, text="Finish & Save", command=self.finish_capture,
            fg_color="#2E7D32", hover_color="#1B5E20", state="disabled"
        )
        self.stop_btn.grid(row=5, column=0, sticky="w", pady=4)

        self.progress_label = ctk.CTkLabel(form, text="0 / {} samples captured".format(
            config.SAMPLES_PER_STUDENT), text_color="gray")
        self.progress_label.grid(row=6, column=0, sticky="w", pady=(16, 4))

        self.progress_bar = ctk.CTkProgressBar(form, width=240)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=7, column=0, sticky="w")

        self.hint_label = ctk.CTkLabel(
            form,
            text="Tip: turn your head slightly between captures\nfor more robust recognition.",
            text_color="gray", justify="left", font=ctk.CTkFont(size=12)
        )
        self.hint_label.grid(row=8, column=0, sticky="w", pady=(20, 0))

        # Video preview panel
        self.video_label = ctk.CTkLabel(self, text="Camera preview will appear here", width=560, height=420)
        self.video_label.grid(row=1, column=1, padx=30, pady=(0, 20), sticky="n")

        self.grid_columnconfigure(1, weight=1)

    def on_show(self):
        self.capturing = False
        self.samples_captured = 0
        self.progress_bar.set(0)
        self.progress_label.configure(text="0 / {} samples captured".format(config.SAMPLES_PER_STUDENT))
        self.stop_btn.configure(state="disabled")
        self.start_btn.configure(state="normal")

    def start_capture(self):
        student_id = self.id_entry.get().strip()
        name = self.name_entry.get().strip()

        if not student_id or not name:
            messagebox.showwarning("Missing info", "Please enter both Student ID and Full Name.")
            return

        self.current_student_id = student_id
        self.current_name = name
        self.samples_captured = 0
        self.capturing = True
        self.last_capture_time = 0

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.id_entry.configure(state="disabled")
        self.name_entry.configure(state="disabled")

        self._update_frame()

    def _update_frame(self):
        if not self.capturing:
            return

        cam = self.app.get_camera()
        ok, frame = cam.read()
        if not ok:
            self.after(30, self._update_frame)
            return

        frame = cv2.flip(frame, 1)  # mirror, feels natural to the user
        now = time.time()

        if (
            self.samples_captured < config.SAMPLES_PER_STUDENT
            and now - self.last_capture_time > (config.ENROLLMENT_FRAME_INTERVAL / 10)
        ):
            added = self.app.engine.enroll_sample(self.current_student_id, self.current_name, frame)
            if added:
                self.samples_captured += 1
                self.last_capture_time = now
                self.progress_label.configure(
                    text=f"{self.samples_captured} / {config.SAMPLES_PER_STUDENT} samples captured"
                )
                self.progress_bar.set(self.samples_captured / config.SAMPLES_PER_STUDENT)

        self._render_frame(frame)

        if self.samples_captured >= config.SAMPLES_PER_STUDENT:
            self.capturing = False
            messagebox.showinfo(
                "Enrollment ready",
                f"Captured {self.samples_captured} samples for {self.current_name}.\n"
                "Click 'Finish & Save' to store this student."
            )
            return

        self.after(30, self._update_frame)

    def _render_frame(self, bgr_frame):
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((560, 420))
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk  # keep reference, avoid garbage collection
        self.video_label.configure(image=imgtk, text="")

    def finish_capture(self):
        self.capturing = False
        if self.samples_captured == 0:
            messagebox.showwarning("No samples", "No face samples were captured. Try again.")
        else:
            self.app.engine.save_encodings()
            messagebox.showinfo(
                "Student saved",
                f"{self.current_name} ({self.current_student_id}) enrolled with "
                f"{self.samples_captured} samples."
            )

        self.id_entry.configure(state="normal")
        self.name_entry.configure(state="normal")
        self.id_entry.delete(0, "end")
        self.name_entry.delete(0, "end")
        self.app.release_camera()
        self.on_show()


# =============================================================================
# Take Attendance
# =============================================================================
class AttendanceFrame(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.running = False

        heading = ctk.CTkLabel(self, text="Take Attendance", font=ctk.CTkFont(size=26, weight="bold"))
        heading.grid(row=0, column=0, columnspan=2, sticky="w", padx=30, pady=(30, 16))

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="new", padx=30)

        self.start_btn = ctk.CTkButton(controls, text="Start Recognition", command=self.start)
        self.start_btn.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.stop_btn = ctk.CTkButton(
            controls, text="Stop", command=self.stop,
            fg_color="#B71C1C", hover_color="#7F0000", state="disabled"
        )
        self.stop_btn.grid(row=1, column=0, sticky="w", pady=4)

        self.last_marked_label = ctk.CTkLabel(
            controls, text="No one marked yet", text_color="gray", font=ctk.CTkFont(size=13)
        )
        self.last_marked_label.grid(row=2, column=0, sticky="w", pady=(20, 4))

        self.session_list = ctk.CTkTextbox(controls, width=240, height=300)
        self.session_list.grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.session_list.configure(state="disabled")

        self.video_label = ctk.CTkLabel(self, text="Camera preview will appear here", width=560, height=420)
        self.video_label.grid(row=1, column=1, padx=30, pady=(0, 20), sticky="n")

        self.grid_columnconfigure(1, weight=1)

        self._marked_this_session = []

    def on_show(self):
        self.running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")

    def start(self):
        if not self.app.engine.students:
            messagebox.showwarning(
                "No enrolled students",
                "Please enroll at least one student before taking attendance."
            )
            return

        self.running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self._update_frame()

    def stop(self):
        self.running = False
        self.app.release_camera()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")

    def _update_frame(self):
        if not self.running:
            return

        cam = self.app.get_camera()
        ok, frame = cam.read()
        if not ok:
            self.after(30, self._update_frame)
            return

        frame = cv2.flip(frame, 1)
        results = self.app.engine.recognize_faces(frame)

        for (top, right, bottom, left), student_id, name, confidence in results:
            color = (0, 200, 0) if student_id else (0, 0, 220)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            label = f"{name} ({confidence:.0%})" if student_id else "Unknown"
            cv2.rectangle(frame, (left, bottom - 24), (right, bottom), color, cv2.FILLED)
            cv2.putText(
                frame, label, (left + 4, bottom - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1
            )

            if student_id:
                was_new = attendance_log.mark_present(student_id, name)
                if was_new:
                    self._marked_this_session.append(f"{datetime.now().strftime('%H:%M:%S')}  {name}")
                    self.last_marked_label.configure(
                        text=f"Marked present: {name}", text_color="#4CAF50"
                    )
                    self._refresh_session_list()

        self._render_frame(frame)
        self.after(30, self._update_frame)

    def _render_frame(self, bgr_frame):
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((560, 420))
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk, text="")

    def _refresh_session_list(self):
        self.session_list.configure(state="normal")
        self.session_list.delete("1.0", "end")
        for line in reversed(self._marked_this_session):
            self.session_list.insert("end", line + "\n")
        self.session_list.configure(state="disabled")


# =============================================================================
# View Records
# =============================================================================
class RecordsFrame(ctk.CTkFrame):
    def __init__(self, parent, app: App):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        heading = ctk.CTkLabel(self, text="View Records", font=ctk.CTkFont(size=26, weight="bold"))
        heading.pack(anchor="w", padx=30, pady=(30, 16))

        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=30)

        ctk.CTkLabel(top_bar, text="Date:").pack(side="left", padx=(0, 8))
        self.date_dropdown = ctk.CTkComboBox(top_bar, values=["(no records yet)"], width=180,
                                              command=self._load_selected_date)
        self.date_dropdown.pack(side="left")

        refresh_btn = ctk.CTkButton(top_bar, text="Refresh", width=90, command=self.on_show)
        refresh_btn.pack(side="left", padx=12)

        # Use a ttk.Treeview for a proper data table (customtkinter has no
        # native table widget, so we style ttk to match the dark theme).
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", fieldbackground="#2b2b2b",
                         foreground="white", rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#1f1f1f", foreground="white",
                         font=("Arial", 11, "bold"))
        style.map("Treeview", background=[("selected", "#1f6aa5")])

        self.tree = ttk.Treeview(table_frame, columns=config.ATTENDANCE_COLUMNS, show="headings")
        for col in config.ATTENDANCE_COLUMNS:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def on_show(self):
        dates = attendance_log.list_available_dates()
        if dates:
            self.date_dropdown.configure(values=dates)
            self.date_dropdown.set(dates[0])
            self._load_selected_date(dates[0])
        else:
            self.date_dropdown.configure(values=["(no records yet)"])
            self.date_dropdown.set("(no records yet)")
            self._clear_table()

    def _load_selected_date(self, date_str):
        self._clear_table()
        if date_str == "(no records yet)":
            return
        rows = attendance_log.read_attendance(date_str)
        for row in rows:
            self.tree.insert("", "end", values=[row[col] for col in config.ATTENDANCE_COLUMNS])

    def _clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)


def run():
    app = App()
    app.mainloop()
