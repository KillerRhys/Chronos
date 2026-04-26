from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QGridLayout,
    QPushButton, QLabel, QLineEdit, QStackedWidget)
from PySide6.QtCore import QTimer, QDateTime, Qt


class LoginScreen(QWidget):
    def __init__(self):
        super().__init__()
        # Main layout for the page
        outer_layout = QVBoxLayout()
        self.setLayout(outer_layout)

        # Center container to give it that "Login Box" feel
        self.container = QWidget()
        self.container.setFixedWidth(320)
        self.container.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                border-radius: 15px;
            }
        """)
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(30, 40, 30, 40)
        container_layout.setSpacing(15)

        # Header
        self.title_label = QLabel("CHRONOS")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #4CAF50; letter-spacing: 3px;")

        # Status Label
        self.status_label = QLabel("Please Login")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 14px;")

        # Input Fields Styling
        input_style = """
            QLineEdit {
                background-color: #2b2b2b;
                color: white;
                border: 2px solid #333333;
                border-radius: 8px;
                padding: 10px;
                font-size: 16px;
            }
            QLineEdit:focus {
                border: 2px solid #4CAF50;
                background-color: #333333;
            }
        """

        self.user_id = QLineEdit()
        self.user_id.setPlaceholderText("Employee ID")
        self.user_id.setStyleSheet(input_style)

        # # Reset status when user types
        self.user_id.textChanged.connect(lambda: self.status_label.setText("Please Login"))
        self.user_id.textChanged.connect(lambda: self.status_label.setStyleSheet("color: #888888;"))

        self.pin = QLineEdit()
        self.pin.setPlaceholderText("4-Digit PIN")
        self.pin.setEchoMode(QLineEdit.Password)
        self.pin.setStyleSheet(input_style)
        self.pin.setMaxLength(4)

        # Login Button
        self.login_btn = QPushButton("LOGIN")
        self.login_btn.setMinimumHeight(50)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #388e3c;
            }
        """)
        # We don't connect logic here; app.py handles it

        # Add widgets to container
        container_layout.addWidget(self.title_label)
        container_layout.addWidget(self.status_label)
        container_layout.addSpacing(10)
        container_layout.addWidget(self.user_id)
        container_layout.addWidget(self.pin)
        container_layout.addWidget(self.login_btn)

        # Center the container in the window
        outer_layout.addStretch()
        outer_layout.addWidget(self.container, 0, Qt.AlignCenter)
        outer_layout.addStretch()


class ClockScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Welcome Message
        self.user_label = QLabel("")
        self.user_label.setAlignment(Qt.AlignCenter)
        self.user_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; margin-bottom: 5px;")

        # Date Label (e.g., Thursday, April 16th)
        self.date_label = QLabel()
        self.date_label.setAlignment(Qt.AlignCenter)
        self.date_label.setStyleSheet("font-size: 22px; color: #AAAAAA; font-weight: 400;")

        # Clock Label (Large and centered)
        self.clock_label = QLabel()
        self.clock_label.setAlignment(Qt.AlignCenter)
        self.clock_label.setStyleSheet("font-size: 64px; font-weight: bold; color: white; margin-bottom: 10px;")

        # Status Label
        self.status_label = QLabel("Ready...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: green; margin-bottom: 20px")

        # The Single Smart Button
        self.smart_button = QPushButton("Checking...")
        self.smart_button.setMinimumHeight(80) # Larger touch target
        self.smart_button.setStyleSheet("""
            QPushButton {
                background-color: #2E7D32;
                color: white;
                border-radius: 12px;
                font-size: 20px;
                font-weight: bold;
                border: 2px solid #1B5E20;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
            QPushButton:pressed {
                background-color: #1B5E20;
                padding-top: 5px;
            }
            QPushButton:disabled {
                background-color: #444444;
                color: #888888;
                border: none;
            }
        """)

        # The Single Smart Button
        self.timecard_button = QPushButton("Timecard")
        self.timecard_button.setMinimumHeight(80)  # Larger touch target
        self.timecard_button.setStyleSheet("""
                    QPushButton {
                        background-color: #2E7D32;
                        color: white;
                        border-radius: 12px;
                        font-size: 20px;
                        font-weight: bold;
                        border: 2px solid #1B5E20;
                    }
                    QPushButton:hover {
                        background-color: #388E3C;
                    }
                    QPushButton:pressed {
                        background-color: #1B5E20;
                        padding-top: 5px;
                    }
                    QPushButton:disabled {
                        background-color: #444444;
                        color: #888888;
                        border: none;
                    }
                """)

        self.logout_button = QPushButton("Logout")
        self.logout_button.setStyleSheet("color: #888888; background: transparent; text-decoration: underline; font-size: 14px; margin-top: 10px;")

        # Spacing content to center
        layout.addStretch(1)
        layout.addWidget(self.user_label)
        layout.addWidget(self.date_label)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.status_label)
        layout.addStretch(1)
        layout.addWidget(self.smart_button)
        layout.addWidget(self.timecard_button)
        layout.addWidget(self.logout_button)

        timer = QTimer(self)
        timer.timeout.connect(self.update_clock)
        timer.start(1000)
        self.update_clock()

    def update_clock(self):
        now = QDateTime.currentDateTime()
        # "Thursday, April 16"
        self.date_label.setText(now.toString("dddd, MMMM d"))
        # "07:10:45 PM"
        self.clock_label.setText(now.toString("hh:mm:ss AP"))


