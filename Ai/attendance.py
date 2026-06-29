import face_recognition
import cv2
import pickle
import pandas as pd
import numpy as np
from datetime import datetime

# Load trained face encodings
with open("encodings.pickle", "rb") as f:
    data = pickle.loads(f.read())

# Load student information
students = pd.read_csv("students.csv")

# Create a dictionary for quick lookup
student_dict = {}

for _, row in students.iterrows():
    student_dict[str(row["IndexNumber"])] = {
        "name": row["FullName"],
        "department": row["Department"],
        "level": row["Level"]
    }

# Start webcam
video = cv2.VideoCapture(0)

# Keeps track of students already marked present
attendance = []

while True:

    ret, frame = video.read()

    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    boxes = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, boxes)

    for encoding, box in zip(encodings, boxes):

        matches = face_recognition.compare_faces(
            data["encodings"],
            encoding,
            tolerance=0.5
        )

        faceDistances = face_recognition.face_distance(
            data["encodings"],
            encoding
        )

        studentID = "Unknown"
        displayName = "Unknown"

        if len(faceDistances) > 0:

            bestMatchIndex = np.argmin(faceDistances)

            if matches[bestMatchIndex]:

                studentID = str(data["names"][bestMatchIndex])

                if studentID in student_dict:

                    studentName = student_dict[studentID]["name"]
                    department = student_dict[studentID]["department"]
                    level = student_dict[studentID]["level"]

                    displayName = f"{studentName} ({studentID})"

                    # Record attendance only once
                    if studentID not in attendance:

                        attendance.append(studentID)

                        now = datetime.now()

                        date = now.strftime("%Y-%m-%d")
                        time = now.strftime("%H:%M:%S")

                        new_record = pd.DataFrame([[
                            studentID,
                            studentName,
                            department,
                            level,
                            date,
                            time,
                            "Present"
                        ]],
                        columns=[
                            "Index Number",
                            "Full Name",
                            "Department",
                            "Level",
                            "Date",
                            "Time",
                            "Status"
                        ])

                        try:
                            old = pd.read_csv("Attendance/Attendance.csv")
                            new_record = pd.concat(
                                [old, new_record],
                                ignore_index=True
                            )
                        except FileNotFoundError:
                            pass

                        new_record.to_csv(
                            "Attendance/Attendance.csv",
                            index=False
                        )

        top, right, bottom, left = box

        # Draw rectangle
        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        # Display Name + Index Number
        cv2.putText(
            frame,
            displayName,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 0, 0),
            2
        )

    cv2.imshow("AI Face Recognition Attendance System", frame)

    # Press ESC to exit
    if cv2.waitKey(1) == 27:
        break

video.release()
cv2.destroyAllWindows()