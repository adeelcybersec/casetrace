# User manual

## Your account

Sign up with your email and a password of at least 12 characters. Open the link in the email, then log in. The first time, CaseTrace asks your name. Choose it with care, because custody entries keep it for ever. The **Continue with Google** button is switched off until the team sets up Google login.

After three wrong passwords the login is locked for 15 minutes. **Forgot password?** lets you set a new one.

On a small screen, the **Menu** button opens the menu, and tables are shown as cards.

## Your organization

You work inside one organization, and only its people can see its cases. On **Join your team**, make your own organization, ask to join one, or accept an invitation. The owner invites people and gives each one the role **Case manager** or **Team member** on the **Organization** screen. The owner and case managers can open cases.

## What each person in a case can do

| Person | Can |
|---|---|
| Case manager | Add people, register evidence, add files and notes, give tasks, approve or return the report, close, export, reopen |
| Investigator | Register evidence, add files and notes, give and work on tasks, write the report |
| Forensic analyst | Add files and notes, check hashes, work on their tasks, write the report |
| Holder of an item | Hand it over, record its outcome |
| Administrator of the site | Manage accounts and read the audit log. An administrator sees no case. |

You see only cases that you belong to.

## The screens

- **Dashboard:** figures and charts about your cases, **Waiting for you**, **My cases**, **Upcoming tasks** and **Recent activity**.
- **Cases:** search by number, title or serial number, and filter by state, category and priority.
- **Evidence items:** the items of all your cases, with search and a type filter.
- **Handovers:** items that wait for your answer.
- **Notifications:** the bell shows the newest notices. **Mark all as read** clears them.
- **Profile:** turn **Email notifications** on or off.

## From start to end

1. **Open a case.** The case manager chooses **New case**, gives a title, the letter or order that allows the work, a category, a priority, investigators and forensic analysts, then **Create case**. The case number is made for you. A case without an investigator stays a draft.
2. **Register evidence.** An investigator or the case manager chooses **Register evidence**. There are three steps: the item, its condition and seal, and a photo. Finish with **Save evidence**. You are now its first holder.
3. **Add files.** Open the item and choose **Add file**, up to 500 MB. CaseTrace calculates the hash. For a larger file, choose **Record outside file** and type the hash from your tool. **Check the file now** compares a stored file with its first hash.
4. **Plan the work.** On the case page, **Give a task** to an investigator or analyst with a priority and a deadline. That person chooses **Update** and records the status, method and tool.
5. **Hand it over.** Choose **Hand over**, a person and a purpose, then **Send for confirmation**. You still hold the item until that person accepts.
6. **Answer a handover.** Open **Handovers**. Choose **Yes, I received it** only when the item is in your hands and the seal is right. If not, choose **No, reject** and say why.
7. **Write the report.** An investigator or analyst chooses **Write report** and **Start version 1**, fills in summary, method, limits and at least one finding, then **Send for review**.
8. **Review it.** The case manager opens it from **Waiting for you**, then chooses **Approve** or **Return with comments**. A returned report needs a new version.
9. **Record the outcome.** The holder of each item chooses **Record outcome**: returned, kept or disposed of.
10. **Close and export.** The case manager chooses **Close and export**. The page says what is still missing. **Close case and download** closes the case and gives the signed file.

## Custody record

The case page shows each entry and says "Record is unchanged" or names the first entry that does not fit. If an entry does not fit, change nothing and tell the case manager.

## For an outsider who checks the file

1. Ask the case team for the **fingerprint** by phone or on paper. Do not take it from the file.
2. Install Python 3.12. In the folder `verifier`, run `pip install -r requirements.txt`.
3. Run `python verify.py case.zip --fingerprint "<fingerprint>"`.
4. Read the first lines. Check that the case number and the export time are the ones the team told you.
5. Read the last lines. "The record is unchanged" means that nothing changed after CaseTrace signed it. It does not prove that the record is true.

## Words you may see

| Message | Meaning |
|---|---|
| This page does not exist | It does not exist, or you do not belong to its case |
| A reference number | Give it to the administrator, who can find the problem in the log |
| Waiting more than 24 hours | Someone sent you an item and you have not answered |
