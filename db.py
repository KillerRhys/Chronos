import sqlite3
import os
from datetime import datetime as dt, timedelta

db_path = "data/Chronos.db"
os.makedirs(os.path.dirname(db_path), exist_ok=True)


# Connect db function.
def connect_db():
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    return connection, cursor


# Function to close db cleanly.
def close_db(connection):
    connection.close()


# Function to create all needed tables.
def create_tables(connection, cursor):
    create_users(connection, cursor)
    create_timecard(connection, cursor)


# Creates users table and places admin in system PLEASE change admin pin!!
def create_users(connection, cursor):
    # Table for user ID / PIN.
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        pin TEXT NOT NULL CHECK (length(pin) = 4),
        last_login TEXT,
        current_card_id INTEGER
    )''')
    connection.commit()
    admin_data = {
        "name": "Admin",
        "pin": "7777"
    }
    add_user(connection, cursor, admin_data)


# Adds user to system.
def add_user(connection, cursor, data):
    try:
        cursor.execute("""
        INSERT INTO users (
        "name",
        "pin"
        )
        VALUES (?, ?)
        """,
                       (
                           data["name"],
                           data['pin']
                       ),
                       )
        connection.commit()

    except sqlite3.IntegrityError as err:
        return f"Failed to create user: {err}"


# Fetches users current timecard if available.
def get_open_card(cursor, user_id):
    cursor.execute(
        """
        SELECT current_card_id
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    )
    user_row = cursor.fetchone()

    if not user_row or user_row[0] is None:
        return None

    current_card_id = user_row[0]

    cursor.execute(
        """
        SELECT id, punch_in, meal_out, meal_in, punch_out
        FROM timecards
        WHERE id = ?
        """,
        (current_card_id,)
    )
    return cursor.fetchone()


# Fetches last punch info.
def get_last_punch_info(cursor, user_id):
    cursor.execute(
        """
        SELECT id, punch_in, punch_out, meal_out, meal_in
        FROM timecards
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id,)
    )
    row = cursor.fetchone()

    if not row:
        return None, None, None

    card_id, punch_in, punch_out, meal_out, meal_in = row

    punches = []
    if punch_in:
        punches.append(("punch_in", punch_in))
    if meal_out:
        punches.append(("meal_out", meal_out))
    if meal_in:
        punches.append(("meal_in", meal_in))
    if punch_out:
        punches.append(("punch_out", punch_out))

    if not punches:
        return card_id, None, None

    last_field, last_timestamp = max(
        punches,
        key=lambda item: dt.fromisoformat(item[1])
    )

    return card_id, last_field, last_timestamp


# Validates if last punch can be undone.
def can_undo_last_punch(last_punch_dt_str):
    if not last_punch_dt_str:
        return False

    try:
        last_punch_dt = dt.fromisoformat(last_punch_dt_str)
        now = dt.now()
        return abs((now - last_punch_dt).total_seconds()) <= 180
    except ValueError:
        return False


# Function to undo last punch.
def undo_last_punch(connection, cursor, user_id):
    card_id, last_field, last_timestamp = get_last_punch_info(cursor, user_id)

    if not card_id or not last_field or not last_timestamp:
        return False, "No punch history found."

    if not can_undo_last_punch(last_timestamp):
        return False, "Undo period (180s) has expired."

    try:
        if last_field == "punch_out":
            cursor.execute(
                "UPDATE timecards SET punch_out = NULL WHERE id = ?",
                (card_id,)
            )
            cursor.execute(
                "UPDATE users SET current_card_id = ? WHERE id = ?",
                (card_id, user_id)
            )
            msg = "Clock Out undone. Shift re-opened."
            recalculate_timecard_review_state(connection, cursor, card_id)

        elif last_field == "meal_in":
            cursor.execute(
                "UPDATE timecards SET meal_in = NULL WHERE id = ?",
                (card_id,)
            )
            msg = "Meal In undone."
            recalculate_timecard_review_state(connection, cursor, card_id)

        elif last_field == "meal_out":
            cursor.execute(
                "UPDATE timecards SET meal_out = NULL WHERE id = ?",
                (card_id,)
            )
            msg = "Meal Out undone."
            recalculate_timecard_review_state(connection, cursor, card_id)

        elif last_field == "punch_in":
            cursor.execute(
                "DELETE FROM timecards WHERE id = ?",
                (card_id,)
            )
            cursor.execute(
                "UPDATE users SET current_card_id = NULL WHERE id = ?",
                (user_id,)
            )
            msg = "Clock In undone. Timecard deleted."

        else:
            return False, "Could not determine which punch to undo."

        connection.commit()
        return True, msg

    except Exception as exc:
        connection.rollback()
        return False, f"Error during undo: {exc}"


# Validates meal out.
def validate_meal_out_structure(card_row):
    if not card_row:
        return False, "No open Shift."

    _, punch_in, meal_out, meal_in, punch_out = card_row

    if not punch_in:
        return False, "Cannot meal out before clocking in"

    if meal_out:
        return False, "Meal out already recorded."

    return True, "Meal Out allowed."


# Validates meal in.
def validate_meal_in_structure(card_row):
    if not card_row:
        return False, "No open shift."

    _, punch_in, meal_out, meal_in, punch_out = card_row

    if not meal_out:
        return False, "Cannot meal in before meal out."

    if meal_in:
        return False, "Meal in already recorded."

    return True, "Meal In allowed."


# Small helper to flag timecard for review if compliance rules are broken or punches off.
def flag_timecard_review(connection, cursor, card_id, reason):
    cursor.execute(
        "SELECT violation_reason FROM timecards WHERE id = ?",
        (card_id,)
    )
    row = cursor.fetchone()
    existing = row[0] if row and row[0] else ""

    if existing:
        if reason not in existing.split(", "):
            updated_reason = f"{existing}, {reason}"
        else:
            updated_reason = existing
    else:
        updated_reason = reason

    cursor.execute(
        """
        UPDATE timecards
        SET is_compliant = 0,
            needs_review = 1,
            violation_reason = ?
        WHERE id = ?
        """,
        (updated_reason, card_id)
    )
    connection.commit()


# Removes flag state if punch was undone by employee.
def recalculate_timecard_review_state(connection, cursor, card_id):
    cursor.execute(
        """
        SELECT punch_in, meal_out, meal_in, punch_out
        FROM timecards
        WHERE id = ?
        """,
        (card_id,)
    )
    row = cursor.fetchone()

    if not row:
        return

    punch_in, meal_out, meal_in, punch_out = row
    violations = []

    # Check meal_out timing
    if punch_in and meal_out:
        punch_in_dt = dt.fromisoformat(punch_in)
        meal_out_dt = dt.fromisoformat(meal_out)
        elapsed_to_meal = meal_out_dt - punch_in_dt

        if elapsed_to_meal < timedelta(hours=2):
            violations.append("meal_out_too_early")
        elif elapsed_to_meal > timedelta(hours=6):
            violations.append("meal_out_too_late")

    # Check meal_in timing
    if meal_out and meal_in:
        meal_out_dt = dt.fromisoformat(meal_out)
        meal_in_dt = dt.fromisoformat(meal_in)
        meal_length = meal_in_dt - meal_out_dt

        if meal_length < timedelta(minutes=30):
            violations.append("meal_in_too_early")

    if violations:
        cursor.execute(
            """
            UPDATE timecards
            SET is_compliant = 0,
                needs_review = 1,
                violation_reason = ?
            WHERE id = ?
            """,
            (", ".join(violations), card_id)
        )
    else:
        cursor.execute(
            """
            UPDATE timecards
            SET is_compliant = 1,
                needs_review = 0,
                violation_reason = NULL
            WHERE id = ?
            """,
            (card_id,)
        )

    connection.commit()


# Fetches user's timecards for the week.
def fetch_week_cards(cursor, user_id):
    today = dt.now().date()
    week_start = today - timedelta(days=today.weekday())   # Monday
    week_end = week_start + timedelta(days=7)              # next Monday

    query = """
        SELECT id, punch_in, meal_out, meal_in, punch_out,
               is_compliant, needs_review, violation_reason
        FROM timecards
        WHERE user_id = ?
          AND date(punch_in) >= ?
          AND date(punch_in) < ?
        ORDER BY punch_in DESC
    """
    cursor.execute(query, (user_id, str(week_start), str(week_end)))
    return cursor.fetchall()


# Calculate hours on timecard.
def calc_card_hours(card):
    punch_in = card[1]
    meal_out = card[2]
    meal_in = card[3]
    punch_out = card[4]

    if not punch_in or not punch_out:
        return 0.0

    start = dt.fromisoformat(punch_in)
    end = dt.fromisoformat(punch_out)

    total_time = end - start

    if meal_out and meal_in:
        meal_start = dt.fromisoformat(meal_out)
        meal_end = dt.fromisoformat(meal_in)
        total_time -= (meal_end - meal_start)

    return total_time.total_seconds() / 3600


# Daily Hours
def get_week_summary(cursor, user_id):
    rows = fetch_week_cards(cursor, user_id)

    summary = {
        "Monday": 0.0,
        "Tuesday": 0.0,
        "Wednesday": 0.0,
        "Thursday": 0.0,
        "Friday": 0.0,
        "Saturday": 0.0,
        "Sunday": 0.0,
        "total": 0.0,
        "ot": 0.0,
    }

    for row in rows:
        punch_in = row[1]
        if not punch_in:
            continue

        day_name = dt.fromisoformat(punch_in).strftime("%A")
        hours = calc_card_hours(row)

        summary[day_name] += hours
        summary["total"] += hours

    # Example OT rule: anything over 40 hours in the week
    if summary["total"] > 40:
        summary["ot"] = summary["total"] - 40

    # Optional rounding for display
    for key in summary:
        summary[key] = round(summary[key], 2)

    return summary


# Fetches the next punch type for smart button.
def get_next_punch_type(cursor, user_id):
    card_id, last_field, last_timestamp = get_last_punch_info(cursor, user_id)

    if last_timestamp and can_undo_last_punch(last_timestamp):
        return "Undo Last Punch"

    card_row = get_open_card(cursor, user_id)

    if not card_row:
        return "Clock In"

    _, punch_in, meal_out, meal_in, punch_out = card_row

    if not meal_out:
        return "Meal Out"

    if meal_out and not meal_in:
        return "Meal In"

    if not punch_out:
        return "Clock Out"

    return "Clock In"


# Executes punch after checks / flags
def execute_punch(connection, cursor, user_id, punch_label):
    if punch_label == "Undo Last Punch":
        return undo_last_punch(connection, cursor, user_id)
    timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")

    if punch_label == "Clock In":
        cursor.execute(
            "SELECT current_card_id FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()

        if row and row[0] is not None:
            return False, "User already clocked in."

        cursor.execute(
            "INSERT INTO timecards (user_id, punch_in) VALUES (?, ?)",
            (user_id, timestamp)
        )

        new_card_id = cursor.lastrowid

        cursor.execute(
            "UPDATE users SET current_card_id = ? WHERE id = ?",
            (new_card_id, user_id)
        )

        connection.commit()
        return True, "Clock In saved."

    card_row = get_open_card(cursor, user_id)
    if not card_row:
        return False, "No open shift found."

    current_card_id = card_row[0]

    if punch_label == "Meal Out":
        allowed, message = validate_meal_out_structure(card_row)
        if not allowed:
            return False, message

        cursor.execute(
            "UPDATE timecards SET meal_out = ? WHERE id = ?",
            (timestamp, current_card_id)
        )

        punch_in_dt = dt.fromisoformat(card_row[1])
        now_dt = dt.now()
        elapsed = now_dt - punch_in_dt

        if elapsed < timedelta(hours=2):
            flag_timecard_review(connection, cursor, current_card_id, "meal_out_too_early")
            connection.commit()
            return True, "Meal Out saved and flagged for review."

        if elapsed > timedelta(hours=6):
            flag_timecard_review(connection, cursor, current_card_id, "meal_out_too_late")
            connection.commit()
            return True, "Meal Out saved and flagged for review."

        connection.commit()
        return True, "Meal Out saved."

    if punch_label == "Meal In":
        allowed, message = validate_meal_in_structure(card_row)
        if not allowed:
            return False, message

        cursor.execute(
            "UPDATE timecards SET meal_in = ? WHERE id = ?",
            (timestamp, current_card_id)
        )

        meal_out_dt = dt.fromisoformat(card_row[2])
        now_dt = dt.now()
        elapsed = now_dt - meal_out_dt

        if elapsed < timedelta(minutes=30):
            flag_timecard_review(connection, cursor, current_card_id, "meal_in_too_early")
            connection.commit()
            return True, "Meal In saved and flagged for review."

        connection.commit()
        return True, "Meal In saved."

    if punch_label == "Clock Out":
        cursor.execute(
            "UPDATE timecards SET punch_out = ? WHERE id = ?",
            (timestamp, current_card_id)
        )

        cursor.execute(
            "UPDATE users SET current_card_id = NULL WHERE id = ?",
            (user_id,)
        )

        connection.commit()
        return True, "Clock Out saved."

    return False, "Unknown punch type."


# Validates user against database.
def validate_user(cursor, login_data):
    query = "SELECT id, name, pin FROM users WHERE id = ? AND pin = ?"

    cursor.execute(query, (login_data["id"], login_data['pin']))

    result = cursor.fetchone()
    if result:
        return True, f"Welcome User!", result

    else:
        return False, "Invalid ID or Password!", result


# Writes users last login into chronos.
def update_last_login(connection, cursor, user_id):
    timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "UPDATE users SET last_login = ? WHERE id = ?",
        (timestamp, user_id)
    )
    connection.commit()


# Creates timecards table.
def create_timecard(connection, cursor):
    # Removed the comma after is_OT BOOL
    cursor.execute('''CREATE TABLE IF NOT EXISTS timecards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        punch_in TEXT,
        punch_out TEXT,
        meal_out TEXT,
        meal_in TEXT,
        is_compliant INTEGER DEFAULT 1,
        needs_review INTEGER DEFAULT 0,
        review_notes TEXT,
        violation_reason TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    connection.commit()


# Development tests, Do not use left for reference.
def test():
    connection, cursor = connect_db()
    create_tables(connection, cursor)


if __name__ == "__main__":
    test()
