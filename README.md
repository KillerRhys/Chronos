# Chronos

Chronos is a desktop timeclock application built with **Python**, **PySide6**, and **SQLite**.

It was created as part of my coding boot camp to practice GUI development, database design, state-driven workflows, and event-based application logic.

## Features

- Employee login with ID and 4-digit PIN
- SQLite-backed user validation
- Tracks each user’s `last_login`
- Smart punch button that changes based on the user’s current shift state:
  - Clock In
  - Meal Out
  - Meal In
  - Clock Out
  - Undo Last Punch
- 3-minute undo window for reversing the most recent punch
- Compliance flagging for meal rule violations:
  - meal out too early
  - meal out too late
  - meal in too early
- Weekly summary screen showing:
  - Monday through Sunday hours
  - weekly total hours
  - overtime hours
- Status messaging on the clock screen for:
  - successful punches
  - flagged punches
  - invalid actions
  - undo results
- Clean logout flow that resets the UI for the next user
- Auto-creates database tables on startup if they do not exist

## Tech Stack

- Python 3
- PySide6
- SQLite3
- Python standard library

## Screenshots

### Login Screen
![Chronos Login](assets/screenshots/chronos_login.png)

### Clock Screen
![Chronos Clock Screen](assets/screenshots/chronos_clock.png)

### Weekly Summary Screen
![Chronos Weekly Summary](assets/screenshots/chronos_weekly_summary.png)

### Error Message
![Chronos Error Message](assets/screenshots/chronos_clock_in_error.png)

### Undo Mis-Punch
![Chronos Undo Button](assets/screenshots/chronos_undo_button.png)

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
- Structuring PySide6 layouts with QVBoxLayout and QGridLayout
- Separating UI code, application flow, and database logic
- Connecting signals and slots cleanly in the main app layer
- Managing login state and screen transitions
- Designing a smart state-based punch workflow
- Using SQLite to store users, punches, compliance flags, and summary data
- Implementing a timed undo system for recent actions
- Calculating weekly hour summaries and overtime totals
- Recomputing compliance state after undo operations


## Current Behavior
Chronos uses an open shift model:

- Clock In creates a new timecard
- Meal Out, Meal In, and Clock Out update the currently open timecard
- Clock Out clears the active timecard from the user
- Undo Last Punch is available for 3 minutes after the most recent punch

Meal punches are not hard-blocked by policy timing rules. 
Instead, Chronos allows the punch and flags the timecard for review when needed.

## Known Limitations
- Weekly summary currently focuses on totals, not full punch-by-punch history
- The app currently seeds a default admin account for testing
- Compliance logic is basic and intended for MVP use
- Payroll export, approvals, and scheduling are not implemented in this version

## Future Improvements
- Full timecard history view
- Admin tools for user management
- Edit/correct punch workflows
- Expanded compliance and review reporting
- Payroll export support
- Scheduling features
- Manager/admin dashboard
- More detailed overtime rules

## Author
TechGYQ
MythosWorks