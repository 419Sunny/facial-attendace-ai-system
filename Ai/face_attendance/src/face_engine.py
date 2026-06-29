"""
face_engine.py
Core face recognition logic: building/loading the known-face encodings
database, encoding new student samples, and matching faces seen on
camera against known students.

This module has NO GUI code in it on purpose -- it is the "model" layer,
testable and reusable independent of Tkinter. The GUI layer (gui_app.py)
calls into this module.
"""

import os
import pickle
import logging
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

import cv2
import face_recognition
import numpy as np

from . import config

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


@dataclass
class StudentRecord:
    """One enrolled student and all of their stored face encodings."""
    student_id: str
    name: str
    encodings: List[np.ndarray] = field(default_factory=list)


class FaceEngine:
    """
    Owns the in-memory database of known student face encodings and
    provides enrollment + recognition operations.

    The encodings database is persisted to disk as a pickle file
    (config.ENCODINGS_FILE) so it survives app restarts without needing
    to re-process every stored image each time.
    """

    def __init__(self):
        self.students: dict[str, StudentRecord] = {}
        self.load_encodings()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def load_encodings(self) -> None:
        """Load previously saved encodings from disk, if present."""
        if os.path.exists(config.ENCODINGS_FILE):
            try:
                with open(config.ENCODINGS_FILE, "rb") as f:
                    self.students = pickle.load(f)
                logger.info("Loaded %d enrolled student(s) from disk.", len(self.students))
            except (pickle.PickleError, EOFError) as exc:
                logger.warning("Could not load encodings file (%s). Starting fresh.", exc)
                self.students = {}
        else:
            self.students = {}

    def save_encodings(self) -> None:
        """Persist the current encodings database to disk."""
        with open(config.ENCODINGS_FILE, "wb") as f:
            pickle.dump(self.students, f)
        logger.info("Saved encodings for %d student(s).", len(self.students))

    # ------------------------------------------------------------------
    # Enrollment
    # ------------------------------------------------------------------
    def enroll_sample(self, student_id: str, name: str, bgr_frame: np.ndarray) -> bool:
        """
        Process a single camera frame during enrollment: detect a face,
        compute its encoding, and add it to the student's record.

        Returns True if a face was found and added, False otherwise
        (e.g. no face in frame, or more than one face -- we require
        exactly one face in an enrollment frame to avoid encoding the
        wrong person).
        """
        rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model=config.DETECTION_MODEL)

        if len(face_locations) != 1:
            return False  # require exactly one clear face

        encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        if not encodings:
            return False

        record = self.students.setdefault(
            student_id, StudentRecord(student_id=student_id, name=name)
        )
        record.name = name  # keep name up to date in case it was corrected
        record.encodings.append(encodings[0])

        # Also save the raw image to data/known_faces/<student_id>/ as the
        # "dataset" deliverable required by the project submission.
        student_dir = os.path.join(config.KNOWN_FACES_DIR, student_id)
        os.makedirs(student_dir, exist_ok=True)
        existing = len(os.listdir(student_dir))
        image_path = os.path.join(student_dir, f"{student_id}_{existing + 1}.jpg")
        cv2.imwrite(image_path, bgr_frame)

        return True

    def sample_count(self, student_id: str) -> int:
        record = self.students.get(student_id)
        return len(record.encodings) if record else 0

    def remove_student(self, student_id: str) -> None:
        self.students.pop(student_id, None)
        self.save_encodings()

    def list_students(self) -> List[StudentRecord]:
        return sorted(self.students.values(), key=lambda r: r.name.lower())

    # ------------------------------------------------------------------
    # Recognition
    # ------------------------------------------------------------------
    def _flat_encoding_index(self) -> Tuple[List[np.ndarray], List[str]]:
        """
        Flatten the {student_id: [encodings]} structure into two parallel
        lists, since face_recognition's comparison functions work on flat
        lists of encodings.
        """
        flat_encodings: List[np.ndarray] = []
        owner_ids: List[str] = []
        for student_id, record in self.students.items():
            for enc in record.encodings:
                flat_encodings.append(enc)
                owner_ids.append(student_id)
        return flat_encodings, owner_ids

    def recognize_faces(
        self, bgr_frame: np.ndarray
    ) -> List[Tuple[Tuple[int, int, int, int], Optional[str], Optional[str], float]]:
        """
        Detect and identify every face in a frame.

        Returns a list of tuples:
            (face_box, student_id_or_None, name_or_None, confidence)

        face_box is (top, right, bottom, left) in ORIGINAL frame coordinates.
        confidence is 1.0 - distance, clamped to [0, 1], higher = more sure.
        student_id/name are None when the face does not match any enrolled
        student within config.RECOGNITION_TOLERANCE.
        """
        small_frame = cv2.resize(
            bgr_frame, (0, 0), fx=config.FRAME_RESIZE_SCALE, fy=config.FRAME_RESIZE_SCALE
        )
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small, model=config.DETECTION_MODEL)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        known_encodings, owner_ids = self._flat_encoding_index()

        results = []
        scale_back = 1.0 / config.FRAME_RESIZE_SCALE

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Scale the box back up to original frame size
            orig_box = (
                int(top * scale_back),
                int(right * scale_back),
                int(bottom * scale_back),
                int(left * scale_back),
            )

            student_id = None
            name = None
            confidence = 0.0

            if known_encodings:
                distances = face_recognition.face_distance(known_encodings, face_encoding)
                best_idx = int(np.argmin(distances))
                best_distance = float(distances[best_idx])

                if best_distance <= config.RECOGNITION_TOLERANCE:
                    student_id = owner_ids[best_idx]
                    name = self.students[student_id].name
                    confidence = max(0.0, min(1.0, 1.0 - best_distance))

            results.append((orig_box, student_id, name, confidence))

        return results
