# Chronos

Chronos is a desktop timeclock application built with **Python**, **PySide6**, and **SQLite**.

It was created as part of my coding boot camp to practice GUI development, database design, login validation, and event-driven application flow.

## Features

- Employee login with ID and 4-digit PIN
- SQLite-backed user validation
- Tracks each user’s `last_login`
- Smart punch button that changes based on the current shift state:
  - Clock In
  - Meal Out
  - Meal In
  - Clock Out
  - Shift Done
- Clean logout flow that resets the UI for the next login
- Auto-creates database tables on startup if they do not exist

## Tech Stack

- Python 3
- PySide6
- SQLite3
- Standard library only

## Screenshots

### Login Screen
![Chronos Login](assets/screenshots/chronos_login.png)

### Clock Screen
![Chronos Clock Screen](assets/screenshots/chronos_clock.png)

## Project Structure

```text
Chronos/
├── app.py
├── db.py
├── ui/
│   ├── layout.py
│   └── app_icon.png
├── data/
│   └── Chronos.db
└── assets/
    └── screenshots/
```

## How To Run
Confirm Python 3 is installed
- pip install PySide6
- python app.py

## Default Test Login
Name: Admin
ID: 1
Pin: 7777

## What I Practiced
- Building a multiscreen GUI with QStackedWidget
- Separating UI code from application logic
- Connecting buttons/signals in a clean way
- Creating and updating SQLite tables
- Validating user login against a database
- Managing timecard state through a smart punch workflow
- Resetting state cleanly on logout

## Known Limitations
- The current timecard flow is based on one row per user per date.
- Overnight / cross-midnight shift handling is not fully implemented yet.
- This version is an MVP focused n core login + punch flow.

## Future Improvements
- Better overnight shift handling.
- punch history / timecard history view.
- Admin user management.
- Edit or correct punches.
- Reports and hour summaries.
- better overtime logic.

## Author
TechGYQ
MythosWorks