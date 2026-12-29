# Final defence: a 10-minute demonstration

Practise it twice with a clock. Who says which part: TO BE FILLED BY THE TEAM.

## Before you enter the room

- [ ] Docker Desktop, the server and the screens are running (`docs/INSTALLATION.md`).
- [ ] The database is fresh, `migrate`, `createcachetable` and `seed_demo` have run, and the printed password is on your paper.
- [ ] Two browser windows are open: a normal one for Sana (owner, case manager) and a private one. Ali (investigator) and Hina (forensic analyst) log in there, one after the other. Each email is the name followed by `@example.com`.
- [ ] A small picture and a small text file are on the desktop.
- [ ] The fingerprint from `make_signing_key` is on paper.
- [ ] A finished export is on the desktop, in case something fails.
- [ ] In `verifier`, `pip install -r requirements.txt` has run.

## The demonstration

The sample cases already give Sana a report to review and Hina a handover to answer. Give your new case its own title, and pick its rows.

| Minute | Show | Say |
|---|---|---|
| 0:00 | Login page | "On paper, a custody form can be changed and nobody sees it. CaseTrace makes a change visible." |
| 0:45 | Sana chooses **New case**: Ali as investigator, Hina as forensic analyst, then **Create case** | "A role belongs to one case. Only people of Sana's organization can be chosen." |
| 1:45 | Ali chooses **Register evidence**, saves a phone with the photo, then **Add file** with the text file | "The server calculates the hash, reads the file back and compares. Ali is the first holder." |
| 3:00 | Ali chooses **Hand over** to Hina, then **Send for confirmation**. Show that Ali still holds it. Hina opens **Handovers** and chooses **Yes, I received it**. | "Responsibility changes only when the receiver accepts. The lock allows only one answer." |
| 4:00 | Hina: **Write report**, **Start version 1**, **Send for review**. Sana: **Review** under **Waiting for you**, **Return with comments**, **Return report**. Hina: **Start version 2**, **Send for review**. Sana: **Approve**, **Yes, approve**. | "Nobody approves their own report. The approved PDF has its hash in the record." |
| 5:45 | Hina opens the phone and chooses **Record outcome**. Sana chooses **Close and export**, **Close case and download**, **Yes, close the case**. | "Closing is refused until every condition is met. Closing signs the record." |
| 6:45 | Run the checker with the fingerprint | "This program does not use our server or database. An outsider can run it." |
| 7:30 | **The professor changes one letter** (see below) | "Please change any letter you like." |
| 8:45 | `docs/diagrams/12_package.md` and one test run | "Rules are in services, and no service file needs another in a circle." |
| 9:30 | Limits | "It shows whether the record changed. It cannot show that a person typed the truth." |

## The professor changes one letter

1. Copy the file: `case.zip` to `changed.zip`.
2. Open `changed.zip` in 7-Zip, open `custody.json` with the built-in editor, and let the professor change one letter in a name or a seal number. Save it, and let 7-Zip update the archive.
3. Run:

   ```bash
   python verify.py changed.zip --fingerprint "<fingerprint>"
   ```

4. The checker says that `custody.json` was changed, and names the entry that is wrong.
5. Run it again on the first file. It is still correct.

If the professor asks, "What if I also recalculate the hash?", answer: "Then the next entry does not fit. If you recalculate them all, the signature does not fit. If you sign again with your own key, the fingerprint does not fit."

## If something fails

| Problem | Do this |
|---|---|
| The server does not start | Show the finished export and the checker. They need no server. |
| The email does not come | It is printed in the server window. The sample people need no email. |
| A question you cannot answer | "I do not know. I would look in ..." and name the file. Do not guess. |
