import sqlite3

conn = sqlite3.connect("library.db")
for col in ["isbn TEXT", "publisher TEXT", "year TEXT", "shelf TEXT"]:
    try:
        conn.execute(f"ALTER TABLE books ADD COLUMN {col}")
        print("Added:", col)
    except sqlite3.OperationalError:
        print("Already irukku:", col)
conn.commit()
conn.close()