# ESSA Architecture

This document describes the architecture of ESSA as implemented in the source code.

## Overview

ESSA is a desktop application built with Python and Tkinter (themed with ttkbootstrap). It consists of three cooperating layers:

```
┌──────────────────────────────────────────────────────────────┐
│ GUI layer (app/gui)                                          │
│ Tkinter/ttkbootstrap frames, one per screen                  │
└──────────────────────────────┬───────────────────────────────┘
                               │ calls
┌──────────────────────────────▼───────────────────────────────┐
│ Connect component (app/connect/src/essa)                     │
│ E-klase authentication, data retrieval, database storage     │
└──────────────────────────────┬───────────────────────────────┘
                               │
                    ┌──────────┴──────────┐
                    │ E-klase (network)   │
                    │ SQLite / SQLCipher  │
                    └─────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ Utility libraries (app/libs)                                 │
│ Timetable Excel builder, helpers, static calendars           │
└──────────────────────────────────────────────────────────────┘
```

The GUI never performs network or database operations directly; it delegates them to the Connect component and reads analysis data from the local databases through it.

## Entry point

`app/start.py` is the single entry point. It:

1. Adds the internal import paths (`connect/src`, `libs`) to `sys.path`.
2. Sets the Latvian locale.
3. Loads the configuration files from `data/conf/`.
4. Creates one `Connect` instance (the shared "platform" object).
5. Creates the `App` window (subclass of `tk.Tk`) and constructs all GUI frames.
6. Starts the Tkinter main loop.

The application can be started with either of these commands:

```bash
cd app
python start.py
```

```bash
python app/start.py
```

Both variants are supported by the import-path setup in `start.py`.

`App` also acts as the controller between frames: it switches screens (`show_frame`, `show_frame_name`), shows message dialogs, and owns shared state such as the platform object, configuration, and window styling.
## Directory structure

| Path | Purpose |
|---|---|
| `app/start.py` | Entry point and main window (`App`) |
| `app/gui/` | Tkinter/ttkbootstrap frames — one module per screen |
| `app/connect/src/essa/` | The Connect component (E-klase driver), an internal part of ESSA |
| `app/connect/src/essa/platform/eklaselv/connect.py` | The `Connect` class: authentication, MFA, downloads, database handling |
| `app/libs/` | Utility modules used by the GUI and the application |
| `app/libs/timetable.py` | `TimeTable` class that renders timetables to Excel |
| `app/libs/functions.py` | Helper functions (name days, school year calendar, sorting, HTML stripping) |
| `app/libs/defines.py` | Static data (Latvian name day calendar, school year schedules) |
| `data/conf/` | Configuration files and the custom ttkbootstrap theme |
| `data/gfx/` | Icons, logo, and splash images used at runtime |
| `data/platform/eklaselv/db/` | Database templates (`*.default`, `*.dbc.default`) |
| `docs/` | Markdown documentation: user guide and technical documents |

## GUI layer

Every screen is a class derived from `ttk.Frame` located in `app/gui/`:

| Frame | Module | Purpose |
|---|---|---|
| `StartPage` | `startpage.py` | Welcome screen, school-year information, database schema check |
| `About` | `about.py` | Feature overview, links to the manual and repository |
| `Contact` | `contact.py` | Contact information |
| `License` | `license.py` | Displays `data/LICENSE.txt` |
| `Schedule` | `schedule.py` | Timetable (per class and per room) creation and Excel export |
| `JournalEVTeacher` | `journalevt.py` | Evaluation analysis grouped by teacher |
| `JournalEVPupil` | `journalevp.py` | Evaluation analysis grouped by pupil |
| `JournalSR` | `journalsr.py` | Lesson topic ("SR") analysis |
| `Settings` | `settings.py` | Editing `data/conf/custom.conf` |
| `EKlaseAuth` | `eklaseauth.py` | E-klase sign-in and SMS MFA |
| `EKlaseGetData` | `eklasedata.py` | Selecting classes and downloading data |

Frames follow a small common protocol: `before()` (prepare on show), `after()` (cleanup on leave), `is_locked()` (is a background operation running), `lock_frame()`/`unlock_frame()` (block the UI during downloads or sign-in).

Long-running operations (sign-in, data download) run in background threads and communicate with the Tkinter main thread through a `queue.Queue` (`_ui_queue`). The SMS code prompt is displayed on the main thread through the themed `MfaDialog` (defined in `eklaseauth.py`), and the waiting worker thread is released through a `threading.Event` after the user confirms or cancels.
## Connect component

