# Product backlog

The stories are in priority order, which is also the build order. **Must** means release 1.0 fails without it. **Should** means the release is much weaker without it.

Points compare size, not hours: 2 is small, 3 is medium, 5 is large, 8 is very large. These are first estimates. The team should discuss them together: `TO BE FILLED BY THE TEAM`.

A story is finished only when it meets section 13 of `BUILD_SPEC.md`.

**Note, 2026-12-29.** CR-09 renamed two roles: "case lead" is now the case manager, and "reviewer" is now the forensic analyst. The case manager approves or returns reports. The older stories below keep their first words.

## Release 1.0

### Stage 2: prototype

**US-01 Try the screens** (Must, 8). As a team member, I want to try every screen with sample data, so that problems are found before the back end is built.
- Every screen in `02_DESIGN.md` section 7 opens and has loading, empty and error views.
- Each screen works at phone width and by keyboard.

### Stage 3: accounts and cases

**US-02 Sign up and log in** (Must, 5). As a team member, I want to log in with my email and password, so that my work is saved under my name.
- An 11-character password is refused; 12 is accepted.
- I cannot log in before I open the link in the email.
- I am asked for my name before I can join a case.
- `Ali@Example.com` and `ali@example.com` are the same account.

**US-03 Log in with Google** (Must, 5). As a team member, I want to use Google, so that I need no extra password.
- My verified account is joined and its password still works.
- A password set before the email was verified is removed.
- An unverified Google email is never joined.
- Signing up again with the same email never makes a second account.

**US-04 Lock password guessing** (Must, 2). As a team member, I want password guessing to be stopped, so that a stranger cannot get in.
- Two wrong passwords do not lock the email. The third does.
- During the lock even the right password is refused.

**US-05 Manage accounts** (Must, 3). As an administrator, I want to add, edit and disable accounts, so that only the right people can use the system.
- A disabled person cannot log in, and their open session stops working.
- There is no delete action.
- I cannot disable my own account.

**US-09 Keep a custody chain** (Must, 5). As a case lead, I want each event to be numbered and linked, so that a change can be noticed. *Built before US-06, because opening a case writes entry 1.*
- Fifty writers at the same moment make one chain with no gaps.
- The database refuses to change or delete an entry.

**US-06 Open a case** (Must, 3). As a person allowed to open cases, I want to open one, so that work can start.
- I become its lead, and it gets a number such as CT-2026-0001.
- Without the permission I am refused.

**US-07 Add people and control access** (Must, 5). As a case lead, I want to give each person a role, so that they can do only their own part.
- The case moves from Draft to Open with its first investigator.
- An outsider gets 404 for every address of the case.
- A member without the right role gets 403.

**US-08 Find my cases** (Should, 2). As a team member, I want to search my cases, so that I find one quickly.
- Search works by number and title. Serial number is added with US-10.
- Cases I do not belong to never appear.

### Stage 4: evidence and storage

**US-10 Register an item** (Must, 5). As an investigator, I want to register an item with a photo, so that its first state is recorded.
- I become its first holder.
- The case search finds its serial number.
- A photo that is not JPEG or PNG, or is over 15 MB, is refused.

**US-11 Add a file** (Must, 5). As an investigator, I want to upload a file, so that its hash is recorded.
- An empty file is refused; 1 byte and the exact limit are accepted; the limit plus 1 byte is refused.
- If the stored copy differs from the upload, nothing is saved.

**US-12 Record an outside file** (Must, 2). As an investigator, I want to type the hash of a large image, so that it is still on record.
- The screen says that a person typed it and CaseTrace did not calculate it.
- Text that is not 64 hexadecimal characters is refused.

**US-13 Check a file** (Must, 3). As a case member, I want to check a file's hash, so that I know whether it changed.
- The file is compared with its first custody entry.
- A changed file is shown as changed, and the result is recorded.

**US-14 Keep files private** (Must, 3). As a case lead, I want files to stay private, so that a leaked link is of little use.
- A link stops working after 60 seconds.
- R2 and the local folder behave the same way.

### Stage 5: handover and custody

**US-15 Send an item** (Must, 3). As the holder, I want to send an item to another member, so that they can work on it.
- Only the holder can send. A second pending handover is refused.
- I still hold the item while it waits.

**US-16 Accept an item** (Must, 5). As the receiver, I want to accept only what I received, so that I am not responsible for something I do not have.
- The holder and the custody entry are saved together or not at all.
- A double click, or two accepts at the same moment, makes one entry.

**US-17 Reject or cancel** (Must, 2). As the receiver or sender, I want to stop a wrong handover, so that the holder stays correct.
- A rejection needs a reason. Only the sender can cancel.
- The holder does not change.

**US-18 Read and check the record** (Must, 3). As a case member, I want to see the custody record and its check, so that I can trust it.
- The page says "Record is unchanged" or names the first wrong entry.
- After US-24 it also checks the signed checkpoints.

**US-19 See my tasks** (Should, 2). As a team member, I want to see what is waiting for me, so that nothing is forgotten.
- It lists handovers to answer. Report tasks are added with US-23.
- It never shows another person's tasks.

**US-20 Record the outcome** (Must, 2). As the holder, I want to record what finally happened to an item, so that the case can be closed.
- The outcome is returned, kept or disposed of.
- It is refused while a handover is pending, and it cannot be changed.

### Stage 6: notes, reports and review

**US-21 Write notes** (Should, 2). As an investigator, I want to add notes, so that my findings are not lost.
- A note shows its writer and time, and cannot be edited.

**US-22 Write a report** (Must, 5). As an investigator, I want to write a report in versions, so that earlier versions are kept.
- A report without a summary, method, limits or finding cannot be sent.
- An approved or returned version cannot be changed. New work makes a new version.

