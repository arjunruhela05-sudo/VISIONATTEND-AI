from models.face_recognition_model import load_known_faces

encodings, names = load_known_faces()

print("Total Faces Loaded:", len(names))

print(names)