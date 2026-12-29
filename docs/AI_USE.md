# Use of AI

This is a plain record of what an AI assistant produced and what the team changed. The team follows the professor's rules on AI use.

**Tool:** Claude Code, by Anthropic.

## What the AI produced

| Stage | The team gave | The AI produced |
|---|---|---|
| 1 | `BUILD_SPEC.md` and the approved screens in `reference/screens` | First drafts of the project plan, SRS, design, 13 diagrams, security document, course map, backlog, first defence, decisions, progress list, this file and `CLAUDE.md` |
| 2 | `approved`, and the approved screens | All of `frontend/`, the plan and empty forms in `PROTOTYPE_TEST.md`, and two empty sprint forms in `templates/` |

In stage 1 the AI also:

- read part of the source code of django-allauth, to learn how its login lock works
- chose the details listed in `DECISIONS.md`
- used a separate AI reviewer to look for faults in the design, and corrected what it found
- made the first estimates in `BACKLOG.md`, which the team has not yet discussed

In stage 2 the AI opened every main screen in headless Chrome at two widths and ran the whole story through the screens. This does not replace the test with five people.

In stages 3 to 9 the team asked the AI to do all remaining stages without stopping. The AI wrote nearly all of the code, tests and documents of these stages. It ran the tests and the security tools, drove the whole story through the real screens in headless Chrome, and measured the speed on one computer. A separate AI reviewer, which had not written the code, looked for faults (`REVIEW.md`).

After stage 9 the AI also made the Windows installer and CR-04, the examination of disk images. It chose the tools for CR-04 after the project owner asked for something that real laboratories use. It did the same for CR-05, which runs Hayabusa and olevba and joins the findings. The AI searched the web to see what known programs offer.

On 2026-12-29 the AI set up a local copy to run: it installed the front-end packages, made `.env`, ran PostgreSQL in Docker on port 5433 because another PostgreSQL already used 5432, and hid the "Continue with Google" button (D-73). The same day, at the project owner's request, it removed the examination tools of CR-04 to CR-07 (CR-08) and ran all the checks again. Then it did stories 1 to 5 of CR-09 (roles, case details, tasks, audit log, dark dashboard) and wrote the invented data of `seed_demo --many`.

This means that the team has not yet read most of the code. Before the defence, each member should follow `CODE_TOUR.md`, do some of `LEARNING_TASKS.md`, and fill in the two tables below.

No application code was written in stage 1. No interview, user test or measurement was done, and none is claimed.

## What we changed

`TO BE FILLED BY THE TEAM`

| Date | File | What we changed | Why | Who |
|---|---|---|---|---|
| | | | | |

## What we checked and can explain

`TO BE FILLED BY THE TEAM`

| File | Read by | Can explain it without notes? |
|---|---|---|
| | | |

On 2026-12-29 Claude also added, at the team's request: organizations with join requests and invitations, notifications with email, owner-only member emails, a Swagger page for administrators, a development switch for email confirmation, and DRF list classes. The team should read `docs/DECISIONS.md` D-82 to D-90 and be able to explain each one.

On 2026-12-29 the AI also wrote `seed_organizations`, its tests, `scripts/start.sh`, `railway.json` and `DEPLOY_RAILWAY.md` at the project owner's request, and tried the image locally with production settings.

On 2026-12-29 the AI also reviewed the screens at seven sizes in headless Chrome (375 to 1920 px wide), wrote tickets #25 to #38, made the changes, wrote the demonstration stories, drew their photos with code, and brought the course documents and diagrams in line with the code. A real iPhone was not used. The team should read `docs/VIVA.md` and `docs/DEFENCE_FINAL.md` again, because many answers and steps changed.

On 2026-12-30 Claude did CR-10. The project owner asked to remove every unnecessary or broken feature and chose which ones from a list. Claude removed them, wrote the form that changes a password, and brought the documents in line. The team should read `changes/CR-10.md`, D-97 and D-98.
