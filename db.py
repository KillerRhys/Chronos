import sqlite3
import os
from datetime import datetime as dt

db_path = "data/Chronos.db"
os.makedirs(os.path.dirname(db_path), exist_ok=True)


def connect_db():
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    return connection, cursor


def close_db(connection):
    connection.close()


def create_tables(connection, cursor):
    create_users(connection, cursor)
    create_timecard(connection, cursor)


def create_users(connection, cursor):
    # Table for user ID / PIN.
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        pin TEXT NOT NULL CHECK (length(pin) = 4),
        last_login TEXT
    )''')
    connection.commit()
    admin_data = {
        "name": "Admin",
        "pin": "7777"
    }
    add_user(connection, cursor, admin_data)


def add_user(connection, cursor, data):
    try:
        cursor.execute("""
        INSERT INTO users (
        "name",
        "pin"
        )
        VALUES (?, ?)
        """,
        (data["name"],
         data['pin']
        ),
    )
        connection.commit()

    except sqlite3.IntegrityError as err:
        return f"Failed to create user: {err}"


def get_next_punch_type(cursor, user_id):
    """Determines the next logical action for the user today."""
    date_today = dt.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT punch_in, meal_out, meal_in, punch_out 
        FROM timecards 
        WHERE user_id = ? AND date = ?
    """, (user_id, date_today))
    row = cursor.fetchone()

    if not row:
        return "Clock In"

    # Check for missing lunch-in (6 hour threshold)
    punch_in, meal_out, meal_in, punch_out = row
    if meal_out and not meal_in:
        mo_time = dt.strptime(meal_out, "%H:%M:%S")
        now_time = dt.now().replace(year=1900, month=1, day=1)  # Normalize for time compare
        if (now_time - mo_time).total_seconds() > 21600:  # 6 hours
            return "Clock Out"  # Skip to Clock Out if they vanished at lunch
        return "Meal In"

    if not meal_out: return "Meal Out"
    if not punch_out: return "Clock Out"

    return "Shift Done"


def execute_punch(connection, cursor, user_id, punch_label):
    """Inserts or Updates the timecard based on the button label."""
    now_time = dt.now().strftime("%H:%M:%S")
    date_today = dt.now().strftime("%Y-%m-%d")

    column_map = {
        "Clock In": "punch_in",
        "Meal Out": "meal_out",
        "Meal In": "meal_in",
        "Clock Out": "punch_out"
    }

    col = column_map.get(punch_label)
    if not col: return

    if punch_label == "Clock In":
        cursor.execute("INSERT INTO timecards (user_id, date, punch_in) VALUES (?, ?, ?)",
                       (user_id, date_today, now_time))
    else:
        # Update the existing row for today
        query = f"UPDATE timecards SET {col} = ? WHERE user_id = ? AND date = ?"
        cursor.execute(query, (now_time, user_id, date_today))

    connection.commit()


def validate_user(cursor, login_data):
    query = "SELECT id, name, pin FROM users WHERE id = ? AND pin = ?"

    cursor.execute(query, (login_data["id"], login_data['pin']))

    result = cursor.fetchone()
    if result:
        return True, f"Welcome User!", result

    else:
        return False, "Invalid ID or Password!", result


def update_last_login(connection, cursor, user_id):
    timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "UPDATE users SET last_login = ? WHERE id = ?",
        (timestamp, user_id)
    )
    connection.commit()


def create_timecard(connection, cursor):
    # Removed the comma after is_OT BOOL
    cursor.execute('''CREATE TABLE IF NOT EXISTS timecards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        punch_in TEXT,
        punch_out TEXT,
        meal_out TEXT,
        meal_in TEXT,
        is_OT BOOL,
        FOREIGN KEY(user_id) REFERENCES users(id),
        UNIQUE(user_id, date)
    )''')
    connection.commit()


def test():
    connection, cursor = connect_db()
    create_tables(connection, cursor)


if __name__ == "__main__":
    test()
