import sqlite3


def login(email,password,role):

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()


    cursor.execute(
        """
            SELECT *
            FROM users  
            WHERE email=?
            AND password=?
            AND role=?
            """,
            (email,password,role)
        )


    user = cursor.fetchone()


    conn.close()


    return user