# Ten small changes to make yourselves

Work on a branch. For each task, write the failing test first. The hints say where to look, not what to write.

| No. | Task | Hint |
|---|---|---|
| 1 | Change the sentence on the empty dashboard. | Search the front end for the present sentence. One front end test will fail. Why? |
| 2 | Add "Tablet" to the kinds of item. | Search `RegisterPage.tsx`. Does the server need a change? |
| 3 | Make the longest purpose of a handover shorter. | Look at `custody/serializers.py`. Test the limit and the limit plus one. |
| 4 | Show the number of open cases on the dashboard. | The data is already in the answer of the server. |
| 5 | Show on the case page how many entries the record has. | `verify_chain` already counts them. `check_record` drops the number, so you must carry it from there to the view and the screen. |
| 6 | Let the case search also find the seal number. | See how `test_search_finds_serial_number` works. |
| 7 | Say "very late" on the dashboard after 48 hours. | `waits_too_long` answers only yes or no. What must it return now? |
| 8 | Add a page that lists all items a person holds. | You need an address, a view and a screen. The access test fails until you add the address to its table. |
| 9 | Let the checker print the custody entries as a table. | Change only `verifier/verify.py`. Print nothing that has not been checked. |
| 10 | Let a lead move an item whose holder's account is disabled. | Read the design first. Who is responsible afterwards, and what must the custody entry say? Write a change request before any code. |

After each task, explain it aloud in one short paragraph. If you cannot, read the code again.
