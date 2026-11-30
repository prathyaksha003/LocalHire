
import app

categories = [
    ("cooking", "Cooking & Food"),
    ("cleaning", "Cleaning & Household"),
    ("laundry", "Washing & Laundry"),
    ("moving", "Moving & Shifting"),
    ("electrical", "Electrical Services"),
    ("plumbing", "Plumbing Services"),
    ("appliance", "Appliance Repair"),
    ("gardening", "Gardening & Outdoor Services"),
    ("errands", "Errands & Assistance"),
    ("carpentry", "Carpentry & Furniture"),
    ("painting", "Painting & Home Maintenance"),
    ("beauty", "Beauty & Personal Care"),
    ("mehendi", "Mehendi Services"),
    ("pet", "Pet Care"),
    ("vehicle", "Vehicle Cleaning"),
    ("family", "Child & Family Care"),
    ("event", "Event Assistance"),
    ("pest", "Pest Control")
]

connection = app.get_db_connection()

connection.execute("""
    CREATE TABLE IF NOT EXISTS worker_services (
        assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id INTEGER NOT NULL,
        category_key TEXT NOT NULL,
        category_name TEXT NOT NULL,
        FOREIGN KEY (worker_id) REFERENCES users(user_id),
        UNIQUE (worker_id, category_key)
    )
""")

workers = connection.execute("""
    SELECT user_id, email
    FROM users
    WHERE role = 'worker'
      AND email LIKE 'worker%@localhire.test'
    ORDER BY user_id
""").fetchall()

if len(workers) != 30:
    print("Expected 30 demo workers, but found:", len(workers))
else:
    for index, worker in enumerate(workers):
        category_key, category_name = categories[index % len(categories)]

        connection.execute("""
            INSERT OR IGNORE INTO worker_services
            (worker_id, category_key, category_name)
            VALUES (?, ?, ?)
        """, (
            worker["user_id"],
            category_key,
            category_name
        ))

    connection.commit()
    print("Worker service assignments created successfully!")

connection.close()
