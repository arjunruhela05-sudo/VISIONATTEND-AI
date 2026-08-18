import sqlite3
from datetime import datetime


def add_student(name, roll_no, department, semester, email):

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    # Add to students table
    cursor.execute(
        """
        INSERT INTO students
        (name, roll_no, department, semester, email)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, roll_no, department, semester, email)
    )

    # Automatically create login
    cursor.execute(
        """
        INSERT INTO users
        (name, email, password, role)
        VALUES (?, ?, ?, ?)
        """,
        (
            name,
            email,
            "1234",      # default password
            "student"
        )
    )

    conn.commit()
    conn.close()



def get_students():

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            roll_no,
            department,
            semester,
            email,
            face_registered
        FROM students
    """)

    data = cursor.fetchall()

    conn.close()

    return data



def mark_attendance(student_id, teacher_name, confidence=None):

    from ai_analytics import is_late_arrival

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    now = datetime.now()

    date = now.strftime("%d-%m-%Y")
    time = now.strftime("%H:%M:%S")
    status = "Late" if is_late_arrival(now) else "Present"


    cursor.execute(
        """
        INSERT INTO attendance
        (student_id, date, time, status, marked_by)

        VALUES (?, ?, ?, ?, ?)
        """,
        (
            student_id,
            date,
            time,
            status,
            teacher_name
        )
    )


    conn.commit()
    conn.close()



def get_attendance():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT

        students.roll_no,
        students.name,
        attendance.date,
        attendance.time,
        attendance.status,
        attendance.marked_by


        FROM attendance


        JOIN students


        ON students.id = attendance.student_id

        """
    )


    data = cursor.fetchall()


    conn.close()


    return data




def update_face_status(student_id):

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    cursor.execute(
        """
        UPDATE students

        SET face_registered='Yes'

        WHERE id=?
        """,
        (student_id,)
    )


    conn.commit()

    conn.close()




def attendance_already_marked(student_id):

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    today = datetime.now().strftime("%d-%m-%Y")


    cursor.execute(
        """
        SELECT *

        FROM attendance

        WHERE student_id=?

        AND date=?

        """,
        (
            student_id,
            today
        )
    )


    data = cursor.fetchone()


    conn.close()


    return data is not None




def get_student_id(folder_name):

    roll = folder_name.split("_")[-1]


    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT id

        FROM students

        WHERE roll_no=?

        """,
        (roll,)
    )


    data = cursor.fetchone()


    conn.close()


    if data:

        return data[0]


    return None

def get_total_students():

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_present_today():

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    today = datetime.now().strftime("%d-%m-%Y")

    cursor.execute(
        """
        SELECT COUNT(DISTINCT student_id)
        FROM attendance
        WHERE date=?
        """,
        (today,)
    )

    present = cursor.fetchone()[0]

    conn.close()

    return present


def get_absent_today():

    total = get_total_students()

    present = get_present_today()

    return total - present    