# Review of the finished project

Three AI reviews by reviewers that had not written the code looked at the project as strict examiners. A person has not reviewed it yet: TO BE FILLED BY THE TEAM.

**Note, 2026-12-29.** This is a record of past reviews. Later, CR-08 removed the code of the third and fourth reviews, and CR-09 renamed the case lead to case manager. No review of CR-08 or CR-09 is recorded here.

"Ran" means that the reviewer made the fault happen. "Read" means that it was found by reading only.

## First review: the code

One high, ten medium and nine low problems. All 20 were repaired. The tests for the server and the checker are in `backend/tests/test_review_faults.py`, and their numbers are the numbers below. They were run before the repair, and they failed.

| No. | Severity | File | Problem | Repair | Found |
|---|---|---|---|---|---|
| 1 | High | `export/checkpoints.py`, `verifier/verify.py` | A technician could add a correct entry after the closing of a case, and nobody noticed | Only a reopening entry may follow a closing, and an export must end with one | Ran |
| 2 | Medium | `verifier/verify.py` | A real export of another case passed every check, and the checker did not name the case | The checker prints the case number and the export time | Ran |
| 3 | Medium | `export/services.py`, `reports/services.py` | A change in only the evidence tables was signed into the export and the PDF | The full check compares the tables with the entries | Ran |
| 4 | Medium | `verifier/verify.py` | A changed letter in the name of a part did not name the entry | The names of the parts are checked for each entry | Ran |
| 5 | Medium | `verifier/verify.py` | A damaged ZIP stopped the checker with a program error | It gives a plain sentence | Ran |
| 6 | Medium | `config/settings.py` | Many failed logins could push the lock of an account out of the cache | The cache holds 100,000 rows | Ran |
| 7 | Medium | `config/urls.py` | A logged-in Google user could set a password without an emailed link | These addresses are closed | Ran |
| 8 | Medium | `evidence/services.py` | The review page failed when a file entry had been changed | It opens and shows both checks as failed | Ran |
| 9 | Medium | `custody/handovers.py` | One failed email stopped all reminders | The others are sent, and the failed one is tried again | Ran |
| 10 | Medium | `HandoversPage.tsx` | A late rejection showed no message | The message is shown | Read |
| 11 | Medium | `index.css` | The yellow focus ring was hard to see on white | A dark ring lies around it | Calculated |
| 12 | Low | `RegisterPage.tsx` | A refused field in an earlier step was hidden | The form goes back to that step | Read |
| 13 | Low | `cases/views.py`, `accounts/views.py` | A zero byte in a search gave 500 | It gives 400 | Ran |
| 14 | Low | `config/errors.py` | A very long text gave 500 | It gives 400 | Ran |
| 15 | Low | `format.ts` | Custody times had no year and no time zone | Both are shown | Read |
| 16 | Low | `reports/pdf.py` | The PDF did not say that a person had typed a hash | It says so | Read |
| 17 | Low | `export/signing.py` | Another user of the server could read the new key for a moment | The file is private from the start | Read |
| 18 | Low | `http.ts`, `accounts.ts` | Without a connection, the login showed no message | The message is shown | Read |
| 19 | Low | `tests/test_export.py` | The test about the key looked only at field names | It searches every table for the key | Read |
| 20 | Low | `requirements-app.txt` | Pillow was used but not listed | It is listed | Read |

Numbers 11, 17 and 20 have no automatic test. Number 6 has a test of the setting only, because filling the cache would be slow.

## Second review: the repairs and the documents

It found no false alarm: a renamed holder, rejected and cancelled handovers, an outside file, and a reopened case were all accepted. It found two high, two medium and two low problems in the code. The tests are in `backend/tests/test_second_review.py`, and 11 of the 14 failed before the repair. The other three protect what already worked.

| No. | Severity | File | Problem | Repair | Found |
|---|---|---|---|---|---|
| 21 | High | `verifier/verify.py` | Text inside a false export could print its own "RESULT: The record is unchanged" | Text from the file is printed without control characters, and the case is named only when the signature is correct | Ran |
| 22 | High | `export/comparison.py`, `cases/services.py` | A changed case number, title or authority was signed | The full check compares them with the first entry, and the checker compares the number | Ran |
| 23 | Medium | `verifier/verify.py` | Some changed letters in the key, or strange JSON, stopped the checker with a program error | It gives a plain sentence | Ran |
| 24 | Medium | Documents | We did not say that a false entry can be added after the last checkpoint and is then signed | `05_SECURITY.md`, `02_DESIGN.md` and `VIVA.md` say it. This is a limit of the design, not repaired | Ran |
| 25 | Low | `export/comparison.py` | A false handover entry with a wrong shape gave 500 | The page opens and shows the problem | Ran |
| 26 | Low | `config/errors.py` | Too many form fields gave 500 | It gives 400 | Ran |

