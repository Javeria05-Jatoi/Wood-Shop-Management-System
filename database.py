import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "shop.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Admin table
    cursor.execute('''CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        password TEXT NOT NULL
    )''')

    # Stock table
    cursor.execute('''CREATE TABLE IF NOT EXISTS stock (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT,
        quantity REAL NOT NULL,
        unit TEXT NOT NULL,
        purchase_price REAL,
        sale_price REAL,
        added_date TEXT
    )''')

    # Sales table
    cursor.execute('''CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        stock_id INTEGER,
        item_name TEXT,
        quantity_sold REAL,
        unit TEXT,
        sale_price REAL,
        total_amount REAL,
        customer_name TEXT,
        sale_date TEXT,
        FOREIGN KEY(stock_id) REFERENCES stock(id)
    )''')

    # Default admin
    cursor.execute("SELECT * FROM admin WHERE id=1")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO admin VALUES (1, 'admin', '1234')")

    conn.commit()
    conn.close()
    print("✅ Database ready!")

if __name__ == "__main__":
    initialize_db()