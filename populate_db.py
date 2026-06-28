import sqlite3

conn = sqlite3.connect('database/store.db')
cursor = conn.cursor()

products = [
    ("MRF Cricket Bat", 3499.00, "bat.jpg"),
    ("Kookaburra Ball", 499.00, "ball.jpg"),
    ("SG Batting Gloves", 899.00, "gloves.jpg"),
    ("SS Cricket Pads", 1499.00, "pads.jpg"),
    ("Helmet", 1299.00, "helmet.jpg")
]

cursor.executemany("INSERT INTO products (name, price, image) VALUES (?, ?, ?)", products)
conn.commit()
conn.close()
print("✅ Sample cricket products added.")
