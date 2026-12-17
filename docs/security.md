# ESSA Security Model

This document describes the actual security-relevant behavior of ESSA and its known limitations. It describes what the implementation does; it does not rate the application's compliance with any legal or regulatory framework.

## Authentication

- ESSA signs in to E-klase with the user's username (or personal code) and password, submitted to the standard E-klase sign-in page.
- If the account requires two-factor authentication, ESSA completes the SMS-based MFA flow: it requests the SMS code through the E-klase two-factor-auth API and prompts the user for the code in a dialog.
- The sign-in state is kept in memory in a `requests.Session` (`Connect.is_authenticated`).
- Logout closes the session locally and clears the signed-in flag. It does not perform any server-side sign-out.

## Credential and session handling

- The username, password, SMS code, and session cookies exist **only in memory** while the application runs. They are never written to configuration files, databases, JSON files, or logs.
- After a successful sign-in, the credentials remain in the `Connect` object in memory until the application exits (the GUI input fields are cleared, but the internal values are not). They are also not cleared by logout.
- The application does not write log files; it prints informational messages (dates, IDs, file paths, error texts) to the console. Credentials are not printed.

## Network communication

- All automatic HTTP requests go to E-klase (`my.e-klase.lv`): sign-in, user context, class list, timetable, grade book, and the MFA API.
- No telemetry, analytics, update checks, or requests to any other service are implemented in the application code.
- Links to external sites (GitHub, the author's website, the e-mail link) are opened only when the user clicks them.

## Local data encryption

- The `sqlcipher3` package (pinned to 0.6.5 in `requirements.txt`) provides the SQLCipher engine. The package's Windows wheel bundles the complete native SQLCipher library (SQLCipher 4.20.0 on SQLite 3.54.1) inside the Python extension module, so no separate SQLCipher installation, manual DLL copying, or PATH configuration is required.
- When SQLCipher is available, the local databases (`journal.db`, `timetable.db`) are encrypted with SQLCipher (compatibility mode 4). Verify the installation with `PRAGMA cipher_version` — it must report a SQLCipher version such as `4.20.0 community`; plain SQLite returns an empty result for this pragma.
- When the `sqlcipher3` package is not installed (e.g. a custom environment that was set up without `requirements.txt`), the application falls back to standard SQLite and stores the databases **unencrypted**.
- The encryption key is **embedded in the application source code** (`app/gui/__init__.py`). Anyone who can read the source code — including anyone who clones the public repository — knows the key. Encryption therefore does not protect the data against source-code inspection; it protects against casual access to the database files by someone who does not know the key.
- Databases created in one mode (encrypted/plaintext) cannot be read in the other mode. If the databases cannot be read at startup, the application warns the user and suggests deleting the data and downloading it again.
- Database files created by SQLCipher 4.x builds (including the `*.dbc.default` templates shipped with the project) are readable by the bundled SQLCipher 4.20.0 engine. Compatibility with databases produced by other major SQLCipher versions has not been verified.

## Data that is never encrypted

- Excel exports (`data/excel/*.xlsx`) are always stored unencrypted.
- Optional JSON dumps (`data/platform/eklaselv/journal/`, `timetable/`) are unencrypted; the current GUI does not produce them.
- The user-editable configuration file (`data/conf/custom.conf`) is plain text (it contains no secrets).

## Practical recommendations

- Treat the local `data/` directory as sensitive: it may contain plaintext Excel exports and, in the SQLite fallback configuration, unencrypted databases with pupil data.
- Be aware that anyone with access to the source code knows the database key. Do not rely on the database encryption against someone who can inspect the repository.
- Delete Excel exports and databases (Settings menu) when they are no longer needed.
- Keep the application data on a machine you control.

## Known limitations

- The embedded key cannot provide protection against source-code inspection (see above).
- Credentials remain in process memory after sign-in and after logout.
- The application is Windows-oriented and has not been adapted or tested on other operating systems.
- Phase 2 of the project did not redesign the security model or the encryption mechanism; the behavior described here is the behavior implemented in ESSA.
