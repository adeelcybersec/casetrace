# CaseTrace: test report

Every result here comes from a real run on one Windows 11 computer, on 2026-12-27. Python 3.12.16, PostgreSQL 16 in Docker, and Chrome. The AI ran these checks. The team should run them again and sign below.

**Run again by, and date:** TO BE FILLED BY THE TEAM

## 1. Automatic checks

| Check | Command | Result |
|---|---|---|
| Server tests | `pytest --cov` in `backend` | 422 passed (2026-12-28), 96% of lines covered. This run was inside the Docker image, so the test with the real Hayabusa ran too. On Windows it is skipped. |
| Screen tests | `npm test -- --run` in `frontend` | 38 passed (2026-12-28) |
| Types and lint | `npm run typecheck`, `npm run lint` | No problem |
| Style | `black --check`, `flake8` | No problem |
| Bandit | `bandit -ll` | No finding |
| Semgrep | The command in `ci.yml`, in Docker | 0 findings in 243 files (2026-12-28) |
| Packages | `pip-audit` | No known weakness, one named exception (`changes/CR-02.md`) |
| Docker image | `docker build`, then the whole story in Chrome against it | Built (435 MB) with Django 5.2.20, and the story passed. This was before the repairs of the second review. After them, the story passed again with the development server. |
| Release 1.5 in Chrome (2026-12-28) | The Docker image with an empty database | Passed: a sample disk image and a sample email checked without a case, a new case opened while the file waited, the email saved as evidence, custody entries written, and the next step shown. The item itself was registered with a script, not on the screen. The narrow phone view was not checked again. |
| Windows installer | Installed, removed and installed again on one Windows 11 computer (2026-12-27) | The page opens, login works, and the account and the signing key were still there after the second installation. Versions 1.2.0, 1.3.0 and 1.3.1 were then installed over the earlier ones, and the accounts and the case were still there. The clickable setup pages and a computer without Docker Desktop were not tried. |
| CI on GitHub | `ci.yml` | **Never run.** GitHub did not start the jobs on 2026-12-27 because of an account billing problem. |
| The CI steps on our own computer | the commands of `ci.yml`, in Linux containers, on a fresh copy of `main` (`3534d0e`) | **All 15 pass** (2026-12-27): 293 server tests with 98.68% coverage, 22 screen tests, no Semgrep findings, and no known vulnerable package except the one ignored Pillow entry. This does not test the GitHub workflow file itself. |

## 2. Test-first, with proof

Two stages were built with the failing tests committed first. Look at the order in `git log`:

| Stage | Commit with failing tests | How they failed | Then |
|---|---|---|---|
| 5 Handover | `US-15 to US-17: Add failing tests for handovers` | `ImportError: cannot import name 'Handover'` | The next commit makes them pass |
| 6 Reports | `US-22 and US-23: Add failing tests for reports and approval` | `ModuleNotFoundError: No module named 'export.models'` | The next commit makes them pass |

CR-01 was also tested first: all six new tests failed before the code existed. The same is true for the repairs after the first review: 23 of 27 new server tests failed first. The other four already passed, and they protect what worked. In the other stages the tests were written together with the code.

## 3. How the test cases were chosen

**Partitions and boundaries.** The tests set a small limit, so that they stay fast.

| Input | Groups | Edges tested |
|---|---|---|
| Size of a file | Empty, allowed, too large | 0 bytes, the limit, the limit + 1 byte |
| Password length | Too short, allowed | 11 and 12 characters |
| Wrong passwords | Not locked, locked | 2 and 3 |
| Age of a handover | Not late, late | 23.9 and 24.1 hours |

**Guidelines.** We tried input that often breaks programs: empty text, text that is too long, a wrong type, SQL and HTML inside text, and two clicks at the same moment.

**Requirements.** The table in `01_SRS.md` section 8 links each requirement to its test.

## 4. Attacks on the record

| Attack | Found by | Test |
|---|---|---|
| Change or delete an entry with SQL | The database trigger refuses | `test_custody_rows_are_append_only` |
| Remove the trigger, then change one entry | The chain | `test_changed_entry_is_named` |
| Rebuild the whole chain | The checkpoints | `test_checkpoint_finds_rebuilt_chain` |
| Change one letter in the exported file | The checker | `test_edited_entry_is_found` |
| Replace the key and sign again | The fingerprint | `test_replaced_key_is_found` |

We also changed the seal number `S-77` to `S-78` in a file downloaded through the screens. The checker answered:

```text
WRONG   custody.json was changed after the export.
WRONG   Entry 2 is wrong: it was changed after it was written.
WRONG   E01: 'seal_number' does not match the custody record.
```

## 5. In the browser

One script in headless Chrome used the real server, with four people logged in at once. It opened a case, registered an item with a photo and a file, checked the hash, handed the item over, returned a report, approved version 2, recorded the outcome, closed the case and downloaded the export. No page error and no server error happened.

| Check | Result |
|---|---|
| Twelve addresses at 375 and 1280 pixels wide | No sideways scrolling, and no button lower than 44 pixels |
| Keyboard only, seven main screens | Every control was reached, and each one showed its focus |
| Examination (CR-04), desktop Chrome | A disk image was added and examined, the filters worked, and a deleted file was recovered. At 375 pixels the page does not scroll sideways. |
| Findings (CR-05), desktop Chrome against the Docker image | The invented laptop was examined. Hayabusa found the new administrator, the search found a word, the timeline was in order, and an address was linked to a second case. At 375 pixels neither page scrolls sideways. |
| Examine page (CR-06), desktop Chrome against the Docker image | The demo cases were made with one click and were linked, all files were listed with their alerts, and a new file was added and examined in one step. At 375 pixels the page does not scroll sideways. |
| Edge, Firefox, Android (SC-02) | TO BE FILLED BY THE TEAM |

## 6. Speed (SC-01)

`backend/scripts/measure_speed.py`, with 20 people at once and 1,200 ordinary requests, against the Docker image on the same computer:

| | Required | Measured |
|---|---|---|
| 95% of requests | within 3 s | within 0.67 s |
| Middle value | | 0.22 s |

An earlier run, before the evidence tables were compared with the entries, gave 0.47 s and 0.14 s. The database held only a few cases, and there was no network between the browser and the server. A real server will give other numbers.

## 7. Faults found and repaired

| Fault | Found by | Cause | Repair |
|---|---|---|---|
| The checker stopped with an error when entries were in a wrong order | An attack test | It expected each item to be registered first | Each check now reports its own problem, and the others go on |
| Every request took two seconds | The browser script | On Windows, `localhost` tried IPv6 first | The setting is `127.0.0.1` |
| Some requests answered 500 with 20 people at once | The speed test | Open connections were kept by each thread of the development server | Connections are kept only in production |
| A wrong checkpoint signature could stop the check | Reading the code | The text was not a valid number | It now counts as a wrong signature |

The three reviews found more faults. They are in `REVIEW.md`.

One full test run also failed once: `test_fifty_parallel_writers_make_one_chain`. The development server of our speed test still held 96 database connections, so the 50 writers of the test could not all connect. After we stopped that server, the test passed three times in a row. So stop the development server before you run all tests, if many people have used it.

## 8. Not tested

- Large real Windows logs and real browser histories. Our log sample is small, and the history is invented.
- Real Google login and real Cloudflare R2. Stand-ins were used.
- Real email sending.
- Uploading a real 500 MB file.
- User tests and acceptance tests: TO BE FILLED BY THE TEAM

| Person who tested | Date | What they tried | What happened | Accepted? |
|---|---|---|---|---|
| | | | | |
