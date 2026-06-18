import sqlite3
import os
DB_PATH = os.path.join(os.path.dirname(__file__), "shop.db")

def get_connection():
    """
    Returns a database connection.
    check_same_thread=False is needed for FastAPI's async nature.
    """
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row # This lets us access columns by name, not index
    return conn

def init_db():
    """
    creates all tables if they don't exist.
    Called once when the app starts.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Create categories table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Create products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL,
            category_id INTEGER,
            status TEXT DEFAULT 'available',
            image_path TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )

    """)

    # Create admin_users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # insert default categories if they don't exist
    default_categories = ["Fancy Items", "Stationery", "Toys", "Tailoring"]
    for category in default_categories:
        cursor.execute("""
            INSERT OR IGNORE INTO categories (name) VALUES (?)
    """, (category,))
        
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")