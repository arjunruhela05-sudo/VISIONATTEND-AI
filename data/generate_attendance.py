import sqlite3
import random
from datetime import datetime, timedelta

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Get all students
cursor.execute("SELECT id FROM students")
students = cursor.fetchall()

subjects = [
    "Python",
    "Java",
    "DBMS",
    "Operating Systems",
    "Machine Learning",
    "Computer Networks",
    "Software Engineering",
    "AI"
]

teachers = [
    "Rahul Sir",
    "Anita Ma'am",
    "Vivek Sir",
    "Karan Sir",
    "Priya Ma'am"
]

rooms = [
    "A101",
    "A102",
    "B201",
    "Lab-1",
    "Lab-2"
]

today = datetime.today()

days = 180      # Start with 180 days for testing

count = 0

for student in students:

    student_id = student[0]

    for i in range(days):

        date = today - timedelta(days=i)

        # Skip Sundays
        if date.weekday() == 6:
            continue

        status = random.choices(
            ["Present", "Absent", "Late"],
            weights=[88, 8, 4]
        )[0]

        time = (
            f"{random.randint(8,9):02d}:"
            f"{random.randint(0,59):02d}"
        )

        subject = random.choice(subjects)
        room = random.choice(rooms)

        teacher = random.choice(teachers)

        remarks = ""

        cursor.execute("""
        INSERT INTO attendance(
            student_id,
            date,
            time,
            status,
            marked_by,
            subject,
            room,
            remarks
        )

        VALUES(?,?,?,?,?,?,?,?)
        """,(
            student_id,
            date.strftime("%Y-%m-%d"),
            time,
            status,
            teacher,
            subject,
            room,
            remarks
        ))

        count += 1

conn.commit()
conn.close()

print(f"✅ {count} attendance records generated.")