import sqlite3
from datetime import datetime, timedelta
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'library.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table (Admin and Library Users)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Membership table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS membership (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            membership_number TEXT UNIQUE NOT NULL,
            member_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            membership_duration TEXT NOT NULL,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Transactions table (book issues/returns)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            membership_number TEXT NOT NULL,
            book_title TEXT NOT NULL,
            issue_date TIMESTAMP NOT NULL,
            return_date TIMESTAMP,
            status TEXT DEFAULT 'issued',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (membership_number) REFERENCES membership(membership_number)
        )
    ''')
    
    # Reports table (stores report logs)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_type TEXT NOT NULL,
            report_data TEXT NOT NULL,
            generated_by TEXT NOT NULL,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    
    # Insert default admin user if not exists
    try:
        cursor.execute("SELECT * FROM users WHERE username='admin'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ('admin', 'admin123', 'admin')
            )
            conn.commit()
    except:
        pass
    
    conn.close()

class User:
    @staticmethod
    def create(username, password, role):
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, role)
            )
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    @staticmethod
    def get_by_username(username):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def authenticate(username, password):
        user = User.get_by_username(username)
        if user and user['password'] == password:
            return user
        return None

class Membership:
    @staticmethod
    def create(membership_number, member_name, email, phone, address, duration):
        conn = get_db()
        cursor = conn.cursor()
        start_date = datetime.now()
        if duration == '6 months':
            end_date = start_date + timedelta(days=180)
        elif duration == '1 year':
            end_date = start_date + timedelta(days=365)
        else:  # 2 years
            end_date = start_date + timedelta(days=730)
        
        try:
            cursor.execute('''
                INSERT INTO membership 
                (membership_number, member_name, email, phone, address, membership_duration, start_date, end_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (membership_number, member_name, email, phone, address, duration, start_date, end_date))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    @staticmethod
    def get_by_number(membership_number):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM membership WHERE membership_number = ?", (membership_number,))
        member = cursor.fetchone()
        conn.close()
        return dict(member) if member else None
    
    @staticmethod
    def update(membership_number, member_name, email, phone, address, action='extend'):
        conn = get_db()
        cursor = conn.cursor()
        member = Membership.get_by_number(membership_number)
        
        if not member:
            conn.close()
            return False
        
        if action == 'cancel':
            cursor.execute("UPDATE membership SET status = 'cancelled' WHERE membership_number = ?", 
                          (membership_number,))
        else:  # extend
            old_end_date = datetime.fromisoformat(member['end_date'])
            new_end_date = old_end_date + timedelta(days=180)  # Default 6 months extension
            cursor.execute('''
                UPDATE membership 
                SET member_name = ?, email = ?, phone = ?, address = ?, end_date = ?, status = 'active'
                WHERE membership_number = ?
            ''', (member_name, email, phone, address, new_end_date, membership_number))
        
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM membership ORDER BY created_at DESC")
        members = cursor.fetchall()
        conn.close()
        return [dict(m) for m in members]

class Transaction:
    @staticmethod
    def create(membership_number, book_title):
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO transactions (membership_number, book_title, issue_date, status)
                VALUES (?, ?, ?, 'issued')
            ''', (membership_number, book_title, datetime.now()))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    
    @staticmethod
    def return_book(transaction_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE transactions
            SET status = 'returned', return_date = ?
            WHERE id = ?
        ''', (datetime.now(), transaction_id))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions ORDER BY issue_date DESC")
        trans = cursor.fetchall()
        conn.close()
        return [dict(t) for t in trans]
    
    @staticmethod
    def get_by_membership(membership_number):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions WHERE membership_number = ? ORDER BY issue_date DESC", 
                      (membership_number,))
        trans = cursor.fetchall()
        conn.close()
        return [dict(t) for t in trans]