`app/connect/src/essa/platform/eklaselv/connect.py` implements the `Connect` class, the internal ESSA driver for E-klase. It is not a separate product or an independently maintained library.

Responsibilities:

- **Session management** — one `requests.Session` per instance, with a Chrome user agent.
- **Authentication** — posts the username and password to the E-klase sign-in page, parses the response with BeautifulSoup, and detects the two-factor-authentication step.
- **SMS MFA** — talks to the E-klase two-factor-auth API (`/api/two-factor-auth/code`), requests the SMS, accepts the code through a caller-provided callback, and verifies it.
- **User context** — retrieves school, study year, semester, user name, and permissions from `/api/user-context`.
- **Class discovery** — retrieves the classes available to the user.
- **Data retrieval** — downloads timetable weeks (`/DiaryPlanner/GetWeek/OfClass/...`) and grade book data (`/api/journal-lesson/items/initial?...`).
- **Local storage** — writes retrieved data into SQLite databases (`journal.db`, `timetable.db`), applying SQLCipher `PRAGMA` keys when SQLCipher is available.

The component also keeps the state of the current sign-in (`is_authenticated`) and the database configuration (`db_encrypt`, `db_password`, `db_cipher_compatibility`).

## Database layer

Two local databases are used:

- `timetable.db` — classes and lessons (timetable data).
- `journal.db` — classes, disciplines, teachers, pupils, lessons, and evaluations (grade book data).

They are created by copying a template:

- `*.db.default` — plaintext SQLite template (used when SQLCipher is not available).
- `*.dbc.default` — SQLCipher-encrypted template (used when SQLCipher is available).

The SQLCipher engine is provided by the `sqlcipher3` package (pinned to 0.6.5 in `requirements.txt`); its Windows wheel bundles SQLCipher 4.20.0, so no separate SQLCipher installation is required. When the package is unavailable, the application imports the standard-library `sqlite3` module and stores the databases unencrypted.

Before every access, when encryption is enabled, the connection applies:

```sql
PRAGMA key='...'
PRAGMA cipher_compatibility = 4
```

and verifies readability. The schema version of each database is stored in an `essa` table and checked at startup. Analysis screens read through predefined SQL views (`v_timetable_classes`, `v_timetable_rooms`, `v_teacher_lessons`, `v_evaluations_1`, `v_evaluations_2`).
## Configuration

Configuration files live in `data/conf/` and are loaded at startup:

| File | Purpose |
|---|---|
| `essa.conf` | HTTP request settings (user agent, sleep time) |
| `gui.conf` | GUI theme |
| `journal.conf` | Journal analysis settings (expected SR phrases, Excel settings) |
| `timetable.conf` | Timetable settings (day names, lesson hours, Excel settings) |
| `custom.conf` | User-editable settings; loaded last and edited through the Settings screen |
| `default.conf` | Reference settings shown by the Settings screen |
| `themes.json` | The custom ttkbootstrap theme ("essa") |

## Local resources

- `data/gfx/` — window icon, logo, and splash images loaded by `start.py`.
- `data/LICENSE.txt` — license text displayed by the License screen.
- `data/platform/eklaselv/db/*.default`, `*.dbc.default` — database templates required for first-time initialization.
- `docs/user-guide.md` — the user guide; the application's help menu opens it on GitHub.

## Main data flows

**Sign-in**

`EKlaseAuth` (GUI) → `Connect.auth_login` → E-klase sign-in → optional `Connect.auth_two_factor` (SMS code via the GUI `MfaDialog`) → `Connect.req_school_id` → `Connect.req_classes_idx`.

**Download**

`EKlaseGetData` (GUI) → `Connect.req_classes_data` / `Connect.req_journals_data` → `Connect.sqlite_classes_data` / `Connect.sqlite_journal_data` (writes `timetable.db` / `journal.db`).

**Analysis**

`Schedule` / `JournalEVTeacher` / `JournalEVPupil` / `JournalSR` (GUI) → read the local databases through `Connect` → display in tree views → optional Excel export via `libs/timetable.py` or the journal frames' XlsxWriter code.

## Compatibility notes

- The application is Windows-oriented: it uses `os.startfile`, Windows title-bar styling via ctypes, and `locale` names such as `lv_LV.UTF-8`.
- `app/start.py` retains conditional PyInstaller support (`sys.frozen`, `pyi_splash`, `sys._MEIPASS`) for potential future use. The public repository distributes source code only; no PyInstaller build tooling or executable builds are part of this repository.



