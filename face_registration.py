import cv2
import os


def register_face(student_name, roll_no):

    folder_name = f"{student_name}_{roll_no}"

    path = os.path.join(
        "faces",
        folder_name
    )


    if not os.path.exists(path):
        os.makedirs(path)


    camera = cv2.VideoCapture(0)


    count = 0


    while True:

        success, frame = camera.read()

        if not success:
            break


        cv2.imshow(
            "Face Registration - Press Q to Exit",
            frame
        )


        if count < 10:

            image_path = os.path.join(
                path,
                f"{count}.jpg"
            )


            cv2.imwrite(
                image_path,
                frame
            )


            count += 1


        key = cv2.waitKey(100)


        if key == ord('q') or count == 10:
            break



    camera.release()

    cv2.destroyAllWindows()


    return True