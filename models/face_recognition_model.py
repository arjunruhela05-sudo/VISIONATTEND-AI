import os
import cv2
import face_recognition


def load_known_faces():

    known_encodings = []
    known_names = []

    faces_folder = "faces"

    if not os.path.exists(faces_folder):
        return known_encodings, known_names

    for student_folder in os.listdir(faces_folder):

        folder_path = os.path.join(faces_folder, student_folder)

        if not os.path.isdir(folder_path):
            continue

        for image_name in os.listdir(folder_path):

            image_path = os.path.join(folder_path, image_name)

            image = face_recognition.load_image_file(image_path)

            encodings = face_recognition.face_encodings(image)

            if len(encodings) > 0:

                known_encodings.append(encodings[0])
                known_names.append(student_folder)

    return known_encodings, known_names