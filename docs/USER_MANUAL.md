# User manual

## Your account

Sign up with your email and a password of at least 12 characters. Open the link in the email, then log in. You can also continue with Google. The first time, CaseTrace asks your name. Choose it with care, because custody entries keep it for ever.

After three wrong passwords the login is locked for 15 minutes. Google login still works, and so does a new password.

## What each person can do

| Person | Can |
|---|---|
| Case lead | Add people, register evidence, write notes and reports, close, export, reopen |
| Investigator | Register evidence, write notes and reports |
| Reviewer | Read everything in the case, approve or return a report they did not write |
| Holder of an item | Hand it over, record its outcome |
| Administrator | Manage accounts. An administrator sees no case unless added to it. |

You see only cases that you belong to.

## Check a file first

The first screen is **Check a file**. You need no case.

1. Choose a file or a raw disk image (`.dd`, `.raw`, `.img`), or choose **Try a sample**. The findings appear at once. CaseTrace does not keep the file.
2. If the file matters, choose the item it comes from and then **Save as evidence**. CaseTrace stores the file, examines it again and writes both in the custody record.
3. If you have no item yet, choose **Register an item** or **Open a new case** on the same page. A line at the top reminds you of the waiting file and leads you back. Do not close or reload the page before you have saved it.

The same screen also lists all files of your cases. **Your tasks** in the menu shows what waits for you.

## From start to end

1. **Open a case.** Choose **New case**. Give a title, the letter or order that allows the work, and the people. The case number is made for you.
2. **Register evidence.** Choose **Register evidence**. There are three steps: the item, its condition and seal, and a photo. You are now its first holder.
3. **Add files.** Open the item and choose **Add file**, up to 500 MB. CaseTrace calculates the hash. For a larger file, choose the outside file form and type the hash from your tool.
4. **Examine a file.** Open the item and choose **Examine** beside the file, or check the file first and choose **Save as evidence** (see above). The page shows deleted files, files with a false name, photo details and matches with known patterns. Choose **Recover** to add a deleted file to the evidence. An alert is a hint, not a proof. **What the files tell** explains emails, browser histories, Windows logs and Office macros. **Search inside** finds words, also in deleted files.
5. **Hand it over.** Choose **Hand over**, a person and a purpose. You still hold the item until that person accepts.
6. **Answer a handover.** Open **Handovers**. Accept only when the item is in your hands and the seal is right. If not, reject it and say why.
7. **Write the report.** Fill in summary, method, limits and at least one finding, then send it for review.
8. **Review it.** A reviewer who wrote no version of the report approves it, or returns it with a comment. A returned report needs a new version.
9. **Record the outcome.** The holder of each item says whether it was returned, kept or disposed of.
10. **Close and export.** The lead opens **Close and export**. The page says what is still missing. After closing, download the signed file.

## Try the examination

The quickest way: open **Check a file** and choose **Make the demo cases** at the end of the page. You need the right to open cases. Nobody can delete these cases later.

`backend/tests/samples/usb-stick.dd` is a small invented USB stick. Add it to an item and choose **Examine**. It has two deleted files, one program with the name `holiday.jpg`, and one photo that shows where it was taken.

`backend/tests/samples/laptop.dd` is an invented laptop. It holds a phishing email and a browser history. It also holds a real public test log of Windows. Examine it, then open **Findings** on the case page. There you see one timeline of all files, and the addresses that also appear in another case of yours.

## Custody record

The case page shows each entry and says "Record is unchanged" or names the first entry that does not fit. If an entry does not fit, change nothing and tell the case lead.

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
