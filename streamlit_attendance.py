import streamlit as st
import cv2
import av
import face_recognition

from streamlit_webrtc import (
    webrtc_streamer,
    VideoProcessorBase,
    RTCConfiguration
)

from models.face_recognition_model import load_known_faces

from student_management import (
    get_student_id,
    attendance_already_marked,
    mark_attendance
)

RTC_CONFIGURATION = RTCConfiguration(
    {
        "iceServers": [
            {
                "urls": [
                    "stun:stun.l.google.com:19302"
                ]
            }
        ]
    }
)

from config import FACE_MATCH_TOLERANCE as CONFIDENCE_THRESHOLD


class FaceRecognitionProcessor(VideoProcessorBase):

    def __init__(self):

        self.known_encodings, self.known_names = load_known_faces()

        self.marked_students = set()

        self.teacher_name = None

        self.last_recognition = {}

    def _identify_face(self, encoding):
        if not self.known_encodings:
            return "Unknown", 0.0

        distances = face_recognition.face_distance(
            self.known_encodings,
            encoding
        )

        best_index = int(distances.argmin())
        best_distance = float(distances[best_index])

        if best_distance <= CONFIDENCE_THRESHOLD:
            confidence = round((1 - best_distance) * 100, 1)
            return self.known_names[best_index], confidence

        return "Unknown", 0.0

    def recv(self, frame):

        img = frame.to_ndarray(
            format="bgr24"
        )

        small_frame = cv2.resize(
            img,
            (0, 0),
            fx=0.25,
            fy=0.25
        )

        rgb_small = cv2.cvtColor(
            small_frame,
            cv2.COLOR_BGR2RGB
        )

        locations = face_recognition.face_locations(
            rgb_small,
            model="hog"
        )

        encodings = face_recognition.face_encodings(
            rgb_small,
            locations
        )

        for location, encoding in zip(
            locations,
            encodings
        ):

            name, confidence = self._identify_face(encoding)

            if name != "Unknown":

                self.last_recognition[name] = confidence

                if name not in self.marked_students:

                    student_id = get_student_id(name)

                    if student_id:

                        if not attendance_already_marked(student_id):

                            if self.teacher_name:

                                mark_attendance(
                                    student_id,
                                    self.teacher_name,
                                    confidence=confidence
                                )

                            self.marked_students.add(name)

            top, right, bottom, left = location

            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            label = name if name == "Unknown" else f"{name} ({confidence}%)"

            cv2.rectangle(
                img,
                (left, top),
                (right, bottom),
                color,
                2
            )

            cv2.putText(
                img,
                label,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        return av.VideoFrame.from_ndarray(
            img,
            format="bgr24"
        )


def run_attendance(teacher_name):

    st.success("AI Attendance module loaded")

    st.caption(f"Session teacher: {teacher_name}")

    st.subheader("Live AI Attendance")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Face recognition with confidence scoring is active.")

    with col2:
        st.info("Students arriving after 9:30 AM are marked as Late.")

    ctx = webrtc_streamer(
        key="vision-attend-camera",
        video_processor_factory=FaceRecognitionProcessor,
        rtc_configuration=RTC_CONFIGURATION,
        media_stream_constraints={
            "video": True,
            "audio": False
        }
    )

    if ctx.video_processor:
        ctx.video_processor.teacher_name = teacher_name

        if ctx.video_processor.marked_students:
            st.success(
                f"Marked today: {', '.join(sorted(ctx.video_processor.marked_students))}"
            )

        if ctx.video_processor.last_recognition:
            with st.expander("Recognition confidence scores"):
                for student, score in ctx.video_processor.last_recognition.items():
                    st.write(f"**{student}**: {score}% confidence")

    st.info(
        """
        AI Attendance System Running

        Camera active — face recognition will automatically mark attendance.
        Green box = recognized, Red box = unknown face.
        """
    )
