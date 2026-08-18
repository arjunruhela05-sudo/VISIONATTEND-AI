import sqlite3
from datetime import datetime
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("SELECT DISTINCT date FROM attendance")

print(cursor.fetchall())

conn.close()



print(datetime.now().strftime("%d-%m-%Y"))