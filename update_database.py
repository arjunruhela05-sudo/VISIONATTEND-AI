import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

queries = [
    "ALTER TABLE students ADD COLUMN phone TEXT;",
    "ALTER TABLE students ADD COLUMN section TEXT;",
    "ALTER TABLE students ADD COLUMN gender TEXT;",
    "ALTER TABLE students ADD COLUMN guardian_name TEXT;",
    "ALTER TABLE students ADD COLUMN guardian_phone TEXT;",
    "ALTER TABLE students ADD COLUMN admission_year INTEGER;",
    "ALTER TABLE students ADD COLUMN photo_path TEXT;"
]

for query in queries:
    try:
        cursor.execute(query)
        print(f"Executed: {query}")
    except Exception as e:
        print(f"Skipped: {e}")

try:
    cursor.execute("ALTER TABLE students ADD COLUMN date_of_birth TEXT;")
    print("Added date_of_birth column")
except Exception as e:
    print(e)

try:
    cursor.execute("ALTER TABLE attendance ADD COLUMN subject TEXT;")
    cursor.execute("ALTER TABLE attendance ADD COLUMN room TEXT;")
    cursor.execute("ALTER TABLE attendance ADD COLUMN remarks TEXT;")
    print("added")
except Exception as e:
    print(e)    
conn.commit()
conn.close()

print("Database updated successfully!")