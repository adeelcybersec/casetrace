# Review of the finished project

Two AI reviewers, which had not written the code, looked at the project as strict examiners. A person has not reviewed it yet: TO BE FILLED BY THE TEAM.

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
