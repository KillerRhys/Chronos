""" Chronos
    Coded by TechGYQ
    www.mythosworks.com
    OC:2026.04.13-1800 """


# Imports.
import sys
import ctypes
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from ui import layout
import db


# Windows taskbar identity & App version
APP_ID = "mythosworks.chronos.timeclock.1.0"
ver = 1.0


def main():
    connection, cursor = db.connect_db()
    try:
        if sys.platform == "win32":
            # Tell Windows this is its own app, not just "python.exe"
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)

        # Build icon path relative to this file
        base_dir = Path(__file__).resolve().parent
        icon_path = base_dir / "ui" / "app_icon.png"

        app = QApplication(sys.argv)
        app.setWindowIcon(QIcon(str(icon_path)))

        # Ensure tables are created before starting
        db.create_tables(connection, cursor)

        window = layout.MainWindow(ver)
        window.setWindowIcon(QIcon(str(icon_path)))

        current_uid = None

        def refresh_button():
            nonlocal current_uid
            next_action = db.get_next_punch_type(cursor, current_uid)
            window.clock_page.smart_button.setText(next_action)
            window.clock_page.smart_button.setEnabled(next_action != "Shift Done")

        def handle_punch_logic():
            nonlocal current_uid
            action = window.clock_page.smart_button.text()
            db.execute_punch(connection, cursor, current_uid, action)
            refresh_button()

        def handle_login_logic():
            nonlocal current_uid
            uid = window.login_page.user_id.text()
            pin = window.login_page.pin.text()

            # Guard against empty fields
            if not uid or not pin:
                window.login_page.status_label.setText("Enter ID and PIN")
                return

            success, message, result = db.validate_user(cursor, {"id": uid, "pin": pin})

            if success:
                current_uid = result[0]
                window.login_page.user_id.clear()
                window.login_page.pin.clear()
                db.update_last_login(connection, cursor, current_uid)
                window.go_to_clock()
                window.clock_page.user_label.setText(f"Welcome, {result[1]}")
                refresh_button()
            else:
                # 1. Update the status message & Clear labels
                window.login_page.user_id.clear()
                window.login_page.pin.clear()
                window.login_page.status_label.setText("Invalid ID / Pin")
                window.login_page.status_label.setStyleSheet("color: red;")

                # 3. Focus back on ID for a quick retry
                window.login_page.user_id.setFocus()

        def handle_logout_logic():
            nonlocal current_uid
            current_uid = None
            window.clock_page.smart_button.setText("Checking...")
            window.clock_page.smart_button.setEnabled(True)
            window.clock_page.user_label.clear()
            window.login_page.user_id.clear()
            window.login_page.pin.clear()
            window.login_page.status_label.setText("Please Login")
            window.login_page.status_label.setStyleSheet("color: #888888; font-size: 14px;")
            window.login_page.user_id.setFocus()
            window.logged_out()

        # Connect UI to logic functions
        window.login_page.login_btn.clicked.connect(handle_login_logic)
        window.clock_page.smart_button.clicked.connect(handle_punch_logic)
        window.clock_page.logout_button.clicked.connect(handle_logout_logic)

        window.show()
        return app.exec()

    finally:
        db.close_db(connection)


if __name__ == "__main__":
    sys.exit(main())
