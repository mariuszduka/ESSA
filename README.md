<p align="center">
    <img src="docs/gfx/essa_splash.jpg" alt="ESSA - Electronic Grade Book Assistant">
</p>

# ESSA — Electronic Grade Book Assistant

![](https://badgen.net/badge/version/1.0.3/orange) ![](https://badgen.net/badge/license/GPL-3.0-or-later/blue)

**ESSA (Electronic Grade Book Assistant)** is a free, open-source desktop application for Windows that helps authorized users of the Latvian [E-klase](https://www.e-klase.lv) school management platform retrieve, organize, and analyze educational data locally: timetables, grade book (evaluation) data, and lesson topics. The application runs entirely on your computer; no data is uploaded to any service other than E-klase itself.

> ESSA is an independent project. It is not affiliated with, or endorsed by, the E-klase platform or its operators.

## Features

- **E-klase authentication** — sign in with your E-klase account, including two-factor authentication via SMS.
- **Timetable retrieval** — download the weekly timetable for the classes you select and export it to Excel, both per class and per room.
- **Evaluation analysis (teachers)** — a detailed overview of evaluations grouped by teacher, class, and subject, highlighting assessment tasks that are missing evaluations.
- **Evaluation analysis (students)** — a detailed overview of evaluations grouped by pupil and class.
- **Lesson topic analysis** — checks whether lesson topics in the electronic grade book contain the required "learning outcomes" phrases (for example *Sasniedzamie rezultāti*).
- **Local storage** — retrieved data is stored in local SQLite databases. When SQLCipher is available, the databases are encrypted; otherwise, standard unencrypted SQLite is used.
- **Excel export** — analysis results and timetables can be exported to `.xlsx` files.

The application interface is in **Latvian**.
## Screenshots

<p align="center">
    <img src="docs/gfx/scr/essa_startpage.png" alt="ESSA - start page" width="45%">
    <img src="docs/gfx/scr/essa_schedule.png" alt="ESSA - timetable creation" width="45%">
</p>

## Technology

| Component | Purpose |
|---|---|
| Python 3 | Application language (standard-library `tkinter` for the GUI) |
| [ttkbootstrap](https://github.com/israel-dryer/ttkbootstrap) | Modern themed widgets for tkinter |
| [requests](https://github.com/psf/requests) | HTTP communication with E-klase |
| [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) | Parsing the E-klase sign-in page |
| [XlsxWriter](https://github.com/jmcnamara/XlsxWriter) | Excel export |
| [tqdm](https://github.com/tqdm/tqdm) | Progress bars in the console |
| [sqlcipher3](https://github.com/coleifer/sqlcipher3) | Encrypted SQLite databases (the Windows wheel bundles the native SQLCipher engine) |
| SQLite | Standard-library fallback when SQLCipher is not installed |

All required dependencies — including `sqlcipher3` — are listed in [`requirements.txt`](requirements.txt) and are installed with `pip install -r requirements.txt`.

## Installation

ESSA runs from source code. It has been verified on **Windows 11 with 64-bit Python 3.15.2**.

1. Install [Python](https://www.python.org/downloads/) (3.15 — the verified version is 3.15.2, 64-bit, on Windows 11) and [Git](https://git-scm.com/downloads).
2. Clone the repository and install the dependencies:

   ```bash
   git clone https://github.com/mariuszduka/ESSA.git
   cd ESSA
   pip install -r requirements.txt
   ```

   The dependencies include `sqlcipher3`, which provides SQLCipher database
   encryption. Its Windows wheel bundles the complete SQLCipher engine
   (SQLCipher 4.20.0), so no separate SQLCipher installation, manual DLL
   copying, or PATH changes are required. If the package is unavailable, the
   application falls back to standard (unencrypted) SQLite databases.

3. Start the application:

   ```bash
   cd app
   python start.py
   ```

   or, from the repository root:

   ```bash
   python app/start.py
   ```

The user guide is available on GitHub and can also be opened from the application's help menu.
## Data storage

ESSA keeps application resources and user data under the `data/` directory:

- `data/platform/eklaselv/db/` — local databases (created at runtime) and the database templates shipped with the repository;
- `data/excel/` — Excel exports (created at runtime);
- `data/conf/` — application configuration.

Retrieved data and exports may contain personal educational data and stay on your computer. They are excluded from the public repository (see [`.gitignore`](.gitignore)).

See [docs/data-handling.md](docs/data-handling.md) for details.

## Security and encryption

- Credentials are kept in application memory and are never saved to disk. They remain in memory until the application exits, including after logout.
- Local databases are encrypted with SQLCipher, which is installed together with the other dependencies. If SQLCipher is not available, the application falls back to standard (unencrypted) SQLite.
- The database encryption key is embedded in the application source code. Encryption therefore does not protect against someone who can inspect the source code; it protects against casual access to the database files.
- Excel exports and optional JSON files are **not** encrypted.
- The application communicates only with E-klase. No telemetry or automatic update checks are implemented.

See [docs/security.md](docs/security.md) for a detailed description of the security model and its limitations.

## Project status

ESSA is an independent open-source project published under the GNU GPL v3 or later. It is distributed as source code. No commercial services, paid support, or precompiled Windows executables are provided through this repository.

## Documentation

- [User guide](docs/user-guide.md)
- [Architecture](docs/architecture.md)
- [Data handling](docs/data-handling.md)
- [Security](docs/security.md)
- [Version history](docs/version-history.md)
- [Third-party licenses](docs/third-party-licenses.md)

## License

Copyright (C) 2025, 2026 Mariusz Duka

This project is licensed under the **GNU General Public License v3 or later** (GPL-3.0-or-later). See [LICENSE](LICENSE) for the full text.

## Acknowledgements

- [E-klase](https://www.e-klase.lv) — the school management platform ESSA connects to.

**Disclaimer:** ESSA is an independent project and is not affiliated with, or endorsed by, E-klase or its operators.


