
import sqlite3
import hashlib
import secrets
import hmac

from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "history.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                prediction TEXT NOT NULL,
                probability REAL NOT NULL,
                analysis_date TEXT NOT NULL
            )
        """)

        cursor.execute("PRAGMA table_info(analyses)")
        columns = [column["name"] for column in cursor.fetchall()]

        if "user_id" not in columns:
            cursor.execute("""
                ALTER TABLE analyses
                ADD COLUMN user_id INTEGER REFERENCES users(id)
            """)

        connection.commit()


# ==========================================
# PASSWORD SECURITY
# ==========================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    )

    return password_hash.hex(), salt


# ==========================================
# REGISTER
# ==========================================

def create_user(username, email, password):

    initialize_database()

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if "@" not in email or "." not in email:
        return False, "Invalid email address."

    password_hash, salt = hash_password(password)

    try:

        with get_connection() as connection:

            connection.execute("""
                INSERT INTO users (
                    username, email, password_hash, salt, created_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                username,
                email,
                password_hash,
                salt,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            connection.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:

        return False, "Username or email already exists."


# ==========================================
# LOGIN
# ==========================================

def authenticate_user(email, password):

    initialize_database()

    with get_connection() as connection:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email.strip().lower(),)).fetchone()

    if user is None:
        return None

    calculated_hash, _ = hash_password(
        password,
        user["salt"]
    )

    if hmac.compare_digest(
        user["password_hash"],
        calculated_hash
    ):

        return {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "created_at": user["created_at"]
        }

    return None


# ==========================================
# GET USER PROFILE
# ==========================================

def get_user_by_id(user_id):

    initialize_database()

    with get_connection() as connection:

        user = connection.execute("""
            SELECT id, username, email, created_at
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    return dict(user) if user else None


# ==========================================
# CHANGE PASSWORD
# ==========================================

def change_password(user_id, old_password, new_password):

    initialize_database()

    if len(new_password) < 8:
        return False, "New password must contain at least 8 characters."

    with get_connection() as connection:

        user = connection.execute("""
            SELECT password_hash, salt
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        if user is None:
            return False, "User not found."

        old_hash, _ = hash_password(
            old_password,
            user["salt"]
        )

        if not hmac.compare_digest(
            user["password_hash"],
            old_hash
        ):
            return False, "Current password is incorrect."

        new_hash, new_salt = hash_password(new_password)

        connection.execute("""
            UPDATE users
            SET password_hash = ?, salt = ?
            WHERE id = ?
        """, (new_hash, new_salt, user_id))

        connection.commit()

    return True, "Password changed successfully."


# ==========================================
# SAVE ANALYSIS
# ==========================================

def save_analysis(url, prediction, probability, user_id=None):

    initialize_database()

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO analyses (
                url, prediction, probability, analysis_date, user_id
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            url,
            prediction,
            probability,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            user_id
        ))

        connection.commit()


# ==========================================
# GET HISTORY
# ==========================================

def get_all_analyses(user_id=None):

    initialize_database()

    with get_connection() as connection:

        if user_id is None:

            rows = connection.execute("""
                SELECT id, url, prediction, probability, analysis_date
                FROM analyses
                ORDER BY id DESC
            """).fetchall()

        else:

            rows = connection.execute("""
                SELECT id, url, prediction, probability, analysis_date
                FROM analyses
                WHERE user_id = ?
                ORDER BY id DESC
            """, (user_id,)).fetchall()

    import pandas as pd

    return pd.DataFrame(
        [tuple(row) for row in rows],
        columns=[
            "ID",
            "URL",
            "Prediction",
            "Probability (%)",
            "Date"
        ]
    )


# ==========================================
# STATISTICS
# ==========================================

def get_statistics(user_id=None):

    initialize_database()

    with get_connection() as connection:

        if user_id is None:
            where = ""
            params = ()
        else:
            where = "WHERE user_id = ?"
            params = (user_id,)

        total = connection.execute(
            f"SELECT COUNT(*) FROM analyses {where}",
            params
        ).fetchone()[0]

        phishing = connection.execute(
            f"""
            SELECT COUNT(*) FROM analyses
            {where + ' AND' if where else 'WHERE'}
            prediction = 'Phishing Website'
            """,
            params
        ).fetchone()[0]

        legitimate = connection.execute(
            f"""
            SELECT COUNT(*) FROM analyses
            {where + ' AND' if where else 'WHERE'}
            prediction = 'Legitimate Website'
            """,
            params
        ).fetchone()[0]

    return {
        "total": total,
        "phishing": phishing,
        "legitimate": legitimate
    }


# ==========================================
# DELETE ANALYSIS
# ==========================================

def delete_analysis(analysis_id, user_id=None):

    initialize_database()

    with get_connection() as connection:

        if user_id is None:

            connection.execute("""
                DELETE FROM analyses WHERE id = ?
            """, (analysis_id,))

        else:

            connection.execute("""
                DELETE FROM analyses
                WHERE id = ? AND user_id = ?
            """, (analysis_id, user_id))

        connection.commit()


# ==========================================
# CLEAR HISTORY
# ==========================================

def clear_database(user_id=None):

    initialize_database()

    with get_connection() as connection:

        if user_id is None:
            connection.execute("DELETE FROM analyses")

        else:
            connection.execute("""
                DELETE FROM analyses WHERE user_id = ?
            """, (user_id,))

        connection.commit()