**US-24 Sign checkpoints** (Must, 3). As a case lead, I want the chain to be signed at key moments, so that a chain rebuilt in the database is noticed.
- A checkpoint can be made and checked. US-23 uses it at approval, and US-25 at closing.
- A chain rebuilt after a checkpoint no longer matches it.

**US-23 Review a report** (Must, 5). As a reviewer, I want to approve or return a report, so that a second person has checked it.
- An author cannot approve or return their own report.
- A return needs a comment and moves the case back to Open.
- Approval makes a PDF, and its hash is in the custody record.

### Stage 7: export, checker and release

**US-25 Close and reopen** (Must, 3). As a case lead, I want to close a finished case, so that its record is final.
- Closing is refused until every condition is met, and the screen says which one is missing.
- Reopening needs a reason.

**US-26 Export a case** (Must, 5). As a case lead, I want a signed file, so that an outsider can check the case.
- The ZIP holds exactly the files listed in `02_DESIGN.md` section 6.
- Only the lead of a closed case can download it.

**US-27 Check the file** (Must, 5). As a lawyer, I want to check the file on my own computer, so that I need not trust the team.
- One changed letter is found, and the first entry that does not fit is named.
- A changed exhibit, outcome or report is found.
- Without a fingerprint, I am warned that the key was not checked.

**Total: 27 stories, 101 points.**

## Release 1.1

**US-28 Remind the receiver** (Should, 2). As a sender, I want the receiver to be reminded, so that my item does not wait for ever. Added by CR-01.
- After 24 hours the receiver gets one email, and never a second one for the same handover.
- The email holds no title, item or name.
- The dashboard says that the handover is late.

## Release 1.2

*Removed by CR-08 on 2026-12-29 (release 1.6). Kept here as history; this screen and code no longer exist.*

**US-29 Examine a disk image** (Should, 8). As an investigator, I want to look inside a disk image, so that I find deleted and disguised files. Added by CR-04.
- Deleted files are listed and marked.
- A program with the name of a photo gives an alert.
- A recovered file becomes new evidence with its own hash.
- A changed result is noticed.

## Release 1.3

*Removed by CR-08 on 2026-12-29 (release 1.6). Kept here as history; this screen and code no longer exist.*

**US-30 Understand what files tell** (Should, 8). As an investigator, I want known tools to read emails, histories, logs and macros, so that I see signs of an attack quickly. Added by CR-05.
- A phishing email shows each sign in a sentence.
- A Windows log is compared with Sigma rules.
- Damaged files do not stop the examination.
- A word is also found in a deleted file.

**US-31 See the whole case** (Should, 5). As an investigator, I want one timeline and links to my other cases, so that I see what happened and what belongs together. Added by CR-05.
- All examined files are in one list, in the order of time.
- A link shows only cases that I belong to.

## Release 1.4

*Removed by CR-08 on 2026-12-29 (release 1.6). Kept here as history; this screen and code no longer exist.*

**US-32 Find the examination quickly** (Should, 3). As an investigator, I want one place for all examinations, so that I do not search for a button. Added by CR-06.
- The menu has "Examine".
- One step adds a file and examines it.
- Demo cases show many kinds of findings.

## Release 1.5

*Removed by CR-08 on 2026-12-29 (release 1.6). Kept here as history; this screen and code no longer exist.*

**US-33 Check a file at once** (Must, 5). As an investigator, I want to check a file before I open a case, so that I know whether a case is needed. Added by CR-07.
- The first screen takes a file and shows its findings.
- Nothing is saved until I choose an item.
- If I have no case or item, the page leads me to the form, and my file waits.

## Release 1.6

CR-08 removed US-29 to US-33, so that CaseTrace does case management only. It is a change of scope, so it has no story.

## Release 2.0

Added by CR-09 (`changes/CR-09.md`). Points and priority for these stories: `TO BE FILLED BY THE TEAM`.

**US-34 Work by role.** As a case manager, I want investigators and forensic analysts, so that each person does their own part.
- A forensic analyst cannot register evidence.
- The case manager approves or returns the report, and does not write it.

**US-35 Describe and find cases.** As a team member, I want a category and a priority on each case, so that I find the urgent ones.
- The case list filters by state, category and priority.
- An unknown filter value is refused.

**US-36 Plan the work.** As a case manager or investigator, I want to give tasks with a deadline, so that the work is shared.
- A task goes only to an investigator or analyst of the case.
- Only that person or the case manager can change it.
- A task of a case that is not open cannot change.

**US-37 See what happened.** As an administrator, I want an audit log, so that I see who did what.
- Custody entries, tasks, logins and logouts are in the log.
- Only an administrator reads all of it. A member sees recent entries of their own cases on the dashboard. Also, no address changes it.

**US-38 See my work at a glance.** As a team member, I want a dashboard with figures, so that I know what waits for me.
- Every number comes from the cases I belong to.

**US-39 Find evidence.** As a team member, I want one list of items, so that I need not open each case.
- The list holds only items of my cases, with search and a type filter.

**US-40 Keep teams apart.** As an organization owner, I want my own organization, so that no other team sees our cases.
- A person belongs to one organization only.
- A person joins by asking or by an invitation.
- Only the owner answers requests, changes roles and sees members' emails.

**US-41 Be told.** As a team member, I want notices, so that I do not miss a task, a handover or a review.
- A notice is shown under the bell and on the notifications page.
- I can turn the emails off in my profile.

Not planned in detail:

- Importing from other tools
- Moving an item whose holder's account was disabled

Release 1.0 is followed by three change requests in stage 8. CR-01 became US-28. CR-02 is technical work, and CR-03 is an exercise, so they have no story.
