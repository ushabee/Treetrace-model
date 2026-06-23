import sqlite3
import random

DB = "database/treetrace.db"

def create_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS trees (
        tree_id TEXT,
        species TEXT,
        latitude REAL,
        longitude REAL,
        planting_year INTEGER,
        health_status TEXT,
        co2 REAL,
        priority TEXT
    )
    """)

    conn.commit()
    conn.close()


def insert_data():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    base_lat = 27.7
    base_lon = 85.33

    for i in range(50):
        year = random.randint(1980, 2022)
        age = 2026 - year

        health = random.choice(["Healthy", "Moderate", "Damaged"])

        co2 = age * 0.5

        if age > 30 or health == "Damaged":
            priority = "High"
        elif age > 15:
            priority = "Medium"
        else:
            priority = "Low"

        cur.execute("""
        INSERT INTO trees VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"T{i}",
            random.choice(["Sal", "Pine", "Neem", "Oak"]),
            base_lat + random.uniform(-0.03, 0.03),
            base_lon + random.uniform(-0.03, 0.03),
            year,
            health,
            co2,
            priority
        ))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_db()
    insert_data()
    print("Database ready")