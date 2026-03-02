import sqlite3
import os
from Databases.hashing import hash_password

DB_PATH = "Databases/ezfoodz.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs("Databases", exist_ok=True)
    os.makedirs("uploads", exist_ok=True)
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        description TEXT DEFAULT '',
        cuisine_type TEXT DEFAULT '',
        address TEXT DEFAULT '',
        phone TEXT DEFAULT '',
        image_path TEXT DEFAULT '',
        password TEXT NOT NULL,
        is_open INTEGER DEFAULT 1,
        rating REAL DEFAULT 4.0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS menu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        category TEXT DEFAULT 'veg',
        cuisine TEXT DEFAULT '',
        price REAL NOT NULL,
        is_available INTEGER DEFAULT 1,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        firebase_uid TEXT UNIQUE,
        email TEXT NOT NULL UNIQUE,
        username TEXT DEFAULT '',
        password TEXT DEFAULT '',
        address TEXT DEFAULT '',
        auth_provider TEXT DEFAULT 'email',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        restaurant_id INTEGER NOT NULL,
        secret_code TEXT NOT NULL,
        status TEXT DEFAULT 'preparing',
        total REAL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        item_id INTEGER NOT NULL,
        item_name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS restaurant_sessions (
        token TEXT PRIMARY KEY,
        restaurant_id INTEGER NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
    );

    CREATE TABLE IF NOT EXISTS user_sessions (
        token TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    """)

    # Seed restaurants if empty
    c.execute("SELECT COUNT(*) FROM restaurants")
    if c.fetchone()[0] == 0:
        seed = [
            ("Rishabs FoodCourt", "rfcssn@ssncanteen.in", "The best food court on campus", "Multi-Cuisine", "Main Block, Ground Floor", "9876543210", hash_password("rfcssn@ezfoodz"), 4.2),
            ("Main Canteen", "mcssn@ssncanteen.in", "The main campus canteen with a wide variety of meals", "Indian", "Main Block, First Floor", "9876543211", hash_password("mcssn@ezfoodz"), 4.5),
            ("Ashwins FoodCourt", "afcssn@ssncanteen.in", "Delicious food and snacks", "South Indian", "South Block, Ground Floor", "9876543212", hash_password("afcssn@ezfoodz"), 4.0),
            ("Snow Cube", "scssn@ssncanteen.in", "Cool drinks, shakes and frozen treats", "Beverages", "Near Library", "9876543213", hash_password("scssn@ezfoodz"), 4.6),
        ]
        c.executemany(
            "INSERT INTO restaurants (name, email, description, cuisine_type, address, phone, password, rating) VALUES (?,?,?,?,?,?,?,?)",
            seed
        )

        # Seed menu items
        items = [
            # Main Canteen (id=1)
            (1, "Chicken Biryani", "non-veg", "Indian", 120),
            (1, "Veg Biryani", "veg", "Indian", 90),
            (1, "Chicken Fried Rice", "non-veg", "Chinese", 100),
            (1, "Paneer Butter Masala", "veg", "Indian", 110),
            (1, "Chapati (2 pcs)", "veg", "Indian", 30),
            (1, "Notebook", "stationary", "", 40),
            # South Mess (id=2)
            (2, "Masala Dosa", "veg", "South Indian", 50),
            (2, "Idli (3 pcs)", "veg", "South Indian", 30),
            (2, "Chicken Samosa", "non-veg", "South Indian", 25),
            (2, "Filter Coffee", "veg", "Beverages", 20),
            (2, "Vada (2 pcs)", "veg", "South Indian", 25),
            # Night Canteen (id=3)
            (3, "Maggi", "veg", "Quick Bites", 30),
            (3, "Egg Maggi", "non-veg", "Quick Bites", 40),
            (3, "Bread Omelette", "non-veg", "Quick Bites", 35),
            (3, "Tea", "veg", "Beverages", 10),
            (3, "Pen", "stationary", "", 10),
            # Juice Corner (id=4)
            (4, "Mango Juice", "veg", "Beverages", 40),
            (4, "Watermelon Juice", "veg", "Beverages", 35),
            (4, "Banana Shake", "veg", "Beverages", 50),
            (4, "Peanut Butter Sandwich", "veg", "Quick Bites", 45),
        ]
        c.executemany(
            "INSERT INTO menu_items (restaurant_id, name, category, cuisine, price) VALUES (?,?,?,?,?)",
            items
        )

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")

if __name__ == "__main__":
    init_db()
