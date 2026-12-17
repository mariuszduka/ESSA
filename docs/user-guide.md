# ESSA — Electronic Grade Book Assistant: User Guide

This guide describes how to install and use ESSA. ESSA is a free, open-source desktop application that helps authorized users of the Latvian [E-klase](https://www.e-klase.lv) school management platform retrieve, organize, and analyze educational data: timetables, grade book (evaluation) data, and lesson topics. The application runs entirely on your computer.

> The application interface is in **Latvian**. The screenshots in this guide show the original Latvian interface.

> ESSA is an independent project. It is not affiliated with, or endorsed by, the E-klase platform or its operators.

## Installation

ESSA runs from source code. It has been verified on Windows 11 with 64-bit Python 3.15.2.

1. Install [Python](https://www.python.org/downloads/) (3.15 — the verified version is 3.15.2, 64-bit, on Windows 11) and [Git](https://git-scm.com/downloads).
2. Clone the repository and install the dependencies:

   ```bash
   git clone https://github.com/mariuszduka/ESSA.git
   cd ESSA
   pip install -r requirements.txt
   ```

3. The dependencies installed in step 2 include `sqlcipher3`, which provides
   SQLCipher database encryption (no separate installation step is needed):

   - The `sqlcipher3` package (pinned version 0.6.5) ships a Windows wheel
     that bundles the complete SQLCipher engine (SQLCipher 4.20.0 on
     SQLite 3.54.1). No separate SQLCipher installation, manual DLL copying,
     or PATH changes are required.
   - To verify that SQLCipher is active, run:

     ```bash
     python -c "from sqlcipher3 import dbapi2; print(dbapi2.connect(':memory:').execute('PRAGMA cipher_version').fetchone())"
     ```

     Expected output: `('4.20.0 community',)`. If this command fails with
     `ModuleNotFoundError`, SQLCipher is not installed and the application
     falls back to standard (unencrypted) SQLite databases.

   Verified on Windows 11 with 64-bit Python 3.15.2. Other Python versions
   and operating systems have not been tested.

4. Start the application:

   ```bash
   cd app
   python start.py
   ```

   or, from the repository root:

   ```bash
   python app/start.py
   ```

The application's help menu opens this documentation on GitHub. An internet connection is required to view it.

## Starting the program

After the program starts, information about the confirmed start and end dates of the school year and the holiday periods is displayed.

![ESSA — start page](gfx/scr/essa_startpage.png)

The following functions are available in the window:

- Creating the timetable
- Evaluation information → Teachers
- Evaluation information → Students
- Lesson topic information
- Downloading data from E-klase

## Authorization in E-klase

To download data from E-klase, an authorized employee access account is required. The scope of the data analysis depends on the permissions assigned to the account.

![ESSA — authorization](gfx/scr/essa_eklase_connect.png)

Enter your E-klase username (or personal code) and password in the authorization screen. If two-factor authentication is required for the account, the program completes the SMS-based flow: it requests an SMS code through E-klase and prompts you to enter the code in a dialog.

For security reasons, your access data (username and password) is not saved anywhere on the computer. Local databases are encrypted with SQLCipher when the `sqlcipher3` package is available. If SQLCipher is unavailable, the application falls back to standard SQLite and stores databases unencrypted. Exported Excel files are not encrypted. See [security.md](security.md) for details.

## Retrieving data from E-klase

After connecting to the system you will see a list of classes from which you can retrieve the timetable and the grade book data.

![ESSA — data retrieval](gfx/scr/essa_eklase_get_timetable.png)

- Select the data to download: the timetable, the grade book (current semester), or both.
- In the calendar, set the date from which the timetable should be retrieved. It is recommended to retrieve data starting from the next Monday so that the data is current.
- The grade book data is retrieved for the whole semester, for all subjects.
- The option "Add to existing data" keeps previously retrieved data; otherwise the databases are cleared first.
- The option "Create database archive" saves a timestamped copy of the databases before updating them.

> Retrieving grade book data can take up to several minutes! Therefore, it is best to select only the classes you need.

## Information about the last data retrieval

The start screen shows the date of the last database update for the timetable and the grade book, which makes it easier to decide whether the data needs to be refreshed.

![ESSA — last data retrieval](gfx/scr/essa_db_update.png)

It is not necessary to download data every time you use the program. All retrieved data is stored in the local databases. Data can be downloaded when you know it has definitely changed.

## Creating the timetable

Based on the data stored in the local database, you can create a timetable for the selected classes, as well as a room occupancy plan.

![ESSA — timetable creation](gfx/scr/essa_schedule.png)

- Choose whether to create the timetable by classes or by rooms.
- The timetable can include regular lessons, optional and interest-education lessons, and extended-day group lessons.
- Select the number of weekdays.
- The timetable is exported to an Excel file, which is opened after creation.

Additional configuration for creating the timetable — for example changing lesson times, adding teachers, or adjusting other parameters — can be done in the program settings.

## Evaluation information — Teachers

A detailed analysis of all lessons, grouped by teachers, classes, and subjects.

![ESSA — evaluation analysis (teachers)](gfx/scr/essa_analysis_ev_1.png)

The table shows the following data:

| Column | Meaning |
|---|---|
| `PD(%)` | the weight of the assessment task in percent |
| `V(max)` | the number of pupils |
| `V(b)` | the number of evaluations assigned in assessment tasks |
| `V(%)`, `V(stap)` | the number of evaluations assigned as %, STAP |
| `V(i)`, `V(ni)`, `V(nv)`, `V(n)`, `V(vam)` | the number of "i", "ni", "nv", "n", VAM |
| `Tēma` | the topic of the lesson |

Assessment tasks in which evaluations have not been assigned to all pupils are marked with a color. Data can be grouped and sorted, as well as exported to an Excel file.

## Evaluation information — Students

A detailed data analysis for classes and pupils.

![ESSA — evaluation analysis (students)](gfx/scr/essa_analysis_ev_2.png)

The table shows the following data:

| Column | Meaning |
|---|---|
| `n`, `nv`, `i`, `ni` | the number of received "n", "nv", "i", "ni" |
| `nv(PD)` | the number of received "nv" in assessment tasks |
| `1-10` | the average of all received evaluations |
| `%` | the average of all received evaluations in percent |
| `1`,`2`,…,`9`,`10`, `S`,`T`,`A`,`P`, `VAM` | the number of received evaluations |

Pupils who have "nv" in an assessment task are marked with a different color. Data can be grouped and sorted, as well as exported to an Excel file.

## Lesson topic information

This analysis helps ensure that lesson topics are fully described and meet the defined standards.

![ESSA — lesson topic analysis](gfx/scr/essa_analysis_sr.png)

The presence of the following phrases in a lesson topic is analyzed:

- `SR`, `S.R`
- `Sasniedzamie rezultāti`
- `Sasniedzamais rezultāts`

Entries that do not contain the required phrases are marked with a different color. Data can be grouped and sorted, as well as exported to an Excel file.

## Program settings

The settings screen lets schools personalize the timetable exported to Excel format.

![ESSA — settings](gfx/scr/essa_settings.png)

- You can define your own timetable title.
- You can customize day names and lesson start and end times.
- The program can automatically optimize teacher first and last names, as well as subject names.

> All configuration changes must be made very carefully.

## Deleting local data

The settings menu provides options to delete the generated data:

- "Delete Excel files from the folder" removes the exported `.xlsx` files.
- "Delete DB files from the folder" removes the local databases.

Use these options when the exported files or databases are no longer needed, for example before handing the computer over to someone else.

## Security and privacy

- Your E-klase access data (username and password) and SMS codes are used only in memory and are never saved to disk.
- The local databases are encrypted with SQLCipher (installed with the project dependencies). If SQLCipher is not available, the application falls back to standard (unencrypted) SQLite databases.
- Excel exports are not encrypted.
- The application communicates only with E-klase.

See [security.md](security.md) for a detailed description.

## Contact

- Author: Mariusz Duka — [www.duka.lv](https://duka.lv)
- Repository: [github.com/mariuszduka/ESSA](https://github.com/mariuszduka/ESSA)

Feel free to write if you have any questions about using the program.


