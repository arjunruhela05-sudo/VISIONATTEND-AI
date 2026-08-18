import sqlite3
import random
from faker import Faker

fake = Faker("en_IN")

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

departments = [
    "CSE",
    "AI & ML",
    "IT",
    "ECE",
    "EEE",
    "Mechanical",
    "Civil",
    "Data Science",
    "Cyber Security",
    "MBA"
]

sections = ["A", "B", "C", "D"]

genders = ["Male", "Female"]

admission_years = [2022, 2023, 2024, 2025]


def generate_roll(department, year, number):
    short = department.replace(" ", "").replace("&", "")[:3].upper()
    return f"{short}{year}{number:04d}"


student_count = 1000

for i in range(student_count):

    department = random.choice(departments)
    semester = random.randint(1, 8)
    section = random.choice(sections)
    gender = random.choice(genders)
    year = random.choice(admission_years)

    name = fake.name_male() if gender == "Male" else fake.name_female()

    roll = generate_roll(department, year, i + 1)

    email = roll.lower() + "@college.edu"

    phone = fake.msisdn()[:10]

    guardian = fake.name()

    guardian_phone = fake.msisdn()[:10]

    dob = fake.date_of_birth(
        minimum_age=17,
        maximum_age=24
    ).strftime("%Y-%m-%d")

    face = random.choices(
        ["Yes", "No"],
        weights=[80, 20]
    )[0]

    cursor.execute("""
    INSERT INTO students(
        name,
        roll_no,
        department,
        semester,
        email,
        face_registered,
        phone,
        section,
        gender,
        guardian_name,
        guardian_phone,
        admission_year,
        photo_path,
        date_of_birth
    )
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """,
    (
        name,
        roll,
        department,
        str(semester),
        email,
        face,
        phone,
        section,
        gender,
        guardian,
        guardian_phone,
        year,
        "",
        dob
    ))

conn.commit()
conn.close()

print("✅ 1000 students generated successfully.")