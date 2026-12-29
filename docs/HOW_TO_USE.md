# How to use CaseTrace

This guide covers the screens as they are after CR-09: organizations, roles, cases, evidence, tasks, reports and notifications. All data in the demonstration is invented.

## 1. Start it

| Where | Command |
|---|---|
| root | `docker compose up -d` (PostgreSQL) |
| `backend` | `..\.venv\Scripts\python.exe manage.py migrate` |
| `backend` | `..\.venv\Scripts\python.exe manage.py runserver` |
| `frontend` | `npm run dev` |

Open http://localhost:5173. While developing, the Swagger page is at http://localhost:8000/api/docs/ for a logged-in site administrator.

## 2. Who is who

There are three levels. Each one is set in a different place.

### Site administrator

Made with `python manage.py createsuperuser`. Runs the site, not a team: belongs to no organization and cannot open any case.

- **Users**: add an account, correct a name, switch an account off.
- **Audit log**: who did what, and when, on the whole site.
- **Swagger** at `/api/docs/`.

### Roles in an organization

Set by the owner on the **Organization** screen.

| Role | Can do |
|---|---|
| **Owner** | Made with the organization, and only one. Invites people, accepts or refuses requests to join, and gives each member a role. Sees members' emails. Opens cases. |
| **Case manager** | Opens cases and becomes their case manager. |
| **Team member** | Works in the cases they are added to. Cannot open a case. |

### Roles in a case

Set by the case manager when opening the case, or later under **Team**.

| Role | Can do |
|---|---|
| **Case manager** | Adds members, registers evidence, gives tasks, approves or returns the report, closes the case and downloads the signed file. |
| **Investigator** | Registers evidence, adds files and notes, gives and works on tasks, writes and sends the report, hands items over. |
| **Forensic analyst** | Adds files and notes, checks hashes, works on their tasks, writes and sends the report, receives handovers. Does not register evidence. |

One person can be an investigator in one case and an analyst in another. Nobody can review a report they wrote.

## 3. Join or make an organization

A new person signs up, confirms the email link and gives their name. Without an organization, the only screens are **Join your team**, **Profile** and **Notifications**. On **Join your team** there are three ways in:

1. **Make your own organization.** You become its owner.
2. **Ask to join** an organization from the list. The list shows names only. Its owner gets a notice and accepts with a role, or refuses.
3. **Accept an invitation.** If an owner invited you, the invitation is on this screen and on the dashboard, with **Accept** and **Decline**.

When you join one organization, your other waiting requests are cancelled. A person is in one organization only.

The owner invites people from **Organization**, then **Invite a person**. The person must have signed up first.

## 4. A case from start to end

1. **Case manager:** Cases, then **New case**. Enter the title, the letter or order that allows it, category, priority, investigators and analysts. Only people of your own organization can be chosen.
2. **Investigator:** **Register evidence**, in three steps: item details, photo, then confirm.
3. **Anyone in the case:** add files to an item. CaseTrace records the SHA-256 hash.
4. **Case manager or investigator:** give **tasks** with a deadline. The person doing the task moves it to In progress or Done and records the method and tool.
5. **Holder of an item:** **Hand over** the item to another member. The receiver accepts or rejects it under **Handovers**.
6. **Investigator or analyst:** **Write report**, then send it for review.
7. **Case manager:** approve it, or return it with a comment.
8. **Case manager:** **Close case and download** the signed file. Anyone can check it with `verifier/verify.py`.

Every step adds an entry to the custody timeline on the case page. Each entry is linked to the one before it by a hash, so a change can be noticed (tamper-evident).

## 5. Notifications

You get a notice when:

- someone gives you a task
- you are added to a case
- an item is being handed to you
- a report waits for your review, or your report is returned or approved
- someone asks to join your organization (owner only), or answers your invitation
- an owner invites you, or answers your request

The **bell** shows the number of unread notices and the newest five. Click a notice to open its screen. **Mark all as read** clears them. **View all notifications** opens the notifications page, which has pages, an **Unread** filter, check boxes and **Mark selected as read**. New notices also pop up as toasts at the bottom right. More than five stack, with "+N more".

**Profile**, then **Email notifications**, turns the emails on or off. The bell shows every notice either way.

## 6. Email (SMTP)

Without SMTP settings, emails are printed in the Django terminal. To send real emails, put these lines in `.env` and restart the server:

```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your.address@gmail.com
EMAIL_HOST_PASSWORD=<an app password, not your normal password>
DEFAULT_FROM_EMAIL=CaseTrace <your.address@gmail.com>
```

For Gmail, turn on 2-step verification, then make an app password at Google Account, Security, App passwords. `EMAIL_VERIFICATION=off` skips the email link while developing. Remove that line, or set any other value, to require it.

## 7. Invented data for a demonstration

| Command (in `backend`) | What it adds |
|---|---|
| `python manage.py seed_demo` | Sana (owner), Ali, Bilal, Hina and Omar (site administrator), with three cases |
| `python manage.py seed_demo --many` | Usman, Ayesha, Fatima and 29 cases over the last year, for the charts |
| `python manage.py seed_demo --many --for <email>` | The same, with that person in the cases. They must have signed up and must not be in another organization |

The command prints the password of the people it makes.

## 8. Still to be checked by the team

Click through every screen in a browser, as each role: `TO BE FILLED BY THE TEAM`.
