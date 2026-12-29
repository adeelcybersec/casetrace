# Code tour: Bilal accepts a phone

One request, from the button to the database and back. Open the files beside this page.

| Step | File | What happens |
|---|---|---|
| 1 | `frontend/src/pages/HandoversPage.tsx` | Bilal presses **Yes, I received it**. The page calls `acceptHandover(handover.id)`. |
| 2 | `frontend/src/api/handovers.ts` | `acceptHandover` sends `POST /api/handovers/7/accept`. |
| 3 | `frontend/src/api/http.ts` | `send` adds the CSRF token. The browser adds the login cookie by itself. |
| 4 | `backend/config/urls.py` | Django finds the address in the list `api` and calls the view `accept`. |
| 5 | `backend/config/login.py` | Django REST Framework reads the session. Without a login the answer is 401. |
| 6 | `backend/custody/views.py` | `handover_for` finds the handover and calls `get_case_for`. |
| 7 | `backend/cases/permissions.py` | `get_case_for` looks for Bilal in this case. An outsider gets 404. |
| 8 | `backend/custody/handovers.py` | `accept_handover` begins. `@transaction.atomic` means all of it happens, or none of it. |
| 9 | the same file | `lock_pending` locks the case, reads the handover again, and checks three things: Bilal is the receiver (403), the state of the case allows it (409), and nobody has answered (409). |
| 10 | the same file | `finish` saves the state Accepted. |
| 11 | `backend/evidence/services.py` | `set_holder` makes Bilal the holder. The custody app does not write to the evidence table itself. |
| 12 | `backend/custody/services.py` | `append_entry` takes the last entry, puts its hash into the new one, and calculates the new hash. It also writes the event to the audit log with `audit.services.record`. |
| 13 | PostgreSQL | The transaction ends. The lock opens, and every change becomes visible together. |
| 14 | `backend/custody/views.py` | The view answers with the handover and the number of the entry. |
| 15 | `frontend/src/pages/HandoversPage.tsx` | The screen says "saved as custody entry 4". |

## Three questions to ask on the way

**What if Bilal presses twice?** The second request waits at step 9 for the lock. Then it reads the handover again, sees Accepted, and answers 409. The test is `test_two_accepts_at_once_make_one_entry`.

**What if the server stops between steps 11 and 12?** The transaction never ends, so the database forgets steps 10 and 11. Ali is still the holder.

**What if someone calls the address without the screen?** Steps 5 to 9 are on the server, so the answer is the same.
