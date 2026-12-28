# Release notes

These versions are on branches. Nothing is published or deployed yet. The team decides the date: TO BE FILLED BY THE TEAM.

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
