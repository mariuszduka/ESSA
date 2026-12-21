# ESSA Security Model

This document describes how ESSA handles authentication, credentials, network communication, and local data. It also lists the known security limitations. The descriptions are based on the current implementation and do not represent an assessment of compliance with any legal or regulatory framework.

## Authentication

- ESSA signs in to E-klase using the user's username (or personal code) and password. The credentials are submitted to the standard E-klase sign-in page.
- If the account requires two-factor authentication, ESSA requests an SMS code through the E-klase two-factor-auth API and asks the user to enter it in a dialog.
- The sign-in state is stored in memory in a `requests.Session` (`Connect.is_authenticated`).
- Logging out closes the local session and clears the signed-in flag. ESSA does not send a sign-out request to the E-klase server.

## Credential and session handling

- The username, password, SMS code, and session cookies are kept **only in memory** while ESSA is running. They are never saved to configuration files, databases, JSON files, or logs.
- After a successful sign-in, the credentials remain in the `Connect` object until the application exits. The GUI input fields are cleared, but the internal values remain in memory. Logging out does not clear them.
- ESSA does not create log files. It prints informational messages to the console, including dates, IDs, file paths, and error messages. Credentials are not printed.

## Network communication

- All automatic HTTP requests are sent to E-klase (`my.e-klase.lv`). This includes sign-in, user context, class lists, timetable data, grade book data, and MFA requests.
- The application code does not implement telemetry, analytics, update checks, or requests to other services.
- External links, such as GitHub, the author's website, and the e-mail link, are opened only when the user clicks them.

## Local data encryption

- The `sqlcipher3` package (pinned to version 0.6.5 in `requirements.txt`) provides the SQLCipher engine. Its Windows wheel includes the native SQLCipher library, with SQLCipher 4.20.0 and SQLite 3.54.1. No separate SQLCipher installation, manual DLL copying, or PATH configuration is required.
- When SQLCipher is available, the local databases (`journal.db`, `timetable.db`) are encrypted using SQLCipher compatibility mode 4. To check the installation, run `PRAGMA cipher_version`. It should return a SQLCipher version, such as `4.20.0 community`. Standard SQLite returns an empty result for this pragma.
- If `sqlcipher3` is not installed, for example in an environment set up without `requirements.txt`, ESSA falls back to standard SQLite. In this case, the databases are stored **without encryption**.
- The encryption key is **embedded in the application source code** (`app/gui/__init__.py`). Anyone who can read the source code, including anyone who clones the public repository, can obtain the key. Encryption therefore does not protect the data from someone who inspects the source code. It only helps prevent casual access to database files by someone who does not know the key.
- A database created in encrypted mode cannot be opened in plaintext mode, and the reverse is also true. If ESSA cannot read the databases at startup, it warns the user and suggests deleting the files and downloading the data again.
- Databases created with SQLCipher 4.x, including the `*.dbc.default` templates included in the project, can be opened by the bundled SQLCipher 4.20.0 engine. Compatibility with databases created by other major SQLCipher versions has not been tested.

## Data that is never encrypted

- Excel exports (`data/excel/*.xlsx`) are always stored without encryption.
- Optional JSON dumps in `data/platform/eklaselv/journal/` and `data/platform/eklaselv/timetable/` are also unencrypted. The current GUI does not create these files.
- The user-editable configuration file (`data/conf/custom.conf`) is plain text. It does not contain secrets.

## Practical recommendations

- Treat the local `data/` directory as sensitive. It may contain unencrypted Excel exports and, when the SQLite fallback is used, database files containing pupil data.
- Remember that anyone who can inspect the source code can obtain the database encryption key. Do not rely on database encryption to protect data from someone with access to the repository.
- Delete Excel exports and databases through the Settings menu when they are no longer needed.
- Keep application data on a machine you control.

## Known limitations

- The embedded encryption key does not protect the databases against someone who can inspect the source code.
- Credentials remain in process memory after sign-in and are not cleared by logging out.
- ESSA is designed for Windows. It has not been adapted or tested on other operating systems.
- Phase 2 of the project did not include changes to the security model or encryption mechanism. This document describes the behavior currently implemented in ESSA.