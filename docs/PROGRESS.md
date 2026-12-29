# Progress

The team wrote on 2026-12-27: "implement it according to our design and give me complete ready". The stages after 2 are therefore done without stopping, and the prototype test stays open.

Tick a box only when the work meets section 13 of `BUILD_SPEC.md`. After an interruption, continue from the first box without a tick.

## Stage 1: plan and design

- [x] `00_PROJECT_PLAN.md`
- [x] `01_SRS.md`
- [x] `02_DESIGN.md`
- [x] `diagrams/`
- [x] `05_SECURITY.md`
- [x] `COURSE_MAP.md`
- [x] `BACKLOG.md`
- [x] `DEFENCE_1.md`
- [x] `CLAUDE.md`, `DECISIONS.md`, `AI_USE.md`
- [x] Own check: requirements, tests, names and scope agree in every file
- [x] The team replied `approved`

## Stage 2: front-end prototype

- [x] US-01 Try the screens
- [x] Prototyping plan (`PROTOTYPE_TEST.md`) and empty evaluation form
- [x] Blank sprint review and retrospective forms in `templates/`
- [ ] Prototype test with five people: `TO BE FILLED BY THE TEAM`
- [ ] Screens and design documents changed to match the results

## Stage 3: accounts and cases

- [x] Set up Django, PostgreSQL, CI and the pre-commit hook
- [x] `06_TEST_REPORT.md` started, then filled in every later stage from real runs
- [x] Secure pull request checklist and coding standard in `templates/`
- [x] US-02 Sign up and log in
- [x] US-03 Log in with Google
- [x] US-04 Lock password guessing
- [x] US-05 Manage accounts
- [x] US-09 Keep a custody chain
- [x] US-06 Open a case
- [x] US-07 Add people and control access
- [x] US-08 Find my cases
- [x] `GOOGLE_SETUP.md`
- [x] Safe demonstration in `demos/`

## Stage 4: evidence and storage

- [x] US-10 Register an item
- [x] US-11 Add a file
- [x] US-12 Record an outside file
- [x] US-13 Check a file
- [x] US-14 Keep files private
- [x] `R2_SETUP.md`

## Stage 5: handover and custody

- [x] US-15 Send an item
- [x] US-16 Accept an item
- [x] US-17 Reject or cancel
- [x] US-18 Read and check the record
- [x] US-19 See my tasks
- [x] US-20 Record the outcome

## Stage 6: notes, reports and review

- [x] US-21 Write notes
- [x] US-22 Write a report
- [x] US-24 Sign checkpoints
- [x] US-23 Review a report

## Stage 7: export, checker and release 1.0

- [x] US-25 Close and reopen
- [x] US-26 Export a case
- [x] US-27 Check the file
- [x] Full story test and attack tests
- [x] `seed_demo` command
- [x] README, user manual, installation guide and release notes

## Stage 8: evolution

- [x] Change request form in `templates/`
- [x] CR-01 Remind the receiver after 24 hours
- [x] CR-02 Upgrade to Django 5.2 and Django REST Framework 3.18
- [x] CR-03 Emergency repair exercise
- [x] One page on the old paper and Excel system, marked as an assumption

## Stage 9: review and defence pack

- [x] `REVIEW.md`, with every critical, high and medium problem fixed
- [x] Second review
- [x] `DEFENCE_FINAL.md`
- [x] `VIVA.md`
- [x] `CODE_TOUR.md`
- [x] `LEARNING_TASKS.md`
- [x] `templates/` complete
- [x] `REUSE_GUIDE.md`

## Release 1.2

- [x] CR-04 Examine disk images and recover deleted files

## Release 1.3

- [x] CR-05 Run known forensic tools and join their findings

## Release 1.4

- [x] CR-06 Make the examination easy to find

## Release 1.5

- [x] CR-07 Check a file first, choose the case later

## Release 1.6

- [x] CR-08 Remove the examination tools and keep case management
- [x] Bring the documents listed in CR-08 "Still to do" in line with the code

## Release 2.0 (CR-09: case management)

- [x] Roles: case manager, investigator, forensic analyst
- [x] Case description, category, priority, search and filter; evidence categories
- [x] Investigation tasks
- [x] Audit log and its screen
- [x] Dashboard counts, toasts, confirmations, profile page
- [x] Invented data: `seed_demo --many`
- [x] Two full organizations with every role: `seed_organizations`, and the files for hosting on Railway
- [x] Phone, tablet and desktop layouts: menu button, tables as cards, readable chart
- [x] Findings in the PDF; documents and diagrams in line with the code
- [ ] Tasks in the PDF and in `seed_demo`

## CR-10: remove what is not used or does not work

- [x] Sign-up, password reset, emails and reminders; first password by the administrator; password change in the profile
- [x] Google login, Cloudflare R2, the Windows installer and Swagger
- [x] Documents and diagrams in line with the code
