import sqlite3
import bcrypt
from datetime import datetime


class Database:
    """
    This class handles all database operations for the Trading Journal.
    It uses SQLite3 for data storage.
    """

    def __init__(self, db_name):
        """
        Initializes the database connection and creates tables if they don't exist.
        Args:
            db_name (str): The name of the database file.
        """
        try:
            self.conn = sqlite3.connect(db_name, check_same_thread=False)
            self.cursor = self.conn.cursor()
            self.create_tables()
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")

    def create_tables(self):
        """
        Creates the necessary tables for the application if they don't already exist.
        - users: Stores user credentials.
        - capital: Stores the capital amount for each user.
        - trades: Records all trade details.
        - knowledge_base: Stores user notes and image paths.
        """
        try:
            # User table with unique username constraint
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
            """)

            # Capital table linked to a user
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS capital (
                user_id INTEGER PRIMARY KEY,
                total_capital REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """)

            # Trades table linked to a user
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                trade_date TEXT NOT NULL,
                trade_type TEXT NOT NULL,
                symbol TEXT NOT NULL,
                buy_price REAL NOT NULL,
                sell_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                brokerage REAL NOT NULL,
                other_charges REAL,
                net_pl REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """)

            # Knowledge base table
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_base (
                note_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                image_path TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """)

            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error creating tables: {e}")

    # --- User Management ---
    def add_user(self, username, password):
        """
        Adds a new user to the database with a hashed password.
        Args:
            username (str): The username for the new user.
            password (str): The plain-text password for the new user.
        Returns:
            bool: True if user was added successfully, False otherwise.
        """
        try:
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            self.cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                                (username, hashed_password))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:  # This error occurs if username is not unique
            return False
        except sqlite3.Error as e:
            print(f"Error adding user: {e}")
            return False

    def check_user(self, username, password):
        """
        Verifies a user's credentials against the database.
        Args:
            username (str): The username to check.
            password (str): The plain-text password to verify.
        Returns:
            int or None: The user's ID if credentials are correct, otherwise None.
        """
        try:
            self.cursor.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
            user_record = self.cursor.fetchone()
            if user_record:
                user_id, hashed_password = user_record
                if bcrypt.checkpw(password.encode('utf-8'), hashed_password):
                    return user_id
            return None
        except sqlite3.Error as e:
            print(f"Error checking user: {e}")
            return None

    # --- Capital Management ---
    def set_capital(self, user_id, amount):
        """Sets or updates the capital for a given user."""
        try:
            self.cursor.execute("INSERT OR REPLACE INTO capital (user_id, total_capital) VALUES (?, ?)",
                                (user_id, amount))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error setting capital: {e}")
            return False

    def get_capital(self, user_id):
        """Retrieves the capital for a given user."""
        try:
            self.cursor.execute("SELECT total_capital FROM capital WHERE user_id = ?", (user_id,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except sqlite3.Error as e:
            print(f"Error getting capital: {e}")
            return None

    # --- Trade Management ---
    def add_trade(self, trade_data):
        """Adds a new trade record to the database."""
        try:
            self.cursor.execute("""
            INSERT INTO trades (user_id, trade_date, trade_type, symbol, buy_price, sell_price, quantity, brokerage, other_charges, net_pl)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trade_data['user_id'], trade_data['trade_date'], trade_data['trade_type'],
                trade_data['symbol'], trade_data['buy_price'], trade_data['sell_price'],
                trade_data['quantity'], trade_data['brokerage'], trade_data['other_charges'],
                trade_data['net_pl']
            ))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error adding trade: {e}")
            return None

    def update_trade(self, trade_id, trade_data):
        """Updates an existing trade record."""
        try:
            self.cursor.execute("""
            UPDATE trades SET
                trade_date = ?, trade_type = ?, symbol = ?, buy_price = ?, 
                sell_price = ?, quantity = ?, brokerage = ?, other_charges = ?, net_pl = ?
            WHERE trade_id = ?
            """, (
                trade_data['trade_date'], trade_data['trade_type'], trade_data['symbol'],
                trade_data['buy_price'], trade_data['sell_price'], trade_data['quantity'],
                trade_data['brokerage'], trade_data['other_charges'], trade_data['net_pl'],
                trade_id
            ))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating trade: {e}")
            return False

    def get_all_trades(self, user_id):
        """Retrieves all trades for a given user, ordered by date."""
        try:
            self.cursor.execute("SELECT * FROM trades WHERE user_id = ? ORDER BY trade_date DESC", (user_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error getting all trades: {e}")
            return []

    def get_trades_for_month(self, user_id, year, month):
        """Retrieves trades for a specific month to populate the calendar."""
        try:
            # Format month to have a leading zero if needed (e.g., 01, 02, ..., 12)
            month_str = f"{month:02d}"
            date_pattern = f"{year}-{month_str}-%"
            self.cursor.execute(
                "SELECT trade_date, SUM(net_pl) FROM trades WHERE user_id = ? AND trade_date LIKE ? GROUP BY trade_date",
                (user_id, date_pattern))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error getting monthly trades: {e}")
            return []

    def delete_trade(self, trade_id):
        """Deletes a trade from the database."""
        try:
            self.cursor.execute("DELETE FROM trades WHERE trade_id = ?", (trade_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error deleting trade: {e}")
            return False

    # --- Knowledge Base Management ---
    def add_note(self, user_id, title, content, image_path):
        """Adds a new note to the knowledge base."""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute(
                "INSERT INTO knowledge_base (user_id, title, content, image_path, created_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, title, content, image_path, timestamp)
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error adding note: {e}")
            return None

    def get_notes(self, user_id):
        """Retrieves all notes for a user."""
        try:
            self.cursor.execute("SELECT note_id, title FROM knowledge_base WHERE user_id = ? ORDER BY created_at DESC",
                                (user_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error getting notes: {e}")
            return []

    def get_note_details(self, note_id):
        """Retrieves the full details of a single note."""
        try:
            self.cursor.execute("SELECT title, content, image_path FROM knowledge_base WHERE note_id = ?", (note_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Error getting note details: {e}")
            return None

    def update_note(self, note_id, title, content, image_path):
        """Updates an existing note."""
        try:
            self.cursor.execute(
                "UPDATE knowledge_base SET title = ?, content = ?, image_path = ? WHERE note_id = ?",
                (title, content, image_path, note_id)
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating note: {e}")
            return False

    def delete_note(self, note_id):
        """Deletes a note."""
        try:
            self.cursor.execute("DELETE FROM knowledge_base WHERE note_id = ?", (note_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error deleting note: {e}")
            return False

    def __del__(self):
        """Ensures the database connection is closed when the object is destroyed."""
        if hasattr(self, 'conn') and self.conn:
            self.conn.close()
