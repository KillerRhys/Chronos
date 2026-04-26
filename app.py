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
ver = 1.0
APP_ID = f"mythosworks.chronos.timeclock.{ver}"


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
        current_user = None

        def refresh_button():
            nonlocal current_uid
            next_action = db.get_next_punch_type(cursor, current_uid)
            window.clock_page.smart_button.setText(next_action)
            window.clock_page.smart_button.setEnabled(next_action != "Shift Done")

        def handle_punch_logic():
            nonlocal current_uid
            action = window.clock_page.smart_button.text()
            punch_result = db.execute_punch(connection, cursor, current_uid, action)
            if "flagged" in punch_result[1]:
                window.clock_page.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: yellow; margin-bottom: 20px")
                window.clock_page.status_label.setText(punch_result[1])

            elif punch_result[0]:
                window.clock_page.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: green; margin-bottom: 20px")
                window.clock_page.status_label.setText(punch_result[1])
            else:
                window.clock_page.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: red; margin-bottom: 20px")
                window.clock_page.status_label.setText(punch_result[1])
            refresh_button()

        def handle_login_logic():
            nonlocal current_uid
            nonlocal current_user
            uid = window.login_page.user_id.text()
            pin = window.login_page.pin.text()

            # Guard against empty fields
            if not uid or not pin:
                window.login_page.status_label.setText("Enter ID and PIN")
                return

            success, message, result = db.validate_user(cursor, {"id": uid, "pin": pin})

            if success:
                current_uid = result[0]
                current_user = result[1]
                window.login_page.user_id.clear()
                window.login_page.pin.clear()
                db.update_last_login(connection, cursor, current_uid)
                window.go_to_clock()
                window.clock_page.user_label.setText(f"Welcome, {current_user}")
                window.clock_page.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: green; margin-bottom: 20px")
                window.clock_page.status_label.setText("Ready...")
                refresh_button()
            else:
                # 1. Update the status message & Clear labels
                window.login_page.user_id.clear()
                window.login_page.pin.clear()
                window.login_page.status_label.setText("Invalid ID / Pin")
                window.login_page.status_label.setStyleSheet("color: red;")

                # 3. Focus back on ID for a quick retry
                window.login_page.user_id.setFocus()

        def handle_timecard_logic():
            window.go_to_timecard()
            window.timecard_page.user_label.setText(f"{current_user}'s Weekly Summary")
            summary = db.get_week_summary(cursor, current_uid)

            for day, value in summary.items():
                if day in window.timecard_page.day_value_labels:
                    window.timecard_page.day_value_labels[day].setText(str(value))

            window.timecard_page.total_hours_label.setText(str(summary["total"]))
            window.timecard_page.overtime_hours_label.setText(str(summary["ot"]))

        def timecard_back_button():
            window.go_to_clock()

        def handle_logout_logic():
            nonlocal current_uid
            nonlocal current_user
            current_uid = None
            current_user = None
            window.clock_page.smart_button.setText("Checking...")
            window.clock_page.smart_button.setEnabled(True)
            window.clock_page.user_label.clear()
            window.clock_page.status_label.clear()
            window.login_page.user_id.clear()
            window.login_page.pin.clear()
            window.login_page.status_label.setText("Please Login")
            window.login_page.status_label.setStyleSheet("color: #888888; font-size: 14px;")
            window.login_page.user_id.setFocus()
            window.logged_out()

        # Connect UI to logic functions
        window.login_page.login_btn.clicked.connect(handle_login_logic)
        window.clock_page.smart_button.clicked.connect(handle_punch_logic)
        window.clock_page.timecard_button.clicked.connect(handle_timecard_logic)
        window.timecard_page.back_button.clicked.connect(timecard_back_button)
        window.clock_page.logout_button.clicked.connect(handle_logout_logic)

        window.show()
        return app.exec()

    finally:
        db.close_db(connection)


if __name__ == "__main__":
    sys.exit(main())
