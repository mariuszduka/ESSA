# ESSA Architecture

## Overview

ESSA is a desktop application built with Python and Tkinter, using ttkbootstrap for its themed widgets. The application has three main parts:

```text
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

The GUI does not perform network or database operations directly. These are handled by the Connect component, which also provides access to the local databases used for data analysis.

## Entry point

`app/start.py` is the application's entry point. It:

1. Adds the internal import paths (`connect/src`, `libs`) to `sys.path`.
2. Sets the Latvian locale.
3. Loads the configuration files from `data/conf/`.
4. Creates a shared `Connect` instance.
5. Creates the `App` window (a subclass of `tk.Tk`) and initializes the GUI frames.
6. Starts the Tkinter main loop.

ESSA can be started in either of these ways:

```bash
cd app
python start.py
```

```bash
python app/start.py
```

Both commands work because `start.py` sets up the import paths.

`App` also handles communication between frames. It switches screens (`show_frame`, `show_frame_name`), displays message dialogs, and holds shared state, including the Connect instance, configuration, and window styling.

## Directory structure

| Path | Purpose |
|---|---|
| `app/start.py` | Entry point and main window (`App`) |
| `app/gui/` | Tkinter/ttkbootstrap frames, one module per screen |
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

Each screen is implemented as a class derived from `ttk.Frame` in `app/gui/`:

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

All frames follow the same basic protocol:

- `before()` prepares a frame when it is displayed.
- `after()` handles cleanup when the user leaves it.
- `is_locked()` checks whether a background operation is running.
- `lock_frame()` and `unlock_frame()` block or restore interaction during downloads or sign-in.

Long-running operations, such as sign-in and data downloads, run in background threads. They communicate with the Tkinter main thread through a `queue.Queue` (`_ui_queue`).

The SMS code prompt is displayed on the main thread using the themed `MfaDialog` class, defined in `eklaseauth.py`. A `threading.Event` releases the waiting worker thread after the user confirms or cancels the dialog.

## Connect component

The `Connect` class is implemented in `app/connect/src/essa/platform/eklaselv/connect.py`. It handles communication with E-klase and is used internally by ESSA. It is not a separate product or library.

The class handles:

- **Session management:** maintains one `requests.Session` per instance, with a Chrome user agent.
- **Authentication:** sends the username and password to the E-klase sign-in page, parses the response with BeautifulSoup, and detects whether two-factor authentication is required.
- **SMS MFA:** communicates with the E-klase two-factor-auth API (`/api/two-factor-auth/code`), requests an SMS code, receives the code through a caller-provided callback, and verifies it.
- **User context:** retrieves the school, study year, semester, user name, and permissions from `/api/user-context`.
- **Class discovery:** retrieves the classes available to the user.
- **Data retrieval:** downloads timetable weeks (`/DiaryPlanner/GetWeek/OfClass/...`) and grade book data (`/api/journal-lesson/items/initial?...`).
- **Local storage:** writes the retrieved data to SQLite databases (`journal.db`, `timetable.db`), applying SQLCipher `PRAGMA` keys when SQLCipher is available.

`Connect` also stores the current sign-in state (`is_authenticated`) and database settings (`db_encrypt`, `db_password`, `db_cipher_compatibility`).

## Database layer

ESSA uses two local databases:

- `timetable.db`: classes and lessons (timetable data).
- `journal.db`: classes, disciplines, teachers, pupils, lessons, and evaluations (grade book data).

Each database is initialized by copying a template:

- `*.db.default`: plaintext SQLite template, used when SQLCipher is not available.
- `*.dbc.default`: SQLCipher-encrypted template, used when SQLCipher is available.

The SQLCipher engine is provided by the `sqlcipher3` package (pinned to 0.6.5 in `requirements.txt`). Its Windows wheel bundles SQLCipher 4.20.0, so no separate SQLCipher installation is required.

If `sqlcipher3` is unavailable, ESSA uses the standard-library `sqlite3` module and stores the databases without encryption.

When encryption is enabled, the connection applies the following settings before accessing the database:

```sql
PRAGMA key='...'
PRAGMA cipher_compatibility = 4
```

ESSA then checks whether the database can be opened. Each database stores its schema version in an `essa` table, which is checked at startup.

Analysis screens use predefined SQL views to read the data:

- `v_timetable_classes`
- `v_timetable_rooms`
- `v_teacher_lessons`
- `v_evaluations_1`
- `v_evaluations_2`

## Configuration

Configuration files are stored in `data/conf/` and loaded at startup:

| File | Purpose |
|---|---|
| `essa.conf` | HTTP request settings (user agent, sleep time) |
| `gui.conf` | GUI theme |
| `journal.conf` | Journal analysis settings (expected SR phrases, Excel settings) |
| `timetable.conf` | Timetable settings (day names, lesson hours, Excel settings) |
| `custom.conf` | User-editable settings. Loaded last and edited through the Settings screen |
| `default.conf` | Reference settings shown by the Settings screen |
| `themes.json` | The custom ttkbootstrap theme ("essa") |

## Local resources

- `data/gfx/`: window icon, logo, and splash images loaded by `start.py`.
- `data/LICENSE.txt`: license text displayed by the License screen.
- `data/platform/eklaselv/db/*.default`, `*.dbc.default`: database templates required for first-time initialization.
- `docs/user-guide.md`: the user guide, opened from the application's help menu on GitHub.

## Main data flows

**Sign-in**

`EKlaseAuth` (GUI) → `Connect.auth_login` → E-klase sign-in → optional `Connect.auth_two_factor` (SMS code via the GUI `MfaDialog`) → `Connect.req_school_id` → `Connect.req_classes_idx`.

**Download**

`EKlaseGetData` (GUI) → `Connect.req_classes_data` / `Connect.req_journals_data` → `Connect.sqlite_classes_data` / `Connect.sqlite_journal_data` (writes `timetable.db` / `journal.db`).

**Analysis**

`Schedule` / `JournalEVTeacher` / `JournalEVPupil` / `JournalSR` (GUI) → read the local databases through `Connect` → display the results in tree views → optional Excel export via `libs/timetable.py` or the journal frames' XlsxWriter code.

## Compatibility notes

- The application is Windows-oriented. It uses `os.startfile`, Windows title-bar styling via ctypes, and locale names such as `lv_LV.UTF-8`.
- `app/start.py` retains conditional PyInstaller support (`sys.frozen`, `pyi_splash`, `sys._MEIPASS`) for potential future use. The public repository contains source code only. PyInstaller build tooling and executable builds are not included.