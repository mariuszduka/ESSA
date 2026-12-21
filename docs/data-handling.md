# Data Handling in ESSA

This document explains what data ESSA retrieves from E-klase, where it is stored, which files are included with the application, and which are created at runtime. It also describes how different types of data are encrypted.

## Data retrieved from E-klase

After signing in, ESSA retrieves the following data from E-klase for the classes selected by the user:

- **Timetable data:** the weekly timetable for the selected classes, including lessons, disciplines, rooms, and teachers. The user selects the week on the download screen.
- **Grade book data:** disciplines, teachers, pupils, lessons, lesson topics, and evaluations for the current semester.

The amount of data available depends on the permissions of the E-klase account.

The retrieved data may contain personal educational information, such as pupil and teacher names, evaluations, and lesson topics. All of it is stored locally on the user's machine.

## Local databases

ESSA stores the retrieved data in two local SQLite databases:

| Database | Contents | Location |
|---|---|---|
| `timetable.db` | Classes and lessons (timetable data) | `data/platform/eklaselv/db/` |
| `journal.db` | Classes, disciplines, teachers, pupils, lessons, evaluations | `data/platform/eklaselv/db/` |

On first use, each database is created by copying a template from the same directory:

- `timetable.db.default`, `journal.db.default`: plaintext SQLite templates used when SQLCipher is not installed.
- `timetable.dbc.default`, `journal.dbc.default`: SQLCipher-encrypted templates used when SQLCipher is installed.

The templates are application resources included in the repository. The working databases (`*.db`) are created at runtime and are not included in the repository.

The download screen also allows the user to create timestamped database archives (`timetable_<timestamp>.db`, `journal_<timestamp>.db`). These copies use the same encryption mode as the original databases.

ESSA records the last update time of each database and displays it on the start screen.

## Database encryption

ESSA uses one of two database modes:

- **SQLCipher installed:** the `sqlcipher3` package (version 0.6.5, installed through `requirements.txt`) provides the SQLCipher engine. The Windows wheel includes SQLCipher 4.20.0 and SQLite 3.54.1, so no separate native library installation is needed. The databases are encrypted using SQLCipher 4 compatibility mode. The encryption key is embedded in the application source code (see [security.md](security.md)).
- **SQLCipher not installed:** ESSA falls back to the standard-library SQLite module. In this mode, the databases are stored **without encryption**.

ESSA selects the appropriate template and applies the encryption key automatically. There is no migration between the two modes. A database created in one mode cannot be opened in the other. If a database cannot be read, the start screen displays a warning.

## JSON persistence (`json_save`)

The Connect component includes an optional JSON dumping feature controlled by the `json_save` parameter:

- Its default value is `False`.
- The GUI call sites explicitly set `json_save=False`.
- If enabled, raw E-klase API responses are saved as JSON files under `data/platform/eklaselv/journal/` and `data/platform/eklaselv/timetable/`.

The current GUI does not enable this feature, so these directories normally remain empty. ESSA creates the directories automatically at startup. JSON files are **not encrypted**.

## Excel exports

The timetable screen and the three analysis screens can export their results to Excel (`.xlsx`) files:

- Timetable per class and per room: `StunduSaraksts.xlsx`, `StunduSarakstsTelpas.xlsx`.
- Evaluation analysis (teachers): `JournalAnalysisEV.xlsx`.
- Evaluation analysis (students): `JournalAnalysisEV.xlsx`.
- Lesson topic analysis: `JournalAnalysisSR.xlsx`.

ESSA saves these files in `data/excel/` and creates the directory if necessary. Excel exports are **not encrypted** and may contain personal educational data. The user can delete them from the Settings menu.

## Configuration files

The application configuration is stored in `data/conf/`. The `custom.conf` file can be edited through the Settings screen and is the only configuration file modified by the application.

Configuration files do not contain credentials or personal data.

## Credentials and session data

The E-klase username, password, MFA codes, and session cookies are kept in memory while ESSA is running. They are never saved to disk. See [security.md](security.md).

## Runtime files vs. application resources

| Path | Kind | Notes |
|---|---|---|
| `data/conf/*`, `data/gfx/*`, `data/LICENSE.txt`, `data/platform/eklaselv/db/*.default` | Application resources | Included in the repository |
| `data/platform/eklaselv/db/journal.db`, `timetable.db` (+ archives) | Runtime-generated | Personal data. Excluded from the repository |
| `data/platform/eklaselv/journal/`, `timetable/` | Runtime-generated (optional) | Excluded from the repository |
| `data/excel/*.xlsx` | Runtime-generated | Personal data. Excluded from the repository |
| `docs/`, `app/`, `.vscode/` | Application/documentation resources | Included in the repository |

## Repository safety

Local databases, Excel exports, and JSON files may contain personal educational data. They must not be committed to the public repository.

The root [`.gitignore`](../.gitignore) excludes these files and directories while keeping the database templates and other application resources.