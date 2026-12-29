# Release notes

These versions are on branches. Nothing is published or deployed yet. The team decides the date: TO BE FILLED BY THE TEAM.

## After 2.0 (CR-10)

- **Removed:** sign-up, "Forgot password?", every email, Google login, Cloudflare R2, the Windows installer and the Swagger page.
- **Changed:** the site administrator gives a new person their first password.
- **New:** each person can change their password in the profile.
- **For the administrator:** run `python manage.py migrate`. Files kept in R2 must be copied to the folder `MEDIA_ROOT` first.

## 1.6

- **Removed:** examination of files and disk images, recovering deleted files, the readers for emails, browser histories and Windows event logs, Hayabusa, YARA and olevba, "Check a file", the demo cases made with one click, the examination page and the findings page (CR-08). CaseTrace now manages cases, evidence, custody and reports only.
- **Changed:** the first screen is the dashboard again.
- **For the administrator:** run `python manage.py migrate`. It deletes the table of examination results.

## 1.5

- **New:** the first screen checks a file at once, without a case. Save it as evidence afterwards (CR-07).
- **New:** four samples to try with one click, and one list of events for each checked file.
- **New:** the page of a case names the next step.
- **Changed:** the dashboard is now "Your tasks" in the menu.

## 1.4

- **New:** "Examine" in the menu: add and examine a file in one step, and see all files with their alerts (CR-06).
- **New:** demo cases with invented evidence, made with one click.

## 1.3.1

- **Repaired:** the 11 problems of the third review, such as damaged files that stopped an examination, folders that were left out, and words that the search missed (`REVIEW.md`).
- **New:** the button "Examine again". Examine old files again to get the complete list.

## 1.3

- **New:** examination explains emails, browser histories, Windows event logs (with Hayabusa and Sigma rules) and Office macros (with olevba) (CR-05).
- **New:** search inside a file or disk image, one timeline for each case, and links between your cases.
- **For the administrator:** install the packages again. The Windows installer does it. Examine old files again to see the new reports.

## 1.2

- **New:** examine a file or a raw disk image, see deleted and disguised files, and recover a file as evidence (CR-04).
- **For the administrator:** install the packages again and run `python manage.py migrate`. The Windows installer does both.

## 1.1

- **New:** the receiver of an item gets one email if the handover has waited 24 hours, and the dashboard says so (CR-01).
- **Changed:** Django 5.2 and REST Framework 3.18 (CR-02).
- **New:** a Windows installer for one computer. It needs Docker Desktop. See `INSTALLATION.md`.
- **For the administrator:** install the packages again, run `python manage.py migrate`, and run `python manage.py send_reminders` every hour.

## 1.0

- Accounts with email or Google, and a lock after three wrong passwords
- Cases with people and roles
- Evidence with photos, files and hashes
- Handovers that need the receiver's answer
- A custody record chained by hashes and signed at approval and closing
- Reports in versions, with review by another person and a PDF
- A signed export and a separate checker

**Known limits**

- The PDF shows Latin letters only.
- An item stays with its holder even if the holder's account is disabled. Moving it is planned for a later release.
- Google login and Cloudflare R2 were tested only with stand-ins, not with real accounts.
- Edge, Firefox and Android were not tried yet.
