def insert_data():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    base_lat = 27.7
    base_lon = 85.33

    for i in range(50):

        year = random.randint(1980, 2022)
        age = 2026 - year

        species = random.choice([
            "Sal",
            "Pine",
            "Neem",
            "Oak"
        ])

        health = random.choice([
            "Healthy",
            "Moderate",
            "Damaged"
        ])

        # CO₂ estimation based on species, age, and health

        species_factor = {
            "Neem": 20,
            "Sal": 18,
            "Oak": 25,
            "Pine": 15
        }

        health_factor = {
            "Healthy": 1.0,
            "Moderate": 0.8,
            "Damaged": 0.6
        }

        co2 = round(
            species_factor[species]
            * (1 + age / 50)
            * health_factor[health],
            2
        )

        # Priority assignment

        if age > 30 or health == "Damaged":
            priority = "High"

        elif age > 15 or health == "Moderate":
            priority = "Medium"

        else:
            priority = "Low"

        cur.execute("""
        INSERT INTO trees VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"T{i}",
            species,
            base_lat + random.uniform(-0.03, 0.03),
            base_lon + random.uniform(-0.03, 0.03),
            year,
            health,
            co2,
            priority
        ))

    conn.commit()
    conn.close()