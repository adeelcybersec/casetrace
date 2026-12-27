# CaseTrace: project plan

## 1. Problem

A student or small forensics team often records evidence on paper and in spreadsheets. Three things go wrong:

1. Nobody can say for certain who held an item at a given time.
2. A row in a spreadsheet can be changed later, and nobody notices.
3. An outsider, such as a lawyer, has to trust the team's word.

This description is our assumption. It must be checked in an interview: `TO BE FILLED BY THE TEAM`.

## 2. Goals

| Goal | How we will know |
|---|---|
| Every item always has one known holder | The holder changes only after the receiver accepts |
| A changed record is noticed | The checker names the first entry that does not fit |
| A second person checks each report | An author cannot approve their own report |
| An outsider can check a case alone | The checker runs without CaseTrace and without internet |

CaseTrace is **tamper-evident**: it shows that a record was changed. It does not stop every change, and it does not show that the record was true in the first place.

## 3. Scope

**In version 1.0:** accounts and four roles; cases with states; evidence with photos and hashes; two-person handover with a custody record; reviewed reports; signed export and an offline checker.

**Not in version 1.0:** plots, custom settings, importing from other tools, QR codes, AI, several organisations, disk or phone imaging. Plots, settings and imports are in the backlog for release 1.1.

## 4. Feasibility study

| Question | Answer |
|---|---|
| Does it help the organisation? | Yes, if the problem in section 1 is confirmed. It replaces the evidence register, the handover form and the report sign-off sheet. |
| Can we build it with our skills and tools? | Yes. It is one Django application with a React front end. The hardest parts are the custody chain and login joining, and tested starting code exists for both. |
| Can we build it in the time? | Likely, because the scope is six features and 101 story points. We do not know our speed yet. We measure it after the first two sprints and then move low-priority stories if needed. |
| What does it cost? | The software is free to use. Hosting, email and file storage may cost money. We check the current prices before any deployment. Development needs none of them. |
| Can it work with other systems? | It needs Google only for optional login, and Cloudflare R2 only for optional storage. Without them it uses email login and a local folder. |
| Is it legal and ethical to run? | Only invented data is used. Real case data must wait until the Django 5.2 upgrade and a legal check. |

**Decision:** go ahead. The largest doubt is time, so the plan delivers working parts early.

## 5. Process we chose

We use **incremental development with Scrum-style sprints, after a short plan-driven design stage**.

- The rules for custody and permissions are known now and are costly to change later, so we design them first.
- The screens are less certain, so we test a prototype with people before building the back end.
- Each later stage adds one working part that can be shown and tested.

| Process | Main idea | Why it is not our main process |
|---|---|---|
| Waterfall | Finish each phase before the next starts | Users would see the screens only at the end, when changes cost most |
| Reuse-based (integration and configuration) | Build from existing components | We reuse Django, allauth and ReportLab, but no ready product has our handover rule |
| RUP | Phases (inception, elaboration, construction, transition) with several workflows in each | Too many documents and roles for a small team. We borrow its idea of settling the architecture early |
| Spiral | Each loop starts from the biggest risk | Needs formal risk work in every loop. We borrow the risk table in section 8 |
| Formal development | Prove the program from a mathematical model | Too costly here. We write only the handover rule in mathematics |

## 6. Sprint plan

Each stage in the build specification is one sprint. Dates and speed are `TO BE FILLED BY THE TEAM`.

| Sprint | Stage | Goal | Points |
|---|---|---|---|
| 0 | 1 Design | Approved design | not estimated |
| 1 | 2 Prototype | Every screen can be tried with sample data | 8 |
| 2 | 3 Accounts and cases | A lead can log in and open a case | 30 |
| 3 | 4 Evidence and storage | An item and its files can be registered | 18 |
| 4 | 5 Handover and custody | Two people can hand over an item | 17 |
| 5 | 6 Notes, reports and review | A report can be approved by a second person | 15 |
| 6 | 7 Export and release 1.0 | An outsider can check a closed case | 13 |
| 7 | 8 Evolution | Three change requests | estimated in stage 8 |
| 8 | 9 Review and defence | The project is reviewed and ready for the viva | not estimated |

Sprint 2 is the largest, at nearly twice the size of the next ones. If the team's measured speed is lower, split it after story US-05.

## 7. Roles

| Role | Work | Person |
|---|---|---|
| Product owner | Orders the backlog, accepts stories | `TO BE FILLED BY THE TEAM` |
| Scrum master | Runs the meetings, removes problems | `TO BE FILLED BY THE TEAM` |
| Developers | Build, test and review stories | `TO BE FILLED BY THE TEAM` |
| AI assistant | Writes drafts of code and documents, recorded in `AI_USE.md` | Claude Code |

## 8. Risks

| No. | Risk | Chance | Effect | What we do |
|---|---|---|---|---|
| R1 | We cannot explain code we did not write | High | High | Stop after each stage, viva questions, one task done by us |
| R2 | The custody chain has a mistake | Medium | High | Tests first, 50 writers at once, attack tests |
| R3 | Work takes longer than planned | Medium | High | Stories are in priority order; the lowest ones move out first |
| R4 | Joining a Google login lets a stranger in | Low | High | Only verified emails are joined; tests cover each case |
| R5 | Django 5.1 has known security problems | Certain | Medium | Invented data only, then upgrade to 5.2 in CR-02 |
| R6 | The signing key is lost or stolen | Low | High | Kept outside the database and the repository; the fingerprint is sent separately |
| R7 | R2 or Google accounts are not ready | Medium | Low | Local folder and email login work without them |
| R8 | People find the screens confusing | Medium | Medium | Prototype test with five people in stage 2 |
