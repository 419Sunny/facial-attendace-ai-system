import face_recognition
import pickle
import os

knownEncodings = []
knownNames = []

dataset = "Dataset"

print("=" * 50)
print("Training Face Recognition Model...")
print("=" * 50)

student_count = 0
image_count = 0

for person in os.listdir(dataset):

    personFolder = os.path.join(dataset, person)

    # Skip anything that isn't a folder
    if not os.path.isdir(personFolder):
        continue

    student_count += 1
    print(f"\nProcessing Student: {person}")

    for imageName in os.listdir(personFolder):

        imagePath = os.path.join(personFolder, imageName)

        print(f"   Reading: {imageName}")

        image = face_recognition.load_image_file(imagePath)

        boxes = face_recognition.face_locations(image)

        # Skip if no face detected
        if len(boxes) == 0:
            print("      No face detected. Skipped.")
            continue

        # Warn if multiple faces found
        if len(boxes) > 1:
            print("      Multiple faces detected. Using the first face.")

        encodings = face_recognition.face_encodings(image, boxes)

        if len(encodings) > 0:
            knownEncodings.append(encodings[0])

            # Save Student ID (folder name)
            knownNames.append(person)

            image_count += 1

print("\nSaving trained model...")

data = {
    "encodings": knownEncodings,
    "names": knownNames
}

with open("encodings.pickle", "wb") as f:
    pickle.dump(data, f)

print("=" * 50)
print("Training Completed Successfully!")
print(f"Students Processed : {student_count}")
print(f"Images Processed   : {image_count}")
print(f"Encodings Saved    : {len(knownEncodings)}")
print("=" * 50)