class TimecardScreen(QWidget):
    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        self.user_label = QLabel("")
        self.user_label.setAlignment(Qt.AlignCenter)
        self.user_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #4CAF50; margin-bottom: 10px;"
        )

        main_layout.addWidget(self.user_label)

        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(10)

        days = [
            "Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"
        ]

        self.day_value_labels = {}

        for row, day in enumerate(days):
            day_label = QLabel(f"{day}:")
            day_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            day_label.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #FFFFFF;"
            )

            value_label = QLabel("0.0")
            value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            value_label.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #FFFFFF;"
            )

            self.day_value_labels[day] = value_label

            grid.addWidget(day_label, row, 0)
            grid.addWidget(value_label, row, 1)

        self.total_label = QLabel("Total Hours:")
        self.total_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.total_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #4CAF50;"
        )

        self.total_hours_label = QLabel("0.0")
        self.total_hours_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.total_hours_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #4CAF50;"
        )

        self.overtime_label = QLabel("Overtime Hours:")
        self.overtime_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.overtime_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #FF0000;"
        )

        self.overtime_hours_label = QLabel("0.0")
        self.overtime_hours_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.overtime_hours_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #FF0000;"
        )

        grid.addWidget(self.total_label, 7, 0)
        grid.addWidget(self.total_hours_label, 7, 1)
        grid.addWidget(self.overtime_label, 8, 0)
        grid.addWidget(self.overtime_hours_label, 8, 1)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        main_layout.addLayout(grid)
        main_layout.addStretch(1)

        self.back_button = QPushButton("Back")
        self.back_button.setStyleSheet(
            "color: #888888; background: transparent; text-decoration: underline; "
            "font-size: 14px; margin-top: 10px;"
        )

        main_layout.addWidget(self.back_button)


class MainWindow(QMainWindow):
    def __init__(self, ver):
        super().__init__()
        self.setWindowTitle(f"Chronos Version: {ver}")
        self.resize(400, 300)

        # The "Deck of Cards"
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # Create pages
        self.login_page = LoginScreen()
        self.clock_page = ClockScreen()
        self.timecard_page = TimecardScreen()

        # Add pages to the stack
        self.stacked_widget.addWidget(self.login_page)  # Index 0
        self.stacked_widget.addWidget(self.clock_page)  # Index 1
        self.stacked_widget.addWidget(self.timecard_page) # Index 2

    def logged_out(self):
        self.stacked_widget.setCurrentIndex(0)

    def go_to_clock(self):
        self.stacked_widget.setCurrentIndex(1)

    def go_to_timecard(self):
        self.stacked_widget.setCurrentIndex(2)
