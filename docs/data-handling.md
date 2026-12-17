# Data Handling in ESSA

This document describes what data ESSA retrieves, where it is stored on the local machine, which files are application resources and which are generated at runtime, and how the different data types differ in encryption.

## Data retrieved from E-klase

After sign-in, ESSA retrieves the following information from E-klase for the classes the user selects:

- **Timetable data** — the weekly timetable of the selected classes (lessons, disciplines, rooms, teachers) for the week chosen in the download screen.
- **Grade book data** — disciplines, teachers, pupils, lessons, lesson topics, and evaluations for the current semester.

The scope of available data depends on the permissions of the E-klase account used.

Retrieved data may include personal educational data (pupil and teacher names, evaluations, lesson topics). It remains on the local machine.

## Local databases

Retrieved data is stored in two local SQLite databases:

| Database | Contents | Location |
|---|---|---|
| `timetable.db` | Classes and lessons (timetable data) | `data/platform/eklaselv/db/` |
| `journal.db` | Classes, disciplines, teachers, pupils, lessons, evaluations | `data/platform/eklaselv/db/` |

The databases are created on first use by copying a template from the same directory:

- `timetable.db.default`, `journal.db.default` — plaintext SQLite templates, used when SQLCipher is not installed.
- `timetable.dbc.default`, `journal.dbc.default` — SQLCipher-encrypted templates, used when SQLCipher is installed.

The templates are application resources shipped with the repository. The live databases (`*.db`) are generated at runtime and are not part of the repository.

The user can optionally create timestamped archive copies of the databases (`timetable_<timestamp>.db`, `journal_<timestamp>.db`) from the download screen. Archive copies follow the same encryption mode as the source database.

The application tracks the last update time of each database and displays it on the start screen.

## Database encryption

- **SQLCipher installed** — the `sqlcipher3` package (0.6.5, installed via `requirements.txt`) provides the SQLCipher engine (SQLCipher 4.20.0 on SQLite 3.54.1, bundled inside the package's Windows wheel — no separate native library installation is required). The databases are encrypted with SQLCipher in SQLCipher 4 compatibility mode. The encryption key is embedded in the application source code (see [security.md](security.md)).
- **SQLCipher not installed** — the application transparently falls back to standard SQLite and the databases are stored **unencrypted**.

The application selects the correct template and applies the key automatically. There is no database migration between the two modes: a database created in one mode cannot be read in the other. The start screen warns the user if the databases cannot be read.

## JSON persistence (`json_save`)

The Connect component has an optional JSON dumping capability, controlled by the `json_save` parameter:

- Its default value is `False`.
- The GUI call sites explicitly pass `json_save=False`.
- When enabled, raw E-klase API responses would be written as JSON files under `data/platform/eklaselv/journal/` and `data/platform/eklaselv/timetable/`.

In practice, the current GUI never enables JSON persistence, so these directories normally remain empty. The directories themselves are created automatically at startup. JSON files are **not** encrypted.
## Excel exports

The timetable screen and the three analysis screens export their results to Excel (`.xlsx`) files:

- Timetable per class and per room: `StunduSaraksts.xlsx`, `StunduSarakstsTelpas.xlsx`.
- Evaluation analysis (teachers): `JournalAnalysisEV.xlsx`.
- Evaluation analysis (students): `JournalAnalysisEV.xlsx`.
- Lesson topic analysis: `JournalAnalysisSR.xlsx`.

Files are written to `data/excel/` (created automatically). Excel exports are **not** encrypted and may contain personal educational data. The user can delete them from the settings menu.

## Configuration files

`data/conf/` contains the application configuration. `custom.conf` is user-editable through the Settings screen and is the only configuration file the application modifies. Configuration files contain no credentials or personal data.

## Credentials and session data

The E-klase username, password, MFA codes, and session cookies exist only in memory while the application runs. They are never written to disk. See [security.md](security.md).

## Runtime files vs. application resources

| Path | Kind | Notes |
|---|---|---|
| `data/conf/*`, `data/gfx/*`, `data/LICENSE.txt`, `data/platform/eklaselv/db/*.default` | Application resources | Shipped with the repository |
| `data/platform/eklaselv/db/journal.db`, `timetable.db` (+ archives) | Runtime-generated | Personal data — excluded from the repository |
| `data/platform/eklaselv/journal/`, `timetable/` | Runtime-generated (optional) | Excluded from the repository |
| `data/excel/*.xlsx` | Runtime-generated | Personal data — excluded from the repository |
| `docs/`, `app/`, `.vscode/` | Application/documentation resources | Shipped with the repository |

## Repository safety

Local databases, Excel exports, and JSON files may contain personal educational data and must never be included in a public repository. The root [`.gitignore`](../.gitignore) excludes all of these paths while retaining the database templates and all other application resources.

