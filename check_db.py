import sqlite3

conn = sqlite3.connect("database/treetrace.db")

cursor = conn.cursor()

cursor.execute("PRAGMA table_info(trees)")
columns = cursor.fetchall()

print("COLUMNS:")
for col in columns:
    print(col)

print("\nFIRST 5 ROWS:")

cursor.execute("SELECT * FROM trees LIMIT 5")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()