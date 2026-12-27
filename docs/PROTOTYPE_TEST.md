# Prototype test

## 1. Plan

**Question:** can people who have never seen CaseTrace finish its three most important tasks without help?

**Which version:** the prototype with sample data is on the branch `stage-2-prototype`. The later branches need the real server.

**What we test:** the screens, their words and their order. The prototype uses sample data and has no server, so we do not test speed, security or real hashes.

**People:** five people who did not build CaseTrace. If possible, include someone who has handled evidence or records.

**Time:** about 20 minutes for each person.

**We change a screen when** two or more people have the same problem, or when one person makes a mistake that would put a false entry in a real record.

### Before each person

1. In the `frontend` folder, run `npm ci` once, then `npm run dev`. Open the address it shows.
2. On the login screen, choose **Put the sample data back**.
3. Have one JPEG or PNG photo ready on the computer.
4. Give the person a number, P1 to P5. Do not write their name.
5. Say: "We are testing the screens, not you. Please say aloud what you are thinking. You may stop at any time."

### Rules for the observer

- Read the task aloud and give it on paper. Do not point or explain.
- If the person is stuck for two minutes, help them and write "with help".
- Write what the person did and said, not what you think they meant.

### Tasks

All passwords are `sample-password`.

| Task | Log in as | Read this aloud | Finished when |
|---|---|---|---|
| T1 Accept an item | bilal@example.com | "Ali has handed you a phone. The seal on it says S-1042. Tell the system what happened." | The screen says "You now hold this item" |
| T2 Register an item | ali@example.com | "You received a laptop for the case about a changed marks file. Record it. Make up any detail you need." | The page of the new item opens |
| T3 Review a report | hina@example.com | "Read the report about the fake login page. It does not say which files were examined. Send it back." | The report is returned with a comment |

T1 and T3 have a wrong path that matters: accepting without looking at the seal, and approving instead of returning. Write it down if it happens.

## 2. Evaluation form

`TO BE FILLED BY THE TEAM`

Result: **Y** finished alone, **H** finished with help, **N** not finished.

| Person | Date | Device and browser | T1 result | T1 minutes | T2 result | T2 minutes | T3 result | T3 minutes |
|---|---|---|---|---|---|---|---|---|
| P1 | | | | | | | | |
| P2 | | | | | | | | |
| P3 | | | | | | | | |
| P4 | | | | | | | | |
| P5 | | | | | | | | |

Ask after the tasks. 1 means "I do not agree" and 5 means "I fully agree".

| Statement | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|
| I always knew what to do next. | | | | | |
| I understood the words on the screens. | | | | | |
| I knew who was responsible for the item. | | | | | |
| I would trust this record. | | | | | |

| Person | What was confusing? | What was missing? | Did they check the seal in T1? |
|---|---|---|---|
| P1 | | | |
| P2 | | | |
| P3 | | | |
| P4 | | | |
| P5 | | | |

## 3. Checks by the team

`TO BE FILLED BY THE TEAM`

| Browser | All screens open | Works by keyboard only | Works at phone width |
|---|---|---|---|
| Chrome on Windows | | | |
| Edge on Windows | | | |
| Firefox on Windows | | | |
| Chrome on Android | | | |

To see the special views of a screen, add `?view=loading`, `?view=empty` or `?view=error` to its address. `?view=changed` on a case shows a changed record.

## 4. What we changed

`TO BE FILLED BY THE TEAM`, together with the AI assistant, after the test.

| No. | Problem | Seen by | Change | Files |
|---|---|---|---|---|
| | | | | |
