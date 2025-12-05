#database.py
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_NAME = "sales_eva.db"

def create_tables():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    # Users table with roles
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT CHECK(role IN ('sales', 'expert', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Opportunities table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            client_name TEXT,
            value REAL,
            status TEXT DEFAULT 'active',
            sales_person TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Feedback/KPI tracking
    cur.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            response TEXT,
            rating INTEGER,
            user_id INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    conn.commit()
    conn.close()

def add_user(username, password, role='sales'):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    hashed = generate_password_hash(password)
    
    try:
        cur.execute("""
            INSERT INTO users (username, password, role) 
            VALUES (?, ?, ?)
        """, (username, hashed, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def validate_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    cur.execute("""
        SELECT id, password, role FROM users WHERE username=?
    """, (username,))
    result = cur.fetchone()
    
    conn.close()
    
    if result and check_password_hash(result[1], password):
        return {"id": result[0], "username": username, "role": result[2]}
    return None

def add_opportunity(title, description, client_name, value, sales_person):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO opportunities (title, description, client_name, value, sales_person)
            VALUES (?, ?, ?, ?, ?)
        """, (title, description, client_name, value, sales_person))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding opportunity: {e}")
        return False
    finally:
        conn.close()

def get_opportunities(limit=50):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM opportunities ORDER BY created_at DESC LIMIT ?", (limit,))
    results = cur.fetchall()
    
    conn.close()
    return results