It also found 13 mistakes in the documents, such as three wrong arrows in the package diagram and a missing setting in the installation guide. All were corrected.

**Not reviewed by anyone yet:** the repairs of this second review. They have tests, but no third reviewer has read them. Real Google login, R2 and email were also not tried.

## Third review: CR-04 and CR-05

*2026-12-29: CR-08 removed this code and `test_hostile_files.py`. The table is history.*

A separate AI reviewer read the examination code before the merge and asked for changes. It found four high, five medium and two low problems. The tests are in `backend/tests/test_hostile_files.py`. Nearly all of them failed on the old code, some only because they use new function names.

| No. | Severity | File | Problem | Repair | Found |
|---|---|---|---|---|---|
| 27 | High | `examiner/examine.py` | One damaged ZIP or one very large photo stopped the examination of the whole disk | An error in one file gives a note for that file only | Ran |
| 28 | High | `examiner/examine.py` | Folders such as `$RECYCLE.BIN`, or with the name `..` and a space, were left out without a word | Only the files of NTFS itself are hidden. Folders that cannot be read are counted on the page | Ran |
| 29 | High | `examiner/read_events.py`, `timeline.py` | A false time in a log broke the Findings page of the case for ever | A false time becomes empty, and the timeline skips old false times | Ran |
| 30 | High | `examiner/examine.py` | The search missed words in Arabic, Urdu, Cyrillic and with letters such as Ü | Each letter is searched in both forms and both encodings | Ran |
| 31 | Medium | `examiner/read_events.py`, `read_browser.py` | One damaged event or address hid a whole log or history | The others are shown, and damaged events are counted | Ran |
| 32 | Medium | `examination.py` | After the time limit, Hayabusa went on, and a copy of a log stayed on the server | All programs are stopped together, and their files lie beside the copy, which is removed | Ran in part |
| 33 | Medium | `read_browser.py`, `examination.py` | A small file could use much time and memory, and many examinations could stop the site | A limit for time, memory and events, and two examinations at a time | Ran in part |
| 34 | Medium | `examiner/read_email.py` | Coded headers hid signs of phishing | They are decoded first | Ran |
| 35 | Medium | `examiner/examine.py` | A deleted name could show the content of another file | It says that the place now belongs to a file in use, which may be the same file with a new name | Read |
| 36 | Low | `FileCard.tsx` | An old examination could not be made again | The button "Examine again" | Read |
| 37 | Low | `examiner/run_tools.py` | Our alerts disappeared also when no shared rule replaced them | Only an alert with the same technique is replaced | Ran |

The same reviewer then checked the repairs and asked for three small changes: one time limit for all files of an image together, a more careful sentence in number 35, and the recovery of a file whose name has only dots and spaces. They are done and tested, but nobody has read these last changes again.

## Fourth review: CR-06 and CR-07

*2026-12-29: CR-08 removed the screens and examination code named below. Some files, such as `CasePage.tsx`, remain.*

A separate AI agent read the changes of releases 1.4 and 1.5 on 2026-12-28, before release 1.5. It asked for changes. "Ran" means that a test proves the repair.

| No. | Level | Where | Problem | Repair | Proof |
|---|---|---|---|---|---|
| 38 | High | `api/evidence.ts`, `CheckedFile.tsx` | If the file was saved but its examination failed, a second click added the same evidence twice, for ever | The page goes to the item and says that the file is saved. While it saves, no page offers to save it again | Ran |
| 39 | Medium | `overview.py` | "Examine" was shown to reviewers and in closed cases, where it is refused | The server says where a person may examine | Ran |
| 40 | Medium | `ResultView.tsx` | A file that could not be read got a green tick | The tick is shown only when everything was read | Ran |
| 41 | Medium | `demo.py` | A busy examiner left half of a demo, which nobody can delete | The demo is always whole, and the page names files that are not examined | Ran |
| 42 | Medium | `views.py` | One person could keep the examiner busy | Repaired in part: at most 10 checks in a minute for each person. Slow files can still fill both places. This and the disk use are named in `changes/CR-07.md` | Ran |
| 43 | Medium | `CasePage.tsx` | "Next step" could lead to an item without a file, or stay the same for ever with outside files | It leads to the item that has the file, or to the report | Ran |
| 44 | Low | `CasePage.tsx`, `CheckedFile.tsx` | Two sentences told people to do what they cannot do | New sentences | Read |
| 45 | Low | `CheckedFile.tsx` | Screen readers were not told that the result is ready | The heading of the result gets the focus | Read |
| 46 | Low | `CR-06.md`, `BACKLOG.md` | "Every kind of finding" was false, because the demo has no Office file | "Many kinds" | Read |

The same reviewer then read the repairs and approved them. It asked for more careful sentences about number 42 and two messages, and they are changed.
