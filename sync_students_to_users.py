import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Get all students
cursor.execute("""
SELECT name, email
FROM students
""")

students = cursor.fetchall()

added = 0

for name, email in students:

    # Check if user already exists
    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    if cursor.fetchone() is None:

        cursor.execute(
            """
            INSERT INTO users
            (name, email, password, role)

            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email,
                "1234",
                "student"
            )
        )

        added += 1

conn.commit()
conn.close()

print(f"✅ {added} student login account(s) created successfully.")