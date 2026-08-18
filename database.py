import sqlite3


def create_database():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        email TEXT UNIQUE,

        password TEXT,

        role TEXT

    )
    """)


    # Students table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        roll_no TEXT UNIQUE,

        department TEXT,

        semester TEXT,

        email TEXT,

        face_registered TEXT DEFAULT 'No'

    )
    """)

    # Attendance Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        student_id INTEGER,

        date TEXT,

        time TEXT,

        status TEXT,

        marked_by TEXT,

        FOREIGN KEY(student_id) REFERENCES students(id)

    )
    """)
    conn.commit()

    conn.close()



def add_sample_users():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    users = [

        ("Arjun",
         "student@gmail.com",
         "1234",
         "student"),


        ("Rahul",
         "teacher@gmail.com",
         "1234",
         "teacher"),


        ("Admin",
         "manager@gmail.com",
         "1234",
         "manager")

    ]


    cursor.executemany(

        """
        INSERT OR IGNORE INTO users
        (name,email,password,role)

        VALUES(?,?,?,?)

        """,

        users

    )


    conn.commit()

    conn.close()



create_database()

add_sample_users()