import cv2
import face_recognition

from models.face_recognition_model import load_known_faces

from student_management import (
    get_student_id,
    attendance_already_marked,
    mark_attendance
)


def start_attendance(teacher_name):

    known_encodings, known_names = load_known_faces()

    video = cv2.VideoCapture(0)

    marked = set()

    while True:

        success, frame = video.read()

        if not success:
            break


        small_frame = cv2.resize(
            frame,
            (0,0),
            fx=0.25,
            fy=0.25
        )


        rgb_small = cv2.cvtColor(
            small_frame,
            cv2.COLOR_BGR2RGB
        )


        locations = face_recognition.face_locations(
            rgb_small
        )


        encodings = face_recognition.face_encodings(
            rgb_small,
            locations
        )


        for location, encoding in zip(
            locations,
            encodings
        ):


            matches = face_recognition.compare_faces(
                known_encodings,
                encoding,
                tolerance=0.5
            )


            name = "Unknown"


            if True in matches:

                index = matches.index(True)

                name = known_names[index]


                if name not in marked:


                    student_id = get_student_id(name)


                    if student_id:

                        if not attendance_already_marked(student_id):

                            mark_attendance(
                                student_id,
                                teacher_name
                            )


                            marked.add(name)

                            print(
                                name,
                                "Attendance Marked"
                            )


            top,right,bottom,left = location


            top*=4
            right*=4
            bottom*=4
            left*=4


            cv2.rectangle(
                frame,
                (left,top),
                (right,bottom),
                (0,255,0),
                2
            )


            cv2.putText(
                frame,
                name,
                (left,top-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0,255,0),
                2
            )


        cv2.imshow(
            "VisionAttend AI Attendance",
            frame
        )


        if cv2.waitKey(1)&0xff == ord("q"):
            break


    video.release()

    cv2.destroyAllWindows()