# ESSA - Electronic Grade Book Assistant

## User Guide

ESSA is a free, open-source desktop application for users with authorized access to the Latvian [E-klase](https://www.e-klase.lv) school management platform.

It downloads timetable and grade book data from E-klase and provides tools for viewing and analyzing that information. You can also check lesson topics and export timetables and analysis results to Excel.

All data is stored locally on your computer.

> The application interface is in **Latvian**. The screenshots in this guide show the original Latvian interface.

> ESSA is an independent project. It is not affiliated with or endorsed by E-klase or its operators.

## Installation

ESSA runs from source code. The current version has been tested on Windows 11 with 64-bit Python 3.15.2.

1. Install [Python](https://www.python.org/downloads/), version 3.15 (the tested version is 3.15.2, 64-bit), and [Git](https://git-scm.com/downloads).
2. Clone the repository and install the required packages:

   ```bash
   git clone https://github.com/mariuszduka/ESSA.git
   cd ESSA
   pip install -r requirements.txt
   ```

3. The dependencies include `sqlcipher3`, which provides database encryption. You do not need to install SQLCipher separately.

   - The pinned `sqlcipher3` version is 0.6.5. Its Windows wheel includes the complete SQLCipher engine, using SQLCipher 4.20.0 and SQLite 3.54.1.
   - No separate SQLCipher installation, DLL copying, or PATH configuration is required.
   - To check that SQLCipher is available, run:

     ```bash
     python -c "from sqlcipher3 import dbapi2; print(dbapi2.connect(':memory:').execute('PRAGMA cipher_version').fetchone())"
     ```

     The expected output is `('4.20.0 community',)`. If Python reports `ModuleNotFoundError`, SQLCipher is not installed. ESSA will then use standard SQLite, without database encryption.

   The application has been tested on Windows 11 with 64-bit Python 3.15.2. Other Python versions and operating systems have not been tested.

4. Start ESSA:

   ```bash
   cd app
   python start.py
   ```

   You can also start it from the repository root:

   ```bash
   python app/start.py
   ```

The application's Help menu opens this guide on GitHub. An internet connection is needed to view it.

## Starting the program

When ESSA starts, the main screen displays information about the confirmed start and end dates of the school year and the holiday periods.

![ESSA start page](gfx/scr/essa_startpage.png)

The main window provides access to these functions:

- Create a timetable.
- Evaluation information for teachers.
- Evaluation information for students.
- Lesson topic analysis.
- Download data from E-klase.

## Authorization in E-klase

You need an authorized employee account to download data from E-klase. The information available in ESSA depends on the permissions assigned to that account.

![ESSA authorization](gfx/scr/essa_eklase_connect.png)

Enter your E-klase username or personal code and password in the authorization screen.

If the account requires two-factor authentication, ESSA requests an SMS code through E-klase. Enter the received code in the dialog to complete the sign-in process.

Your username and password are not saved to files on the computer. Local databases are encrypted with SQLCipher when the `sqlcipher3` package is available. If it is not installed, ESSA uses standard SQLite and stores the databases without encryption.

Excel exports are not encrypted. See [security.md](security.md) for more information.

## Retrieving data from E-klase

After signing in, ESSA displays the list of classes available to your account. Select the classes for which you want to download timetable or grade book data.

![ESSA data retrieval](gfx/scr/essa_eklase_get_timetable.png)

The download screen provides the following options:

- Select what to download: timetable data, grade book data for the current semester, or both.
- Choose the date from which timetable data should be retrieved. Starting from the next Monday is recommended.
- Grade book data is downloaded for the entire current semester and includes all subjects.
- Select **Add to existing data** to keep previously downloaded records. If this option is not selected, the existing database contents are cleared before the new data is saved.
- Select **Create database archive** to save timestamped copies of the databases before updating them.

> Downloading grade book data may take several minutes. Select only the classes you need.

## Last data retrieval

The start screen displays the last update date for both the timetable and grade book databases. This helps you see whether the data needs to be downloaded again.

![ESSA last data retrieval](gfx/scr/essa_db_update.png)

You do not need to download the data every time you start ESSA. It remains in the local databases and can be reused. Download it again when you know that the information in E-klase has changed.

## Creating the timetable

ESSA uses the downloaded data to create timetables for selected classes and room occupancy plans.

![ESSA timetable creation](gfx/scr/essa_schedule.png)

To create a timetable:

- Choose whether to prepare it by class or by room.
- Select which lesson types to include. These can be regular lessons, optional lessons, interest-education lessons, and extended-day group lessons.
- Choose the number of weekdays.
- Start the export. ESSA creates an Excel file and opens it when the export is complete.

You can adjust the timetable layout in the program settings. This includes lesson times, teacher names, and other parameters.

## Evaluation information: Teachers

This screen shows evaluation data grouped by teacher, class, and subject.

![ESSA evaluation analysis for teachers](gfx/scr/essa_analysis_ev_1.png)

The table contains the following information:

| Column | Meaning |
|---|---|
| `PD(%)` | Weight of the assessment task in percent |
| `V(max)` | Number of pupils |
| `V(b)` | Number of evaluations assigned in assessment tasks |
| `V(%)`, `V(stap)` | Number of evaluations assigned as percentages and STAP |
| `V(i)`, `V(ni)`, `V(nv)`, `V(n)`, `V(vam)` | Number of evaluations of each type |
| `Tēma` | Lesson topic |

Assessment tasks without evaluations for all pupils are highlighted in the table.

You can group and sort the data and export the results to Excel.

## Evaluation information: Students

This screen shows evaluation data for individual pupils and classes.

![ESSA evaluation analysis for students](gfx/scr/essa_analysis_ev_2.png)

The table contains the following information:

| Column | Meaning |
|---|---|
| `n`, `nv`, `i`, `ni` | Number of received evaluations of each type |
| `nv(PD)` | Number of `nv` evaluations received in assessment tasks |
| `1-10` | Average of all received evaluations |
| `%` | Average of all received evaluations, expressed as a percentage |
| `1`, `2`, ..., `9`, `10`, `S`, `T`, `A`, `P`, `VAM` | Number of received evaluations of each type |

Pupils with an `nv` evaluation in an assessment task are highlighted in the table.

You can group and sort the data and export it to Excel.

## Lesson topic information

This screen checks lesson topics for the required phrases. It helps identify entries that may need to be completed or corrected.

![ESSA lesson topic analysis](gfx/scr/essa_analysis_sr.png)

ESSA checks whether a lesson topic contains one of the following phrases:

- `SR`, `S.R`
- `Sasniedzamie rezultāti`
- `Sasniedzamais rezultāts`

Entries that do not contain the required phrases are highlighted.

You can group and sort the results and export them to Excel.

## Program settings

The settings screen lets you adjust the timetable exported to Excel.

![ESSA settings](gfx/scr/essa_settings.png)

You can:

- Set a custom timetable title.
- Change weekday names.
- Adjust lesson start and end times.
- Enable automatic formatting of teacher first and last names and subject names.

> Make configuration changes carefully. They affect the generated timetable.

## Deleting local data

The Settings menu includes options for deleting files created by ESSA:

- **Delete Excel files from the folder** removes exported `.xlsx` files.
- **Delete DB files from the folder** removes the local databases.

Use these options when you no longer need the files. For example, delete them before handing the computer over to someone else.

## Security and privacy

ESSA stores downloaded data on your computer. Keep in mind that:

- Your E-klase username, password, and SMS codes are used in memory and are not saved to disk.
- Local databases are encrypted with SQLCipher when it is available. Otherwise, ESSA uses standard SQLite without encryption.
- Excel exports are not encrypted.
- Automatic communication with external services is limited to E-klase.

For details about credentials, encryption, and known limitations, see [security.md](security.md).

## Contact

- Author: Mariusz Duka, [www.duka.lv](https://duka.lv)
- Repository: [github.com/mariuszduka/ESSA](https://github.com/mariuszduka/ESSA)

For questions about using ESSA, you can contact the author.